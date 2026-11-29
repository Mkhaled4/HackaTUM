"""Learn mode: check a student's fix of the quick wins.

A quick win is a dependency cycle (or rule violation) that is broken by removing a few imports.
This script looks at a branch (or any commit) and checks, for every quick win of the analysed version:
  - is each import that closes the cycle still there?           (feedback per import, with its line)
  - did the branch add an import the other way round?          (the cycle only moved: warning)
Result: exports/<repo>/learn.json, read by the Learn view of the website. No re-analysis is needed.

Usage: python src/check_fix.py <repo> <branch-or-commit> [--base <commit>]
       base = the commit the website shows (report.json head_sha) unless given."""
import csv, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMPORT_WORDS = ("import", "from", "require", "include")


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

def git_ok(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True).returncode == 0

def target_names(tgt):
    """Words an import of `tgt` contains: file stem, or folder name for index.ts / __init__.py / Go packages."""
    p = Path(tgt)
    stem = p.stem if p.suffix else p.name
    return [p.parent.name] if stem in ("index", "__init__") else [stem]

def is_import_line(line):
    s = line.strip()
    return any(re.match(rf"(export\s.*\s)?{w}\b", s) for w in IMPORT_WORDS) or "require(" in s \
        or bool(re.match(r'^(\w+\s+)?"[^"]+/[^"]+"$', s))          # a line inside a Go import ( ... ) block

def find_import(text, tgt):
    """Line number (1-based) of the import of tgt in a file's text, or None."""
    if text is None:
        return None
    names = target_names(tgt)
    for i, line in enumerate(text.splitlines()[:800], 1):
        if is_import_line(line) and any(re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", line) for n in names):
            return i
    return None

def module_tokens(module):
    """How code refers to a module in an import: 'app/foundation' (TS, Go, Python) or 'de.tum....core' (Java)."""
    parts = module.split("/")
    toks = {"/".join(parts[-2:])}
    for root in ("java", "kotlin"):
        if root in parts:
            toks.add(".".join(parts[parts.index(root) + 1:]))
    if len(parts) >= 2:
        toks.add(".".join(parts[-2:]))
    return {t for t in toks if t}

def reverse_imports(repo, base, branch, importer_mod, target_mod):
    """Imports added by the branch in files of target_mod that point back at importer_mod (the cycle moved)."""
    diff = git(repo, "diff", "-U0", f"{base}...{branch}", "--", target_mod) or ""
    toks, path, hits = module_tokens(importer_mod), None, []
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and not line.startswith("+++") and path and is_import_line(line[1:]):
            if any(t in line for t in toks):
                hits.append({"path": path, "code": line[1:].strip()[:160]})
    return hits[:5]

def check_item(repo, base, branch, item, module_of):
    edges = []
    for f in item.get("findings", []):
        for e in f.get("evidence", {}).get("cut_these") or f.get("evidence", {}).get("examples") or []:
            if " -> " in e:
                edges.append(tuple(e.split(" -> ", 1)))
    edges = list(dict.fromkeys(edges))
    results, mods = [], set()
    for s, t in edges:
        before = find_import(git(repo, "show", f"{base}:{s}"), t)
        now_text = git(repo, "show", f"{branch}:{s}")
        now = find_import(now_text, t)
        if now_text is None:
            state, note = "removed", "file deleted or moved on this branch"
        elif before is None:
            state, note = "unknown", "the import could not be located in the analysed version"
        elif now is None:
            state, note = "removed", "import removed"
        else:
            state, note = "present", "still imported"
        results.append({"source": s, "target": t, "state": state, "note": note,
                        "line_before": before, "line_now": now,
                        "code_now": now_text.splitlines()[now - 1].strip()[:160] if now else None})
        a, b = module_of.get(s) or str(Path(s).parent), module_of.get(t) or str(Path(t).parent)
        mods.add((a, b))
    warnings = [{"kind": "cycle_moved", "path": h["path"], "code": h["code"],
                 "message": f"New import from {Path(b).name} back to {Path(a).name}: the cycle may only have moved"}
                for a, b in mods for h in reverse_imports(repo, base, branch, a, b)]
    removed = sum(r["state"] == "removed" for r in results)
    known = sum(r["state"] != "unknown" for r in results)
    if known and removed == known and not warnings:
        status = "solved"
    elif removed:
        status = "in_progress"
    else:
        status = "open"
    return {"status": status, "removed": removed, "total": len(results), "imports": results, "warnings": warnings}

def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    name, branch = args[0], args[1]
    repo, out_dir = ROOT / "repos" / name, ROOT / "exports" / name
    report = json.load(open(out_dir / "report.json"))
    base = args[args.index("--base") + 1] if "--base" in args else report["head_sha"]
    if not git_ok(repo, "rev-parse", "--verify", f"{branch}^{{commit}}"):
        sys.exit(f"'{branch}' is not a branch or commit in repos/{name}")
    if not git_ok(repo, "cat-file", "-e", f"{base}^{{commit}}"):
        sys.exit(f"the analysed commit {base[:10]} is not in repos/{name}; run git fetch there")
    module_of = {}
    if (out_dir / "metrics.csv").exists():
        with open(out_dir / "metrics.csv", newline="") as fh:
            module_of = {r["path"]: r["module"] for r in csv.DictReader(fh)}

    path = out_dir / "learn.json"
    learn = json.load(open(path)) if path.exists() else {"repo": name, "base": base, "challenges": {}, "solved": []}
    if learn.get("base") != base:                                  # a new analysis: start fresh
        learn = {"repo": name, "base": base, "challenges": {}, "solved": []}
    sha = git(repo, "rev-parse", branch).strip()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print(f"{name}: checking {branch} ({sha[:10]}) against {base[:10]}")
    for item in report.get("quick_wins", []):
        res = check_item(repo, base, branch, item, module_of)
        res.update({"title": item["title"], "branch": branch, "commit": sha, "checked_at": now})
        old = learn["challenges"].get(item["key"])
        if old and old.get("status") == "solved" and res["status"] != "solved":
            old["latest"] = {k: res[k] for k in ("status", "branch", "checked_at")}   # keep the solved result
        else:
            learn["challenges"][item["key"]] = res
        if res["status"] == "solved" and item["key"] not in learn["solved"]:
            learn["solved"].append(item["key"])
        mark = {"solved": "SOLVED", "in_progress": "partly", "open": "open"}[res["status"]]
        print(f"  [{mark:6s}] {item['title']}: {res['removed']}/{res['total']} imports removed"
              + (f", {len(res['warnings'])} warning(s)" if res["warnings"] else ""))
        for w in res["warnings"]:
            print(f"           ! {w['message']}: {w['path']}: {w['code']}")
    learn["total"] = len(report.get("quick_wins", []))
    json.dump(learn, open(path, "w"), indent=1)
    print(f"progress: {len(learn['solved'])} of {learn['total']} quick wins solved -> {path.relative_to(ROOT)}")

if __name__ == "__main__":
    main()