"""Progress tracker + prediction validation.

1. Snapshots: run the pipeline (Parts 1-4, keyword categories, no LLM) on the repo as it was at past dates.
   Each snapshot is a sparse git worktree under data/<repo>/snapshots/<YYYY-MM>, analysed as "<repo>@<YYYY-MM>".
2. Progress: compare findings between consecutive snapshots: new / resolved / still open, who resolved them.
   Findings are matched by type + file names (not full paths), so a moved file keeps its identity.
3. Validation: did the files flagged at the March 2025 snapshot get more high-impact bug fixes in the
   following 12 months than the files that were not flagged?
Output: data/<repo>/progress.json"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import date
from pathlib import Path
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATES = ["2024-03-01", "2024-09-01", "2025-03-01", "2025-09-01", "2026-03-01"]
QUICK_DATES = ["2025-03-01", "2026-03-01"]      # --quick: just what validation + before/after need
WORKERS = int(os.environ.get("SNAP_WORKERS", "3"))   # snapshots analysed at the same time
VALIDATE_AT = "2025-03-01"
HISTORY_MONTHS = 12                    # history window each snapshot looks back on
HIGH_IMPACT = {"security", "crash", "data", "concurrency"}
PY = sys.executable


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout.strip()

def months_before(d, n):
    y, m = int(d[:4]), int(d[5:7]) - n
    while m < 1:
        y, m = y - 1, m + 12
    return f"{y:04d}-{m:02d}-01"

def run(cmd, env):
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print("   step failed:", " ".join(Path(c).name for c in cmd[:2]), (r.stderr or r.stdout)[-300:])
        return False
    return True


# ------------------------------------------------------------------ snapshots
def prepare(name, d, analyses, now=False):
    """Git part (one at a time: git locks its worktree list): check out the snapshot. Returns (label, sha, done)."""
    label = f"{name}@{'now' if now else d[:7]}"
    repo, data = ROOT / "repos" / name, ROOT / "data" / label
    sha = git(repo, "rev-parse", "HEAD") if now else git(repo, "rev-list", "-1", f"--before={d}", "HEAD")
    if not sha:
        return None
    if (data / "report.json").exists():
        return label, sha, True
    tree = ROOT / "data" / name / "snapshots" / ("now" if now else d[:7])
    if not tree.exists():
        tree.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(repo), "worktree", "add", "--no-checkout", "--detach", str(tree), sha],
                       capture_output=True, check=True)
        srcs = sorted({os.path.normpath(c["source"]) for c in analyses.values()})
        if "." not in srcs:                                  # only check out the analysed source folders
            subprocess.run(["git", "-C", str(tree), "sparse-checkout", "set", *srcs], capture_output=True, check=True)
        subprocess.run(["git", "-C", str(tree), "checkout", "--quiet", "--detach", sha], capture_output=True, check=True)
    link = ROOT / "repos" / label
    if not link.exists():
        link.symlink_to(tree)
    return label, sha, False

def analyse(label, d, sha):
    """Pipeline part (parallel-safe: every snapshot has its own folders)."""
    env = {**os.environ, "LLM_API_KEY": "", "PYTHONWARNINGS": "ignore"}   # snapshots: deterministic, no LLM
    src = ROOT / "src"
    print(f"  snapshot {label} at {sha[:10]} ...", flush=True)
    steps = [[PY, src / "part1_repo.py", label, f"--since={months_before(d, HISTORY_MONTHS)}"],
             [PY, src / "run_emerge.py", label], [PY, src / "part2_graph.py", label],
             [PY, src / "part3_analyse.py", label], [PY, src / "part4_report.py", label]]
    for cmd in steps:
        if not run([str(c) for c in cmd], env):
            print(f"  snapshot {label} FAILED", flush=True)
            return False
    print(f"  snapshot {label} done", flush=True)
    return True


# ------------------------------------------------------------------ comparison
def match_key(f):
    """Identity across snapshots: type + file names (survives moves) or module names for module-level findings."""
    names = sorted({Path(p).name for p in f["files"]}) or sorted({"/".join(Path(m).parts[-2:]) for m in f["modules"]})
    return f["type"] + "|" + "|".join(names[:6])

def load(label):
    d = ROOT / "data" / label
    return {"findings": json.load(open(d / "findings.json"))["findings"],
            "report": json.load(open(d / "report.json")), "meta": json.load(open(d / "meta.json")),
            "metrics": pd.read_csv(d / "metrics.csv", index_col="path")}

def tier_of(report):
    """finding id -> tier, from all report items"""
    out = {}
    for it in report["fix_now"] + report["quick_wins"] + report.get("all_items", []):
        for fid in it.get("finding_ids", []):
            out.setdefault(fid, it.get("tier"))
    return out

def resolvers(commits, f, start, end):
    """Who changed the finding's files between two snapshots (most active first)."""
    names = {Path(p).name for p in f["files"]}
    c = commits[(commits["date"] >= start) & (commits["date"] < end) & commits["path"].map(lambda p: Path(p).name in names)]
    who = c.drop_duplicates("sha")["author_name"].value_counts().head(3)
    return [{"name": n, "commits": int(k)} for n, k in who.items()]

def summary(label, d, sha, snap):
    f, r, m = snap["findings"], snap["report"], snap["meta"]
    return {"label": label, "date": d, "sha": sha, "findings": len(f), "by_type": dict(Counter(x["type"] for x in f)),
            "tiers": r.get("tiers", {}), "p1": r.get("tiers", {}).get("P1", 0),
            "bugfix_share": m.get("bugfix_share"), "files": int(len(snap["metrics"]))}


# ------------------------------------------------------------------ module comparison
def module_stats(label, snap):
    """Per module of one snapshot: size, complexity density, bug-fix share, cycle, findings (all + P1/P2)."""
    mods = pd.read_csv(ROOT / "data" / label / "modules.csv", index_col="module")
    tiers = tier_of(snap["report"])
    found, urgent = Counter(), Counter()
    for f in snap["findings"]:
        for m in set(f["modules"]) or {"/".join(Path(p).parts[:-1]) for p in f["files"]}:
            found[m] += 1
            if tiers.get(f["id"]) in ("P1", "P2"):
                urgent[m] += 1
    out = {}
    for m, r in mods.iterrows():
        nloc = int(r["nloc"])
        out[m] = {"files": int(r["files"]), "nloc": nloc, "findings": found[m], "urgent": urgent[m],
                  "complexity_per_kloc": round(float(1000 * r["ccn_total"] / nloc), 1) if nloc else 0.0,
                  "bugfix_share": round(float(r["bugfix_share"]), 3), "in_cycle": bool(r["cycle_group"] >= 0),
                  "instability": round(float(r["instability"]), 3)}
    return out

def compare_modules(before, after, min_nloc=500):
    """Side by side per module: each metric before -> after, and whether the module got better or worse.
    A metric counts as changed only past a threshold, so noise does not flip the verdict."""
    rows = []
    for m in sorted(set(before) | set(after)):
        a, b = before.get(m), after.get(m)
        if max((a or {}).get("nloc", 0), (b or {}).get("nloc", 0)) < min_nloc:
            continue
        if not a or not b:
            rows.append({"module": m, "status": "added" if b else "removed", "before": a, "after": b,
                         "verdict": "new" if b else "removed", "score": 0, "signals": {}})
            continue
        sig = {}
        d = b["findings"] - a["findings"]
        sig["findings"] = int(d > 0) - int(d < 0)
        rel = (b["complexity_per_kloc"] - a["complexity_per_kloc"]) / max(a["complexity_per_kloc"], 1)
        sig["complexity_per_kloc"] = int(rel > 0.05) - int(rel < -0.05)
        dbf = b["bugfix_share"] - a["bugfix_share"]
        sig["bugfix_share"] = int(dbf > 0.03) - int(dbf < -0.03)
        sig["in_cycle"] = int(b["in_cycle"]) - int(a["in_cycle"])
        score = sum(sig.values())                       # > 0 worse, < 0 better
        rows.append({"module": m, "status": "both", "before": a, "after": b, "signals": sig, "score": score,
                     "verdict": "worse" if score > 0 else "better" if score < 0 else "same"})
    order = {"worse": 0, "better": 1, "same": 2, "new": 3, "removed": 4}
    rows.sort(key=lambda r: (order[r["verdict"]], -abs(r["score"]),
                             -abs(((r["after"] or {}).get("findings", 0)) - ((r["before"] or {}).get("findings", 0))), r["module"]))
    return rows


# ------------------------------------------------------------------ validation
def validate(snap, commits, start, end):
    """Flagged (P1/P2) files at `start` vs the rest: high-impact bug fixes in [start, end)."""
    tiers = tier_of(snap["report"])
    flagged = {p for f in snap["findings"] if tiers.get(f["id"]) in ("P1", "P2") for p in f["files"]}
    files = list(snap["metrics"].index)
    future = commits[(commits["date"] >= start) & (commits["date"] < end) & commits["is_bugfix"].astype(bool)]
    future = future[~future["author"].str.lower().str.contains("bot", na=False)].drop_duplicates(["sha", "path"])
    hi = future[future["bug_type"].isin(HIGH_IMPACT)]
    # match by path, or by file name when the name is unique (files can move between snapshots)
    name_count = Counter(Path(p).name for p in files)
    def per_file(df):
        by_path, by_name = Counter(df["path"]), Counter(Path(p).name for p in df["path"])
        return {p: by_path.get(p) or (by_name.get(Path(p).name, 0) if name_count[Path(p).name] == 1 else 0) for p in files}
    hi_n, all_n = per_file(hi), per_file(future)
    fl = [p for p in files if p in flagged]
    un = [p for p in files if p not in flagged]
    if not fl or not un:
        return None
    mean = lambda xs, d: sum(d[p] for p in xs) / len(xs)
    hi_total = sum(hi_n.values()) or 1
    res = {"at": start, "window_end": end, "flagged_files": len(fl), "other_files": len(un),
           "flagged_share_of_files": round(len(fl) / len(files), 3),
           "high_impact_per_flagged_file": round(mean(fl, hi_n), 2),
           "high_impact_per_other_file": round(mean(un, hi_n), 3),
           "share_of_high_impact_bugs_in_flagged": round(sum(hi_n[p] for p in fl) / hi_total, 3),
           "bugfixes_per_flagged_file": round(mean(fl, all_n), 2),
           "bugfixes_per_other_file": round(mean(un, all_n), 3)}
    res["lift_high_impact"] = round(res["high_impact_per_flagged_file"] / max(res["high_impact_per_other_file"], 1e-9), 1)
    res["lift_all_bugs"] = round(res["bugfixes_per_flagged_file"] / max(res["bugfixes_per_other_file"], 1e-9), 1)
    return res


# ------------------------------------------------------------------ main
def main(name, quick=False, dates=None):
    analyses = yaml.safe_load(open(ROOT / "configs" / "analyses.yaml"))[name]
    head_date = git(ROOT / "repos" / name, "log", "-1", "--format=%cs")
    dates = dates or (QUICK_DATES if quick else DATES)
    plan = [(d, False) for d in dates if d < head_date] + [(head_date, True)]
    prepared = []
    for d, now in plan:                                                   # 1) git checkouts, one by one
        p = prepare(name, d, analyses, now)
        if p:
            prepared.append((p[0], d, p[1], p[2]))
    todo = [(lbl, d, sha) for lbl, d, sha, done in prepared if not done]
    print(f"{name}: {len(prepared) - len(todo)} snapshots cached, analysing {len(todo)} with {WORKERS} in parallel", flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:                   # 2) analyses, in parallel
        ok = dict(zip([t[0] for t in todo], ex.map(lambda t: analyse(*t), todo)))
    snaps = [(lbl, d, sha) for lbl, d, sha, done in prepared if done or ok.get(lbl)]
    loaded = {lbl: load(lbl) for lbl, _, _ in snaps}
    main_findings = json.load(open(ROOT / "data" / name / "findings.json"))["findings"]
    commits = pd.read_csv(ROOT / "data" / name / "commits.csv")
    commits["date"] = commits["date"].str[:10]

    timeline = [summary(lbl, d, sha, loaded[lbl]) for lbl, d, sha in snaps]
    steps = []
    for (a, da, _), (b, db, _) in zip(snaps, snaps[1:]):
        A = {match_key(f): f for f in loaded[a]["findings"]}
        B = {match_key(f): f for f in loaded[b]["findings"]}
        new = [B[k] for k in B if k not in A]
        resolved = [A[k] for k in A if k not in B]
        steps.append({"from": da, "to": db, "new": len(new), "resolved": len(resolved),
                      "still_open": len(set(A) & set(B)),
                      "new_items": [{"type": f["type"], "title": f["title"]} for f in new[:25]],
                      "resolved_items": [{"type": f["type"], "title": f["title"],
                                          "changed_by": resolvers(commits, f, da, db)} for f in resolved[:25]]})

    # first snapshot each current finding appears in
    first_seen = {}
    for f in main_findings:                                               # ids of the main analysis (what the UI shows)
        k = match_key(f)
        first_seen[f["id"]] = next((d for lbl, d, _ in snaps if any(match_key(x) == k for x in loaded[lbl]["findings"])), head_date)

    val_label = next((lbl for lbl, d, _ in snaps if d == VALIDATE_AT), None)
    validation = validate(loaded[val_label], commits, VALIDATE_AT, "2026-03-01") if val_label else None

    ba = {"before": next((t for t in timeline if t["date"] == "2025-03-01"), None),
          "after": next((t for t in timeline if t["date"] == "2026-03-01"), timeline[-1] if timeline else None)}
    module_compare = None
    if ba["before"] and ba["after"] and ba["before"]["label"] != ba["after"]["label"]:
        bl, al = ba["before"]["label"], ba["after"]["label"]
        rows = compare_modules(module_stats(bl, loaded[bl]), module_stats(al, loaded[al]))
        module_compare = {"before": ba["before"]["date"], "after": ba["after"]["date"],
                          "counts": dict(Counter(r["verdict"] for r in rows)), "modules": rows}

    out = {"repo": name, "schema_version": 1, "history_months_per_snapshot": HISTORY_MONTHS,
           "matching": "findings are matched across snapshots by type + file names",
           "timeline": timeline, "steps": steps, "first_seen": first_seen, "validation": validation,
           "before_after_ai": ba, "module_compare": module_compare}
    json.dump(out, open(ROOT / "data" / name / "progress.json", "w"), indent=1)

    print(f"{name}: {len(snaps)} snapshots")
    for t in timeline:
        print(f"  {t['date']}  findings {t['findings']:4d}  P1 {t['p1']:3d}  files {t['files']}")
    for s in steps:
        print(f"  {s['from']} -> {s['to']}: +{s['new']} new, -{s['resolved']} resolved, {s['still_open']} still open")
    if module_compare:
        print(f"  modules {module_compare['before']} -> {module_compare['after']}: {module_compare['counts']}")
    if validation:
        v = validation
        print(f"  validation @ {v['at']}: flagged files ({v['flagged_share_of_files']:.0%} of files) got "
              f"{v['share_of_high_impact_bugs_in_flagged']:.0%} of the next year's high-impact bug fixes "
              f"({v['lift_high_impact']}x per file)")

if __name__ == "__main__":
    dates = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--dates=")), None)
    main(sys.argv[1], quick="--quick" in sys.argv, dates=dates)