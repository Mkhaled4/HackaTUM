"""Auto-config for any repo: detects languages, source folders, import aliases and module depth.

Writes the same entries we wrote by hand for Artemis/Superset/Mattermost:
  configs/analyses.yaml  -> per part (backend/frontend): source, lang, module_depth, aliases, roots
  configs/repos.yaml     -> layer rules (which folders are frontend / backend)
Existing entries are never overwritten. Usage: python src/autoconfig.py <name>   (repo in repos/<name>)"""
import json, os, re, subprocess, sys
from collections import Counter
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
BACKEND_LANGS = {".java": "java", ".py": "python", ".go": "go"}
FRONTEND_EXT = {".ts", ".tsx"}
SKIP = re.compile(r"(^|/)(tests?|__tests__|__mocks__|mocks?|e2e|cypress|playwright|node_modules|vendor|dist|build|"
                  r"generated|xtend-gen|src-gen|docs?|examples?|scripts|migrations|fixtures|storybook|testdata)(/|$)"
                  r"|\.(spec|test|stories|d)\.tsx?$|_test\.go$|(^|/)test_[^/]*\.py$")
MIN_FILES = 30                                     # a part needs at least this many source files


def tracked(repo):
    out = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True).stdout
    return [p for p in out.splitlines() if p and not SKIP.search(p)]

def source_dir(files):
    """Deepest folder that still holds >= 80% of the files (stops at src/main/java style roots)."""
    parts = [p.split("/")[:-1] for p in files]
    cur = []
    while True:
        under = [p for p in parts if p[:len(cur)] == cur and len(p) > len(cur)]
        if not under or len(under) < 0.8 * len(parts):
            break
        top, n = Counter(p[len(cur)] for p in under).most_common(1)[0]
        if n < 0.8 * len(parts):
            break
        cur.append(top)
        if cur[-2:] in (["main", "java"], ["main", "kotlin"]):
            break
    return "/".join(cur) or "."

def module_depth(files, source):
    """Skip folders that are a single chain (de/tum/...), then take 1-3 levels so there are >= 10 modules."""
    rel = [p.split("/")[:-1] for p in files]
    if source != ".":
        n = len(source.split("/"))
        rel = [p[n:] for p in rel]
    chain = 0
    while True:
        heads = Counter(p[chain] for p in rel if len(p) > chain)
        top = heads.most_common(1)[0][1] if heads else 0
        if top >= 0.95 * len(rel):                      # one folder holds (almost) everything: de/tum/...
            chain += 1
        else:
            break
    for d in (1, 2, 3):
        if len({tuple(p[chain:chain + d]) for p in rel if len(p) >= chain + d}) >= 10:
            return chain + d
    return chain + 1

def read_jsonc(path):
    """JSON with comments and trailing commas (tsconfig). Comments are only removed outside strings."""
    text, out, i = path.read_text(errors="ignore"), [], 0
    n = len(text)
    while i < n:
        c = text[i]
        if c == '"':                                   # copy a whole string, escapes included
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1]); i = j + 1
        elif text.startswith("//", i):
            i = text.find("\n", i) if text.find("\n", i) != -1 else n
        elif text.startswith("/*", i):
            i = text.find("*/", i + 2) + 2 if text.find("*/", i + 2) != -1 else n
        else:
            out.append(c); i += 1
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", "".join(out)))

def ts_aliases(repo, source):
    """tsconfig 'paths' + 'baseUrl' -> aliases + roots (searches the source folder and its parents)."""
    aliases, roots = {}, []
    d = repo / source
    while True:
        for name in ("tsconfig.json", "tsconfig.base.json", "tsconfig.app.json"):
            p = d / name
            if p.exists():
                try:
                    co = read_jsonc(p).get("compilerOptions", {})
                except Exception:
                    continue
                base = (p.parent / co.get("baseUrl", ".")).resolve()
                rel_base = os.path.relpath(base, repo.resolve())
                if co.get("baseUrl") and rel_base not in roots:
                    roots.append(rel_base)
                for key, targets in (co.get("paths") or {}).items():
                    if not targets:
                        continue
                    k = key[:-1] if key.endswith("/*") else key
                    t = os.path.normpath(os.path.join(rel_base, targets[0].rstrip("*")))
                    aliases.setdefault(k, t + ("/" if key.endswith("/*") else ""))
        if d.resolve() == repo.resolve():
            break
        d = d.parent
    return aliases, roots

def go_aliases(repo):
    out = {}
    for mod in repo.rglob("go.mod"):
        if "vendor" in mod.parts:
            continue
        m = re.search(r"^module\s+(\S+)", mod.read_text(errors="ignore"), re.M)
        if m:
            out[m.group(1)] = os.path.relpath(mod.parent, repo) if mod.parent != repo else "."
    return out

def detect(repo):
    files = tracked(repo)
    by_ext = Counter(Path(p).suffix for p in files)
    analyses, layers = {}, {}
    back = max(BACKEND_LANGS, key=lambda e: by_ext[e])
    if by_ext[back] >= MIN_FILES:
        fs = [p for p in files if p.endswith(back)]
        src = source_dir(fs)
        cfg = {"source": src, "lang": BACKEND_LANGS[back], "module_depth": module_depth(fs, src)}
        if back == ".go":
            cfg["aliases"] = go_aliases(repo)
        analyses["backend"], layers["backend"] = cfg, ["*" if src == "." else src + "/*"]
    fe = [p for p in files if Path(p).suffix in FRONTEND_EXT]
    if len(fe) >= MIN_FILES:
        src = source_dir(fe)
        if analyses.get("backend", {}).get("source") == src == ".":
            src = Counter(p.split("/")[0] for p in fe).most_common(1)[0][0]   # keep the two parts apart
        aliases, roots = ts_aliases(repo, src)
        cfg = {"source": src, "lang": "typescript", "module_depth": module_depth(fe, src)}
        if aliases:
            cfg["aliases"] = aliases
        if roots:
            cfg["roots"] = roots
        analyses["frontend"], layers["frontend"] = cfg, ["*" if src == "." else src + "/*"]
    if not analyses:
        raise SystemExit(f"no supported source files found (Java, Python, Go, TypeScript; at least {MIN_FILES} files)")
    # frontend patterns first: the first matching layer wins in part1
    return analyses, dict(sorted(layers.items(), key=lambda kv: kv[0] != "frontend"))

def main(name):
    repo = ROOT / "repos" / name
    a_path, r_path = ROOT / "configs" / "analyses.yaml", ROOT / "configs" / "repos.yaml"
    if name in (yaml.safe_load(open(a_path)) or {}):
        print(f"{name}: already configured in analyses.yaml, keeping it")
        return
    analyses, layers = detect(repo)
    with open(a_path, "a") as f:                       # append: keeps the comments in the file
        f.write("\n# auto-detected by src/autoconfig.py\n" + yaml.safe_dump({name: analyses}, sort_keys=False))
    repos_cfg = yaml.safe_load(open(r_path))
    if name not in repos_cfg.get("repos", {}):
        block = yaml.safe_dump({name: layers}, sort_keys=False)
        with open(r_path, "a") as f:
            f.write("  # auto-detected\n" + "".join("  " + l + "\n" for l in block.splitlines()))
    print(f"{name}: auto-config")
    print(yaml.safe_dump({name: analyses}, sort_keys=False))

if __name__ == "__main__":
    main(sys.argv[1])
    