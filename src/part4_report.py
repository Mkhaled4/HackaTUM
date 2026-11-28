"""Part 4: findings.json + metrics.csv + modules.csv -> report.json + report.md
No single score: findings are grouped into fix-now items and per-section (module) reports.
The LLM only explains facts it is given; without an API key a template text is used."""
import hashlib, json, os, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DIMENSIONS = {"structure": ["cycle", "hub", "god_file", "unstable_dependency"],
              "change_risk": ["hotspot", "untested_churn", "hidden_coupling"],
              "knowledge": ["knowledge_risk"],
              "rules": ["violation"]}
DIM_OF = {t: d for d, ts in DIMENSIONS.items() for t in ts}
SINGLE_FILE = {"hotspot", "hub", "god_file", "knowledge_risk", "untested_churn"}
FIX_NOW = 10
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
    facts = json.dumps({"title": item["title"], "findings": [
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
        it["bugfixes"] = int(metrics.loc[metrics.index.intersection(files), "bugfixes"].sum())
        seen, it["locations"] = set(), []
        for l in (l for f in fs for l in f["locations"]):
            if (l["path"], l["start"], l["end"]) not in seen:
                seen.add((l["path"], l["start"], l["end"])); it["locations"].append(l)
        it["finding_ids"] = [f["id"] for f in fs]
    # transparent ordering, no blended score:
    # 1) more independent dimensions, 2) more bug-fix commits, 3) higher severity, 4) stable tiebreak
    items.sort(key=lambda i: (-len(i["dimensions"]), -i["bugfixes"], -i["max_severity"], i["key"]))
    for rank, it in enumerate(items, 1):
        it["rank"] = rank
    return items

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

    print(f"{name}: {len(fj['findings'])} findings -> {len(items)} items; explaining top {FIX_NOW} ...")
    wins = quick_wins(items)
    for it in items[:FIX_NOW] + wins:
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
              "sections": sec_list, "counts": fj["counts"]}
    json.dump(report, open(data / "report.json", "w"), indent=1)
    write_md(report, data / "report.md")

    for it in wins:
        print(f"  quick win: {it['title']}")
    for it in items[:FIX_NOW]:
        print(f"  #{it['rank']:2d} [{'+'.join(it['dimensions'])}] {it['title']}  (bug fixes: {it['bugfixes']})")


def write_md(r, path):
    L = [f"# Code quality report: {r['repo']}", f"Analysed commit `{r['head_sha'][:10]}`.", "",
         "## Fix first", ""]
    for it in r["fix_now"]:
        ex = it.get("explanation", {})
        L += [f"### {it['rank']}. {it['title']}",
              f"Dimensions: {', '.join(it['dimensions'])} · bug-fix commits: {it['bugfixes']}", "",
              ex.get("judgement", ""), "", f"**Why it matters:** {ex.get('why_it_matters', '')}",
              f"**Suggested action:** {ex.get('suggested_action', '')}", "", "Evidence:"]
        L += [f"- `{l['path']}` lines {l['start']}-{l['end']}: {l['why']}" for l in it["locations"][:5]]
        L.append("")
    L += ["## Quick wins", ""]
    for it in r["quick_wins"]:
        ex = it.get("explanation", {})
        L += [f"### {it['title']}", ex.get("judgement", ""), "",
              f"**Suggested action:** {ex.get('suggested_action', '')}", "", "Evidence:"]
        L += [f"- `{l['path']}` line {l['start']}: {l['why']}" for l in it["locations"][:5]]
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
    