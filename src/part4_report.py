"""Part 4: findings.json + metrics.csv + modules.csv -> report.json + report.md
No single score: findings are grouped into fix-now items and per-section (module) reports.
The LLM only explains facts it is given; without an API key a template text is used."""
import hashlib, json, math, os, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd
import classify_bugs

ROOT = Path(__file__).resolve().parent.parent
DIMENSIONS = {"structure": ["cycle", "hub", "god_file", "unstable_dependency"],
              "change_risk": ["hotspot", "untested_churn", "hidden_coupling"],
              "knowledge": ["knowledge_risk"],
              "rules": ["violation"]}
DIM_OF = {t: d for d, ts in DIMENSIONS.items() for t in ts}
SINGLE_FILE = {"hotspot", "hub", "god_file", "knowledge_risk", "untested_churn"}
BUG_TYPES = ["security", "crash", "data", "concurrency", "performance", "ui", "other"]
FIX_NOW = 10
REFINE_TOP = 30            # items whose bug-fix commits get LLM classification
QUICK_WINS = 5


# ---------------------------------------------------------------- LLM (optional)
def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))

def snippet(repo, loc, max_lines=60):
    try:
        lines = (repo / loc["path"]).read_text(errors="ignore").splitlines()
    except OSError:
        return ""
    s = max(1, loc.get("start", 1))
    e = min(len(lines), max(loc.get("end", s), s) , s + max_lines - 1)
    return "\n".join(f"{i}: {lines[i - 1]}" for i in range(s, e + 1))

PROMPT = """You review a software repository. Below are FACTS from static and git-history analysis
and the code they point to. Write a short judgement for a developer who must decide what to fix.
Rules: use only the facts and code given; cite file names and line numbers; no speculation beyond them.
Return JSON only: {{"judgement": "2-3 sentences", "why_it_matters": "1 sentence", "suggested_action": "1 concrete step"}}

FACTS:
{facts}

CODE:
{code}"""

def explain(item, repo, cache_dir):
    facts = json.dumps({"title": item["title"], "tier": item.get("tier"), "bug_fixes_by_type": item.get("bug_types"),
                        "findings": [
        {"type": f["type"], "title": f["title"], "evidence": f["evidence"]} for f in item["findings"]]}, indent=1)
    code = "\n\n".join(f"--- {l['path']} (lines {l['start']}-{l['end']}: {l['why']})\n{snippet(repo, l)}"
                       for l in item["locations"][:3])
    prompt = PROMPT.format(facts=facts, code=code)
    key = hashlib.sha256(prompt.encode()).hexdigest()[:16]
    cached = cache_dir / f"{key}.json"
    if cached.exists():
        return json.loads(cached.read_text())

    if not os.environ.get("LLM_API_KEY"):
        return template(item)
    from openai import OpenAI
    client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ.get("LLM_BASE_URL"))
    try:
        r = client.chat.completions.create(
            model=os.environ.get("LLM_MODEL", "gpt-4o-mini"), temperature=0,
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": prompt}])
        out = json.loads(r.choices[0].message.content)
        out["source"] = "llm:" + os.environ.get("LLM_MODEL", "gpt-4o-mini")
    except Exception as e:
        print("   LLM failed, using template:", str(e)[:120])
        return template(item)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(out, indent=1))
    return out

def template(item):
    types = ", ".join(sorted({f["type"].replace("_", " ") for f in item["findings"]}))
    return {"judgement": f"{item['title']}: flagged as {types}.",
            "why_it_matters": "Several independent signals point at the same code.",
            "suggested_action": "Review the cited lines first.", "source": "template"}


# ---------------------------------------------------------------- grouping
def build_items(findings, metrics):
    """Merge findings on the same file into one item; multi-file findings stay separate."""
    by_file, items = defaultdict(list), []
    for f in findings:
        if f["type"] in SINGLE_FILE and len(f["files"]) == 1:
            by_file[f["files"][0]].append(f)
        else:
            items.append({"key": f["id"], "title": f["title"], "findings": [f]})
    for path, fs in by_file.items():
        items.append({"key": path, "title": f"{'/'.join(Path(path).parts[-2:])}: " +
                      ", ".join(sorted({x['type'].replace('_', ' ') for x in fs})), "findings": fs})
    for it in items:
        fs = it["findings"]
        files = sorted({p for f in fs for p in f["files"]})
        it["files"] = files
        it["modules"] = sorted({mm for f in fs for mm in f["modules"]})
        it["types"] = sorted({f["type"] for f in fs})
        it["dimensions"] = sorted({DIM_OF[t] for t in it["types"]})
        it["max_severity"] = max(f["severity"] for f in fs)
        it["bugfixes"] = int(metrics.loc[metrics.index.intersection(files), "bugfixes"].max()) if len(
            metrics.index.intersection(files)) else 0
        seen, it["locations"] = set(), []
        for l in (l for f in fs for l in f["locations"]):
            if (l["path"], l["start"], l["end"]) not in seen:
                seen.add((l["path"], l["start"], l["end"])); it["locations"].append(l)
        it["finding_ids"] = [f["id"] for f in fs]
        rows = metrics.loc[metrics.index.intersection(files)]
        it["bug_types"] = {t: int(rows["bugs_" + t].sum()) for t in BUG_TYPES if rows["bugs_" + t].sum() > 0}
        # compare by the worst single file, so findings spanning many files don't win by summing
        it["high_impact_bugs"] = int(rows["high_impact_bugs"].max()) if len(rows) else 0
        it["high_impact_total"] = int(rows["high_impact_bugs"].sum())
        it["worst_file"] = rows["high_impact_bugs"].idxmax() if len(rows) and it["high_impact_bugs"] else None
        it["structural"] = bool(set(it["dimensions"]) & {"structure", "rules"})
        it["hard_to_fix"] = bool(set(it["types"]) & {"knowledge_risk", "untested_churn"}) or bool(
            ((rows["top_author_share"] >= 0.8) & (rows["focused_commits"] >= 5)).any())
    assign_tiers(items)
    # order: tier, then high-impact bugs, independent dimensions, all bug fixes, severity, stable tiebreak
    items.sort(key=lambda i: (i["tier"], -i["high_impact_bugs"], -len(i["dimensions"]), -i["bugfixes"],
                              -i["max_severity"], i["key"]))
    for rank, it in enumerate(items, 1):
        it["rank"] = rank
    return items

P1_PERCENTILE = 0.90       # P1 needs high-impact bugs in the repo's top 10% ...
P1_MIN = 3                 # ... and at least this many

def assign_tiers(items):
    """Transparent tiers, no blended score. The P1 bar is relative to the repo, so busy repos don't flood P1:
         P1 = structural cause AND high-impact bug fixes >= max(P1_MIN, 90th percentile of items with any)
         P2 = some bug-fix history AND a structural cause or hotspot, or high-impact bugs without a structural cause
         P3 = structural smell without bug evidence yet (watch list)"""
    hi = pd.Series([i["high_impact_bugs"] for i in items if i["high_impact_bugs"] > 0], dtype=float)
    bar = max(P1_MIN, int(math.ceil(hi.quantile(P1_PERCENTILE)))) if len(hi) else P1_MIN
    for it in items:
        if it["structural"] and it["high_impact_bugs"] >= bar:
            it["tier"] = "P1"
        elif (it["bugfixes"] >= 1 and (it["structural"] or "hotspot" in it["types"])) or it["high_impact_bugs"] >= P1_MIN:
            it["tier"] = "P2"
        else:
            it["tier"] = "P3"
        it["p1_bar"] = bar
    return bar

def quick_wins(items):
    """Cheap, concrete fixes: cycles broken by cutting <=5 imports, rule violations with <=10 imports."""
    out = []
    for it in items:
        f = it["findings"][0]
        if f["type"] == "cycle" and 0 < f["evidence"].get("imports_back_direction", 99) <= 5:
            out.append((f["evidence"]["imports_back_direction"], -f["evidence"]["imports_main_direction"], it))
        elif f["type"] == "violation" and f["evidence"]["violations"] <= 10:
            out.append((f["evidence"]["violations"], 0, it))
    out.sort(key=lambda x: (x[0], x[1], x[2]["key"]))
    return [it for _, _, it in out[:QUICK_WINS]]


def main(name):
    load_env()
    data, repo = ROOT / "data" / name, ROOT / "repos" / name
    fj = json.load(open(data / "findings.json"))
    metrics = pd.read_csv(data / "metrics.csv", index_col="path")
    modules = pd.read_csv(data / "modules.csv", index_col="module")
    items = build_items(fj["findings"], metrics)

    # on-demand LLM bug classification: only the commits behind the current top problems
    commits = pd.read_csv(data / "commits.csv")
    meta = json.load(open(data / "meta.json"))
    files = sorted({p for it in items[:REFINE_TOP] for p in it["files"][:20]})
    results = classify_bugs.classify(name, repo, meta, commits, files, data)
    if results:
        commits = classify_bugs.apply(commits, results)
        metrics = classify_bugs.recount(metrics, commits, files)
        items = build_items(fj["findings"], metrics)
    json.dump(results, open(data / "bug_classifications.json", "w"), indent=1)
    if "bug_source" not in commits:
        commits["bug_source"] = "rules"

    print(f"{name}: {len(fj['findings'])} findings -> {len(items)} items; explaining top {FIX_NOW} ...")
    wins = quick_wins(items)
    for it in items[:FIX_NOW] + wins:
        it["bug_commits"] = classify_bugs.bug_commits_for(commits, it["files"], results)
        it["explanation"] = explain(it, repo, data / "llm_cache")

    # per-section (module) report, grouped by dimension
    sections = {}
    for mod, r in modules.iterrows():
        sec = {"module": mod, "files": int(r["files"]), "nloc": int(r["nloc"]), "commits": int(r["commits"]),
               "bugfixes": int(r["bugfixes"]), "instability": float(r["instability"]),
               "in_cycle": int(r["cycle_group"]) >= 0,
               "dimensions": {d: [] for d in DIMENSIONS}}
        sections[mod] = sec
    for f in fj["findings"]:
        for mod in f["modules"]:
            if mod in sections:
                sections[mod]["dimensions"][DIM_OF[f["type"]]].append(f["id"])
    mstats = metrics.groupby("module")[["commits_before", "commits_after"]].sum()
    for mod, sec in sections.items():
        b, a = (mstats.loc[mod].tolist() if mod in mstats.index else (0, 0))
        sec["activity_before"], sec["activity_after"] = int(b), int(a)
        sec["flagged"] = sum(len(v) for v in sec["dimensions"].values())
    sec_list = sorted(sections.values(), key=lambda s: (-s["flagged"], -s["bugfixes"], s["module"]))

    report = {"repo": name, "head_sha": fj["head_sha"], "schema_version": 1,
              "fix_now": items[:FIX_NOW], "quick_wins": wins, "all_items": [{k: v for k, v in i.items() if k != "locations"}
                                                       for i in items[FIX_NOW:]],
              "sections": sec_list, "counts": fj["counts"],
              "tiers": {t: sum(1 for i in items if i["tier"] == t) for t in ("P1", "P2", "P3")},
              "tier_rules": {"p1_min_high_impact_bugs": items[0]["p1_bar"] if items else P1_MIN,
                             "p1": "structural cause and high-impact bug fixes in the repo's top 10%",
                             "p2": "bug-fix history and a structural cause or hotspot",
                             "p3": "structural smell without bug evidence yet"},
              "bug_classification": {"classified_commits": len(results),
                                     "by_llm": sum(1 for r in results.values() if r.get("source") == "llm"),
                                     "rejected_as_not_bug": sum(1 for r in results.values() if not r["is_bug"])}}
    json.dump(report, open(data / "report.json", "w"), indent=1)
    write_md(report, data / "report.md")

    for it in wins:
        print(f"  quick win: {it['title']}")
    for it in items[:FIX_NOW]:
        print(f"  #{it['rank']:2d} {it['tier']} {it['title']}  (bug fixes {it['bugfixes']}, high-impact {it['high_impact_bugs']}: {it['bug_types']})")
    print("  tiers:", report["tiers"], "| P1 bar:", report["tier_rules"]["p1_min_high_impact_bugs"], "high-impact bug fixes")


def write_md(r, path):
    L = [f"# Code quality report: {r['repo']}", f"Analysed commit `{r['head_sha'][:10]}`.", "",
         "## Fix first", ""]
    for it in r["fix_now"]:
        ex = it.get("explanation", {})
        L += [f"### {it['rank']}. [{it['tier']}] {it['title']}",
              f"Dimensions: {', '.join(it['dimensions'])} · bug-fix commits: {it['bugfixes']} "
              f"(high-impact: {it['high_impact_bugs']}; by type: {it['bug_types']})", "",
              ex.get("judgement", ""), "", f"**Why it matters:** {ex.get('why_it_matters', '')}",
              f"**Suggested action:** {ex.get('suggested_action', '')}", "", "Evidence:"]
        L += [f"- `{l['path']}` lines {l['start']}-{l['end']}: {l.get('action') or l['why']}" for l in it["locations"][:5]]
        L.append("")
    L += ["## Quick wins", ""]
    for it in r["quick_wins"]:
        ex = it.get("explanation", {})
        L += [f"### {it['title']}", ex.get("judgement", ""), "",
              f"**Suggested action:** {ex.get('suggested_action', '')}", "", "Evidence:"]
        L += [f"- `{l['path']}` line {l['start']}: {l.get('action') or l['why']}" for l in it["locations"][:5]]
        L.append("")
    L += ["## Sections", "", "| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |",
          "|---|---|---|---|---|---|---|"]
    for s in r["sections"]:
        if s["flagged"]:
            d = s["dimensions"]
            L.append(f"| `{s['module']}` | {s['files']} | {s['bugfixes']} | {len(d['structure'])} | "
                     f"{len(d['change_risk'])} | {len(d['knowledge'])} | {len(d['rules'])} |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])