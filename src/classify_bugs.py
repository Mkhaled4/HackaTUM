"""On-demand bug classification for the CURRENT problems only.

For the files behind the top report items, collect every candidate bug-fix commit and four signals:
  1. the commit message          2. the PR's labels (GitHub API, cached)
  3. what the fix changed (diff) 4. where the fix happened (changed files and their layers)
An LLM then decides: real bug fix or not, which bug type, confidence, and a one-line reason.
Results are cached per commit; without an API key the keyword rules from Part 1 are kept."""
import json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd

from part1_repo import BUG, bug_type as rule_bug_type, is_bugfix as rule_is_bugfix

BUG_TYPES = ["security", "crash", "data", "concurrency", "performance", "ui", "other"]
HIGH_IMPACT = ["security", "crash", "data", "concurrency"]
BATCH = 15
MAX_DIFF_LINES = 40
PR_NUM = re.compile(r"\(#(\d+)\)\s*$|#(\d+)\b")
TICKET = re.compile(r"\b[A-Z]{2,}-\d+\b")             # e.g. MM-12345 (Mattermost uses tickets instead of "fix")

PROMPT = """You classify git commits from the repository {repo}. For each commit you get four signals:
the commit message, the pull request labels (may be empty), the changed files with their layer, and an excerpt of the diff.
Decide for each commit:
- is_bug: true only if the commit fixes a defect in the product (not tests, CI, build, lint, docs, formatting, dependency bumps, or new features)
- bug_type: one of security, crash, data, concurrency, performance, ui, other
  (security = access/permission/injection/sanitizing; crash = exceptions, null handling, startup failures;
   data = wrong/lost/duplicated data, queries, persistence, calculations; concurrency = races, locks, async ordering;
   performance = speed, memory, caching; ui = display/layout/interaction only; other = a real bug that fits none)
- confidence: 0.0 to 1.0
- reason: max 20 words, citing the signal you used (e.g. "diff adds null check before getParticipation()")
Return JSON only: {{"results": [{{"sha": "...", "is_bug": true, "bug_type": "...", "confidence": 0.9, "reason": "..."}}]}}

COMMITS:
{commits}"""


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout


# ------------------------------------------------------------------ signals
def pr_labels(repo_url, numbers, cache_path):
    """Labels of the given PR numbers via `gh api graphql`, 100 per request; cached. Empty on any failure."""
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    todo = sorted({n for n in numbers if str(n) not in cache})
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+)", repo_url)
    if not m or not todo:
        return cache
    owner, name = m.group(1), m.group(2)
    def gh(*args):
        try:
            return subprocess.run(["gh", "api", *args], capture_output=True, text=True, timeout=60)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return None
    for i in range(0, len(todo), 100):                     # GraphQL: 100 PRs per request
        chunk = todo[i:i + 100]
        fields = " ".join(f'p{n}: pullRequest(number: {n}) {{ labels(first: 15) {{ nodes {{ name }} }} }}' for n in chunk)
        q = f'query {{ repository(owner: "{owner}", name: "{name}") {{ {fields} }} }}'
        r = gh("graphql", "-f", f"query={q}")
        try:
            data = (json.loads(r.stdout).get("data") or {}).get("repository") or {} if r else {}
        except json.JSONDecodeError:
            data = {}
        if not data:
            break
        for n in chunk:
            node = data.get(f"p{n}")
            cache[str(n)] = [x["name"] for x in node["labels"]["nodes"]] if node else []
    rest = [n for n in todo if str(n) not in cache][:300]  # REST fallback: one call per PR
    for n in rest:
        r = gh(f"repos/{owner}/{name}/issues/{n}", "--jq", "[.labels[].name]")
        if not r or r.returncode != 0:
            print("   PR labels unavailable:", ((r.stderr if r else "gh not installed") or "")[:120].strip())
            break
        cache[str(n)] = json.loads(r.stdout or "[]")
    cache_path.write_text(json.dumps(cache))
    return cache


def diff_excerpt(repo, sha, files):
    """Added/removed lines of the commit, source files first, at most MAX_DIFF_LINES."""
    out = git(repo, "show", "--unified=0", "--format=", "--no-color", sha, "--", *files[:8])
    keep = [l for l in out.splitlines() if (l.startswith("+") or l.startswith("-")) and not l.startswith(("+++", "---"))]
    keep = [l[:160] for l in keep if l[1:].strip()]
    return "\n".join(keep[:MAX_DIFF_LINES])


# ------------------------------------------------------------------ LLM
def ask_llm(prompt):
    if os.environ.get("LLM_FAKE"):                          # offline test hook: answers with the keyword rules
        shas = re.findall(r'"sha": "([0-9a-f]+)"', prompt)
        msgs = re.findall(r'"message": "(.*?)",\s*"pr_labels"', prompt)
        return {"results": [{"sha": s, "is_bug": rule_is_bugfix(m), "bug_type": rule_bug_type(m),
                             "confidence": 0.5, "reason": "fake (keyword rules)"} for s, m in zip(shas, msgs)]}
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ.get("LLM_BASE_URL"))
    r = client.chat.completions.create(model=os.environ.get("LLM_MODEL", "gpt-4o-mini"), temperature=0,
                                       messages=[{"role": "user", "content": prompt}])
    text = r.choices[0].message.content
    return json.loads(text[text.index("{"): text.rindex("}") + 1])


def classify(repo_name, repo, meta, commits, files, data_dir):
    """Classify candidate bug-fix commits that touched `files`. Returns {sha: result}."""
    cache_dir = data_dir / "llm_bugs"
    cache_dir.mkdir(parents=True, exist_ok=True)
    touched = commits[commits["path"].isin(files)]
    subj = touched.drop_duplicates("sha").set_index("sha")["subject"].astype(str)
    numbers = {sha: int(next(g for g in m.groups() if g)) for sha, s in subj.items() if (m := PR_NUM.search(s))}
    labels = pr_labels(meta["url"], numbers.values(), data_dir / "pr_labels.json")
    bugish_label = lambda ls: any(re.search(r"bug|fix|regression|security|crash", l, re.I) for l in ls)
    cand = [sha for sha, s in subj.items()
            if BUG.search(s) or TICKET.search(s) or bugish_label(labels.get(str(numbers.get(sha)), []))]

    results, todo = {}, []
    for sha in cand:
        f = cache_dir / f"{sha}.json"
        if f.exists():
            results[sha] = json.loads(f.read_text())
        else:
            todo.append(sha)
    if not todo:
        return results
    if not (os.environ.get("LLM_API_KEY") or os.environ.get("LLM_FAKE")):
        print(f"   no LLM key: {len(todo)} commits keep their keyword categories")
        return results

    rows = commits[commits["sha"].isin(todo)].groupby("sha")
    def evidence(sha):
        r = rows.get_group(sha)
        src = [p for p in r["path"] if r.loc[r["path"] == p, "layer"].iloc[0] in ("backend", "frontend")]
        return {"sha": sha, "message": subj[sha], "pr_labels": labels.get(str(numbers.get(sha)), []),
                "files": [f"{p} ({l})" for p, l in zip(r["path"][:10], r["layer"][:10])],
                "diff": diff_excerpt(repo, sha, src or list(r["path"]))}

    batches = [todo[i:i + BATCH] for i in range(0, len(todo), BATCH)]
    def run(batch):
        ev = [evidence(s) for s in batch]
        try:
            out = ask_llm(PROMPT.format(repo=repo_name, commits=json.dumps(ev, indent=1)))
        except Exception as e:
            print("   LLM batch failed:", str(e)[:120])
            return {}
        got = {}
        for r in out.get("results", []):
            if r.get("sha") in batch and r.get("bug_type") in BUG_TYPES:
                r["source"] = "fake" if os.environ.get("LLM_FAKE") else "llm"
                r["signals"] = {"pr_labels": next(e["pr_labels"] for e in ev if e["sha"] == r["sha"])}
                got[r["sha"]] = r
                if not os.environ.get("LLM_FAKE"):
                    (cache_dir / f"{r['sha']}.json").write_text(json.dumps(r))
        return got
    print(f"   classifying {len(todo)} commits in {len(batches)} LLM calls ...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        for got in pool.map(run, batches):
            results.update(got)
    return results


# ------------------------------------------------------------------ apply
def apply(commits, results):
    """Overwrite keyword categories with LLM results for the classified commits."""
    c = commits.copy()
    c["bug_source"] = "rules"
    for sha, r in results.items():
        mask = c["sha"] == sha
        c.loc[mask, "is_bugfix"] = bool(r["is_bug"])
        c.loc[mask, "bug_type"] = r["bug_type"] if r["is_bug"] else ""
        c.loc[mask, "bug_source"] = r.get("source", "llm")
    return c


def recount(metrics, commits, files):
    """Recompute bug columns in metrics for `files` from (updated) commits, as Part 3 does."""
    m = metrics.copy()
    bots = commits["author"].str.lower().str.contains("bot|renovate|dependabot|github-actions", na=False)
    bug = commits[commits["is_bugfix"].astype(bool) & ~bots & commits["path"].isin(files)].drop_duplicates(["sha", "path"])
    for p in [f for f in files if f in m.index]:
        b = bug[bug["path"] == p]
        m.loc[p, "bugfixes"] = b["sha"].nunique()
        for t in BUG_TYPES:
            m.loc[p, "bugs_" + t] = int((b["bug_type"] == t).sum())
        m.loc[p, "high_impact_bugs"] = int(b["bug_type"].isin(HIGH_IMPACT).sum())
        m.loc[p, "bugfix_share"] = round(m.loc[p, "bugfixes"] / m.loc[p, "commits"], 3) if m.loc[p, "commits"] else 0
    return m


def bug_commits_for(commits, files, results, limit=12):
    """Bug-fix commits behind an item, newest first, with type, source and reason (for the UI)."""
    c = commits[commits["path"].isin(files) & commits["is_bugfix"].astype(bool)].drop_duplicates("sha")
    c = c.sort_values("date", ascending=False).head(limit)
    return [{"sha": r.sha, "date": r.date[:10], "subject": str(r.subject)[:140], "type": r.bug_type,
             "source": getattr(r, "bug_source", "rules"),
             "reason": results.get(r.sha, {}).get("reason", ""),
             "confidence": results.get(r.sha, {}).get("confidence")} for r in c.itertuples()]