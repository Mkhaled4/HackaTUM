"""Part 1: git history -> data/<repo>/commits.csv + meta.json"""
import json, re, subprocess, sys
from fnmatch import fnmatch
from pathlib import Path
import pandas as pd
import yaml

SINCE = "2024-03-01"   # override: python src/part1_repo.py irl --all
BOUNDARIES = {"before_start": "2024-03-01", "ai_cutoff": "2025-03-01", "after_end": "2026-03-01"}
BUGFIX = re.compile(r"\b(?:fix|fixes|fixed|fixing|bug|bugs|bugfix|hotfix)\b", re.I)
LANG = {".java": "java", ".kt": "kotlin", ".ts": "typescript", ".tsx": "typescript", ".js": "javascript",
        ".jsx": "javascript", ".py": "python", ".go": "go", ".xtend": "xtend", ".xtext": "xtext",
        ".html": "html", ".scss": "css", ".css": "css", ".sql": "sql", ".sh": "shell",
        ".yml": "yaml", ".yaml": "yaml", ".xml": "xml", ".json": "json", ".md": "markdown"}

def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout

def layer_of(path, rules):
    for layer in ("generated", "test", "infra", "docs"):          # common rules first
        if any(fnmatch(path, p) or fnmatch("/" + path, p) for p in rules["common"][layer]):
            return layer
    for layer, pats in rules["repo"].items():                       # then repo-specific
        if any(fnmatch(path, p) for p in pats):
            return layer
    return "config" if Path(path).suffix in (".yml", ".yaml", ".json", ".xml", ".properties") else "other"

def new_path(p):
    """Resolve rename notation: 'a/{old => new}/b' or 'old => new'."""
    if "=>" not in p:
        return p
    if "{" in p:
        pre, rest = p.split("{", 1)
        mid, post = rest.split("}", 1)
        return (pre + mid.split("=>")[1].strip() + post).replace("//", "/")
    return p.split("=>")[1].strip()

def parse_log(repo, since):
    out = git(repo, "log", "--no-merges", "-M", "--numstat", f"--since={since}",
              "--format=@@@%H%x1f%aI%x1f%ae%x1f%s")
    rows, cur = [], None
    for line in out.splitlines():
        if line.startswith("@@@"):
            sha, date, author, subject = line[3:].split("\x1f", 3)
            cur = dict(sha=sha, date=date, author=author, subject=subject)
        elif line.strip() and cur:
            added, deleted, path = line.split("\t", 2)
            rows.append({**cur, "path": new_path(path),
                         "added": int(added) if added != "-" else 0,
                         "deleted": int(deleted) if deleted != "-" else 0})
    return pd.DataFrame(rows)

def window(d):
    if d < BOUNDARIES["ai_cutoff"]: return "before"
    if d < BOUNDARIES["after_end"]: return "after"
    return "recent"

def main(name, since=SINCE):
    root = Path(__file__).resolve().parent.parent
    repo, out = root / "repos" / name, root / "data" / name
    out.mkdir(parents=True, exist_ok=True)
    cfg = yaml.safe_load(open(root / "configs" / "repos.yaml"))
    rules = {"common": cfg["common"], "repo": cfg["repos"][name]}
    for k in ("generated",):                                         # repo-specific generated paths
        rules["common"][k] = rules["common"][k] + rules["repo"].pop(k, [])

    df = parse_log(repo, since)
    df["language"] = df["path"].map(lambda p: LANG.get(Path(p).suffix.lower(), "other"))
    df["layer"] = df["path"].map(lambda p: layer_of(p, rules))
    df["is_test"] = df["layer"] == "test"
    df["is_bugfix"] = df["subject"].str.contains(BUGFIX)
    df["window"] = df["date"].str[:10].map(window)
    df.to_csv(out / "commits.csv", index=False)

    meta = {"repo": name, "url": git(repo, "remote", "get-url", "origin").strip(),
            "head_sha": git(repo, "rev-parse", "HEAD").strip(), "since": since,
            "boundary_shas": {k: git(repo, "rev-list", "-1", f"--before={v}", "HEAD").strip()
                              for k, v in BOUNDARIES.items()},
            "commits": int(df["sha"].nunique()), "file_changes": len(df), "schema_version": 1}
    json.dump(meta, open(out / "meta.json", "w"), indent=2)

    print(f"{name}: {meta['commits']} commits, {len(df)} file changes")
    print(df["layer"].value_counts().to_string())
    CODE = {"java", "kotlin", "typescript", "javascript", "python", "go", "xtend"}
    src = df[df["layer"].isin(["frontend", "backend"]) & df["language"].isin(CODE)]
    print("\nTop 10 most-changed files:")
    print(src.groupby("path").agg(commits=("sha", "nunique"), bugfixes=("is_bugfix", "sum"))
             .sort_values("commits", ascending=False).head(10).to_string())

if __name__ == "__main__":
    main(sys.argv[1], "1970-01-01" if "--all" in sys.argv else SINCE)

