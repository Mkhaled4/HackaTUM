"""One command for any GitHub repo: clone -> auto-config -> full pipeline -> 2 versions (Mar 2025 + now) -> export.

Usage:
  python analyze.py https://github.com/owner/repo            # name = repo name in lower case
  python analyze.py https://github.com/owner/repo --name foo  # choose the name yourself
  python analyze.py https://github.com/owner/repo --serve     # also start the website at the end

Creates repos/<name> (the clone) and data/<name>, writes exports/<name> for the website.
Needs: git, the Python packages from requirements.txt, Emerge on PATH. LLM key in .env is optional."""
import re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
COMPARE_WITH = "2025-03-01"          # the older version; "now" is always added


def step(title, cmd):
    print(f"\n=== {title}", flush=True)
    t = time.time()
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"FAILED: {title} (exit code {r.returncode})")
    print(f"--- {title}: {time.time() - t:.0f}s", flush=True)

# Emerge skips every path that CONTAINS these words, so the repo folder name must not contain them
EMERGE_SKIP_WORDS = {"test": "tst", "spec": "spc", "mock": "mck", "fixture": "fxt", "storybook": "sbook",
                     "cypress": "cyp", "playwright": "pw", "migration": "migr", "i18n": "i18", "-gen": "-gn"}

def safe_name(name):
    name = re.sub(r"[^a-z0-9_-]", "-", name.lower())
    for word, repl in EMERGE_SKIP_WORDS.items():
        name = name.replace(word, repl)
    return name

def repo_name(url):
    return safe_name(re.sub(r"\.git$", "", url.rstrip("/").split("/")[-1]))

def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    url = args[0]
    name = safe_name(args[args.index("--name") + 1]) if "--name" in args else repo_name(url)
    repo = ROOT / "repos" / name
    (ROOT / "repos").mkdir(exist_ok=True)

    if repo.exists():
        step(f"update {name}", ["git", "-C", repo, "pull", "--ff-only"])
    else:
        step(f"clone {url} -> repos/{name}", ["git", "clone", url, repo])     # full history: needed for git metrics

    src = ROOT / "src"
    step("auto-config (languages, source folders, aliases)", [PY, src / "autoconfig.py", name])
    step("1 git history", [PY, src / "part1_repo.py", name])
    step("emerge (dependency parsing)", [PY, src / "run_emerge.py", name])
    step("2 dependency graph", [PY, src / "part2_graph.py", name])
    step("3 findings", [PY, src / "part3_analyse.py", name])
    step("4 report + priorities", [PY, src / "part4_report.py", name])
    step("5 export", [PY, src / "part5_export.py", name])
    step(f"versions: {COMPARE_WITH[:7]} and now", [PY, src / "snapshots.py", name, f"--dates={COMPARE_WITH}"])
    step("5 export (with history)", [PY, src / "part5_export.py", name])
    step("6 repo structure", [PY, src / "structure.py", name])

    print(f"\nDone. Results: exports/{name}/  Website: http://localhost:8000/site/  (pick '{name}' in the dropdown)")
    if "--serve" in args:
        subprocess.run([PY, "-m", "http.server", "8000"], cwd=ROOT)

if __name__ == "__main__":
    main()