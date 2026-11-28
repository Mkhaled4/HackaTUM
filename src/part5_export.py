"""Part 5: data/<repo>/* -> exports/<repo>/ (JSON, CSV, SARIF) + exports/index.json for the web UI"""
import csv, json, shutil, sys
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RULE_TEXT = {
    "hotspot": "Changes often and is complex",
    "cycle": "Modules depend on each other",
    "hub": "Many incoming and outgoing dependencies",
    "god_file": "Very large file with many functions",
    "unstable_dependency": "Stable module depends on less stable modules",
    "hidden_coupling": "Files change together without an import",
    "knowledge_risk": "Mostly changed by one person",
    "untested_churn": "Changes often without its tests",
    "violation": "Breaks an architecture rule",
}

def web_url(meta):
    url = meta["url"].removesuffix(".git")
    return url.replace("git@github.com:", "https://github.com/")

def module_graph(graph, metrics):
    mod_of = metrics["module"].to_dict()
    node_mod = {}
    for n in graph["nodes"]:                       # Go package nodes: module of any file inside
        node_mod[n["id"]] = mod_of.get(n["id"]) or next(
            (m for p, m in mod_of.items() if p.startswith(n["id"] + "/")), None)
    w = defaultdict(int)
    for e in graph["edges"]:
        a, b = node_mod.get(e["source"]), node_mod.get(e["target"])
        if a and b and a != b:
            w[(a, b)] += 1
    return [{"source": a, "target": b, "weight": c} for (a, b), c in sorted(w.items())]

def main(name):
    data, out = ROOT / "data" / name, ROOT / "exports" / name
    out.mkdir(parents=True, exist_ok=True)
    meta = json.load(open(data / "meta.json"))
    graph = json.load(open(data / "graph.json"))
    findings = json.load(open(data / "findings.json"))
    report = json.load(open(data / "report.json"))
    metrics = pd.read_csv(data / "metrics.csv", index_col="path")

    # explanations per finding id (from report items)
    expl = {}
    for it in report["fix_now"] + report["quick_wins"]:
        for fid in it["finding_ids"]:
            expl.setdefault(fid, it.get("explanation"))
    for f in findings["findings"]:
        if f["id"] in expl:
            f["explanation"] = expl[f["id"]]

    meta_out = {**meta, "web_url": web_url(meta), "schema_version": 1,
                "files": int(len(metrics)), "modules": int(metrics["module"].nunique()),
                "finding_counts": findings["counts"]}
    json.dump(meta_out, open(out / "meta.json", "w"), indent=1)
    json.dump(graph, open(out / "graph.json", "w"))
    json.dump({"edges": module_graph(graph, metrics)}, open(out / "module_graph.json", "w"))
    json.dump(findings, open(out / "findings.json", "w"), indent=1)
    json.dump(report, open(out / "report.json", "w"), indent=1)
    for f in ("metrics.csv", "modules.csv", "report.md"):
        if (data / "progress.json").exists():
            shutil.copy(data / "progress.json", out / "progress.json")
        shutil.copy(data / f, out / f)

    # flat CSV of findings
    with open(out / "findings.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "type", "title", "severity", "files", "modules", "first_location", "evidence", "judgement"])
        for f in findings["findings"]:
            loc = f["locations"][0] if f["locations"] else None
            w.writerow([f["id"], f["type"], f["title"], f["severity"], ";".join(f["files"]), ";".join(f["modules"]),
                        f"{loc['path']}:{loc['start']}" if loc else "", json.dumps(f["evidence"]),
                        (f.get("explanation") or {}).get("judgement", "")])

    # SARIF 2.1.0 (GitHub code scanning, VS Code SARIF viewer, CI tools)
    results = []
    for f in findings["findings"]:
        locs = [{"physicalLocation": {"artifactLocation": {"uri": l["path"]},
                                      "region": {"startLine": max(1, l["start"]), "endLine": max(1, l["end"], l["start"])}},
                 "message": {"text": l["why"]}} for l in f["locations"][:5]]
        if not locs and f["files"]:
            locs = [{"physicalLocation": {"artifactLocation": {"uri": f["files"][0]}, "region": {"startLine": 1}}}]
        if not locs:
            continue
        text = f["title"] + ((". " + f["explanation"]["judgement"]) if f.get("explanation") else "")
        results.append({"ruleId": f["type"], "level": "warning" if f["severity"] >= 0.7 else "note",
                        "message": {"text": text}, "locations": locs[:1], "relatedLocations": locs[1:],
                        "partialFingerprints": {"findingId": f["id"]},
                        "properties": {"severity": f["severity"], "evidence": f["evidence"]}})
    sarif = {"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
             "runs": [{"tool": {"driver": {"name": "repo-judge", "informationUri": "https://github.com/Mkhaled4",
                                           "rules": [{"id": k, "shortDescription": {"text": v}} for k, v in RULE_TEXT.items()]}},
                       "versionControlProvenance": [{"repositoryUri": web_url(meta), "revisionId": meta["head_sha"]}],
                       "results": results}]}
    json.dump(sarif, open(out / "findings.sarif", "w"), indent=1)

    # index of all exported repos (for the UI)
    idx_path = ROOT / "exports" / "index.json"
    idx = json.load(open(idx_path)) if idx_path.exists() else {"repos": []}
    idx["repos"] = sorted(set(idx["repos"]) | {name})
    json.dump(idx, open(idx_path, "w"), indent=1)
    print(f"{name}: exported {len(findings['findings'])} findings, {len(results)} SARIF results -> {out}")

if __name__ == "__main__":
    main(sys.argv[1])