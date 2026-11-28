"""Part 3: graph.json + commits.csv -> metrics.csv, modules.csv, findings.json"""
import hashlib, itertools, json, math, os, subprocess, sys
from collections import Counter, defaultdict
from fnmatch import fnmatch
from multiprocessing import Pool
from pathlib import Path
import lizard
import networkx as nx
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parent.parent
CODE_EXT = {".java", ".ts", ".tsx", ".js", ".jsx", ".py", ".go", ".kt", ".xtend"}
MAX_COMMIT_FILES = 30          # bigger commits (refactors, formatting) are ignored for co-change
BOTS = ("bot", "renovate", "dependabot", "github-actions")
TOP_N = 20                     # max findings per type


# ---------------------------------------------------------------- helpers
def fid(kind, files):
    return hashlib.sha1((kind + "|" + "|".join(sorted(files))).encode()).hexdigest()[:10]

def pct_rank(s):
    return s.rank(pct=True, method="average").fillna(0)

def short(p):
    """parent/name, e.g. 'charts/api.py' instead of 'api.py'"""
    return "/".join(Path(p).parts[-2:])

def lizard_file(args):
    repo, path = args
    try:
        fi = lizard.analyze_file(str(repo / path))
    except Exception:
        return path, None
    fns = fi.function_list
    worst = max(fns, key=lambda f: f.cyclomatic_complexity, default=None)
    return path, {"nloc": fi.nloc, "functions": len(fns),
                  "ccn_total": sum(f.cyclomatic_complexity for f in fns),
                  "ccn_max": worst.cyclomatic_complexity if worst else 0,
                  "worst_fn": worst.name if worst else "",
                  "worst_fn_start": worst.start_line if worst else 0,
                  "worst_fn_end": worst.end_line if worst else 0,
                  "long_fns": sum(1 for f in fns if f.nloc > 60)}

class Lines:
    """Finds the line where `src` imports `tgt` (for traceability)."""
    def __init__(self, repo):
        self.repo, self.cache = repo, {}
    def import_line(self, src, tgt):
        if src not in self.cache:
            try:
                self.cache[src] = (self.repo / src).read_text(errors="ignore").splitlines()[:400]
            except OSError:
                self.cache[src] = []
        stem = Path(tgt).stem if Path(tgt).suffix else Path(tgt).name
        if stem in ("index", "__init__"):
            stem = Path(tgt).parent.name
        hits = [i for i, l in enumerate(self.cache[src], 1) if stem in l]
        imp = [i for i in hits if any(k in self.cache[src][i - 1] for k in ("import", "from", "require"))]
        return (imp or hits or [1])[0]


# ---------------------------------------------------------------- main
def main(name):
    repo, data = ROOT / "repos" / name, ROOT / "data" / name
    analyses = yaml.safe_load(open(ROOT / "configs" / "analyses.yaml"))[name]
    rules = yaml.safe_load(open(ROOT / "configs" / "rules.yaml")).get(name) or []
    graph = json.load(open(data / "graph.json"))
    meta = json.load(open(data / "meta.json"))
    commits = pd.read_csv(data / "commits.csv")
    lines = Lines(repo)

    # ---- which part / module does a path belong to
    def part_of(path):
        best = None
        for part, cfg in analyses.items():
            src = os.path.normpath(cfg["source"])
            if src == "." or path == src or path.startswith(src + "/"):
                if best is None or len(src) > len(os.path.normpath(analyses[best]["source"])):
                    best = part
        return best

    def module_of(path):
        part = part_of(path)
        if part is None:
            return os.path.dirname(path)
        cfg = analyses[part]
        src = os.path.normpath(cfg["source"])
        rel = path if src == "." else path[len(src) + 1:]
        dirs = rel.split("/")[:-1] if Path(rel).suffix else rel.split("/")
        mod = "/".join(dirs[:cfg.get("module_depth", 1)])
        return os.path.normpath(os.path.join(src, mod)) if mod else src

    # ---- graph
    G = nx.DiGraph()
    for n in graph["nodes"]:
        G.add_node(n["id"], **n)
    G.add_edges_from((e["source"], e["target"]) for e in graph["edges"])

    def node_of(path):                       # Go: files live inside package nodes
        if path in G:
            return path
        d = os.path.dirname(path)
        return d if d in G else None

    # ---- current source files (any language)
    tracked = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True).stdout.split("\n")
    layer_of = dict(zip(commits["path"], commits["layer"]))
    src_files = [p for p in tracked if Path(p).suffix in CODE_EXT and part_of(p) is not None
                 and layer_of.get(p, "backend") in ("frontend", "backend")
                 and not any(x in p for x in ("/test/", "/tests/", ".spec.", ".test.", "_test.go", "/xtend-gen/", "/src-gen/", "/node_modules/",
 "storetest/", "plugintest/", "testlib/", "/mocks/", "/fixtures/", "/stories/", ".stories.", "/__mocks__/"))]
    print(f"{name}: {len(src_files)} source files, running lizard ...", flush=True)
    with Pool() as pool:
        liz = dict(pool.map(lizard_file, [(repo, p) for p in src_files], chunksize=50))

    # ---- history per file
    c = commits[~commits["author"].str.lower().str.contains("|".join(BOTS), na=False)].copy()
    c["churn"] = c["added"] + c["deleted"]
    sha_has_test = c.groupby("sha")["is_test"].any()
    c["with_test"] = c["sha"].map(sha_has_test)
    g = c.groupby("path")
    files_per_sha = c.groupby("sha")["path"].transform("size")
    focused = c[files_per_sha <= MAX_COMMIT_FILES]          # bulk refactors/moves say little about who knows a file
    gf = focused.groupby("path")
    hist = pd.DataFrame({
        "commits": g["sha"].nunique(),
        "bugfixes": c[c["is_bugfix"]].groupby("path")["sha"].nunique(),
        "churn": g["churn"].sum(),
        "authors": g["author"].nunique(),
        "focused_commits": gf["sha"].nunique(),
        "top_author_share": gf["author"].agg(lambda a: a.value_counts(normalize=True).iloc[0]),
        "test_cochange": g["with_test"].mean(),
        "last_change": g["date"].max(),
        "commits_before": c[c["window"] == "before"].groupby("path")["sha"].nunique(),
        "commits_after": c[c["window"] == "after"].groupby("path")["sha"].nunique(),
    }).fillna({"bugfixes": 0, "commits_before": 0, "commits_after": 0})
    BUG_TYPES = ["security", "crash", "data", "concurrency", "performance", "ui", "other"]
    bt = c[c["is_bugfix"]].drop_duplicates(["sha", "path"]).pivot_table(index="path", columns="bug_type", values="sha",
                                                                         aggfunc="count", fill_value=0)
    for t in BUG_TYPES:
        hist["bugs_" + t] = bt[t] if t in bt.columns else 0
    hist[["bugs_" + t for t in BUG_TYPES]] = hist[["bugs_" + t for t in BUG_TYPES]].fillna(0)
    hist["high_impact_bugs"] = hist[["bugs_security", "bugs_crash", "bugs_data", "bugs_concurrency"]].sum(axis=1)

    # ---- file metrics table
    rows = []
    for p in src_files:
        l = liz.get(p) or {}
        n = node_of(p)
        rows.append({"path": p, "part": part_of(p), "module": module_of(p),
                     "language": Path(p).suffix.lstrip("."), "graph_node": n,
                     "fan_in": G.nodes[n]["fan_in"] if n else 0, "fan_out": G.nodes[n]["fan_out"] if n else 0,
                     "instability": G.nodes[n]["instability"] if n else 0, **l})
    m = pd.DataFrame(rows).set_index("path").join(hist, how="left")
    m["top_author_share"] = m["top_author_share"].fillna(0)
    for col in ("high_impact_bugs", "bugs_security", "bugs_crash", "bugs_data", "bugs_concurrency", "bugs_performance",
                "bugs_ui", "bugs_other", "commits", "focused_commits", "bugfixes", "churn", "authors", "commits_before", "commits_after", "nloc",
                "functions", "ccn_total", "ccn_max", "long_fns"):
        m[col] = m[col].fillna(0).astype(int)
    active = m["commits"] > 0
    m["hotspot_score"] = 0.0
    m.loc[active, "hotspot_score"] = (pct_rank(m.loc[active, "commits"]) *
                                      pct_rank(m.loc[active, "ccn_total"])).round(3)
    m["bugfix_share"] = (m["bugfixes"] / m["commits"].where(m["commits"] > 0)).fillna(0).round(3)
    m.to_csv(data / "metrics.csv")

    # ---- module graph + module table
    mod_of_node = {n: module_of(n) for n in G}
    M = nx.DiGraph()
    examples = defaultdict(list)             # (modA, modB) -> file edges
    for s, t in G.edges():
        a, b = mod_of_node[s], mod_of_node[t]
        if a != b:
            M.add_edge(a, b, weight=M.get_edge_data(a, b, {"weight": 0})["weight"] + 1)
            examples[(a, b)].append((s, t))
    mods = m.groupby("module").agg(files=("nloc", "size"), nloc=("nloc", "sum"), commits=("commits", "sum"),
                                   bugfixes=("bugfixes", "sum"), ccn_total=("ccn_total", "sum"))
    mods["bugfix_share"] = (mods["bugfixes"] / mods["commits"].where(mods["commits"] > 0)).fillna(0).round(3)
    mods["fan_in"] = [M.in_degree(x) if x in M else 0 for x in mods.index]
    mods["fan_out"] = [M.out_degree(x) if x in M else 0 for x in mods.index]
    tot = mods["fan_in"] + mods["fan_out"]
    mods["instability"] = (mods["fan_out"] / tot.where(tot > 0)).fillna(0).round(3)
    sccs = [s for s in nx.strongly_connected_components(M) if len(s) > 1]
    in_scc = {x: i for i, s in enumerate(sccs) for x in s}
    mods["cycle_group"] = [in_scc.get(x, -1) for x in mods.index]
    mods.to_csv(data / "modules.csv")
    inst = mods["instability"].to_dict()

    findings = []
    def add(kind, title, files, severity, evidence, locations, modules=()):
        findings.append({"id": fid(kind, files or list(modules)), "type": kind, "title": title,
                         "severity": round(float(min(1.0, max(0.0, severity))), 3),
                         "files": sorted(files), "modules": sorted(modules),
                         "evidence": evidence, "locations": locations})

    # 1. hotspots: changed often AND complex
    hs = m[active & (m["ccn_total"] > 0)].sort_values("hotspot_score", ascending=False).head(TOP_N)
    for p, r in hs.iterrows():
        add("hotspot", f"{short(p)} changes often and is complex", [p], r["hotspot_score"],
            {k: (r[k].item() if hasattr(r[k], "item") else r[k]) for k in
             ("commits", "bugfixes", "bugfix_share", "high_impact_bugs", "churn", "authors", "ccn_total", "ccn_max", "nloc", "functions")}
            | {"bug_types": {t: int(r["bugs_" + t]) for t in BUG_TYPES if r["bugs_" + t] > 0}},
            [{"path": p, "start": int(r["worst_fn_start"]), "end": int(r["worst_fn_end"]),
              "why": f"most complex function {r['worst_fn']} (complexity {int(r['ccn_max'])})"}],
            [r["module"]])

    # 2. cycles between modules: one finding per mutual pair, weakest direction = what to cut
    pair_f = []
    for s in sccs:
        for a, b in itertools.combinations(sorted(s), 2):
            if M.has_edge(a, b) and M.has_edge(b, a):
                ab, ba = M[a][b]["weight"], M[b][a]["weight"]
                (fa, fb, strong, weak) = (b, a, ab, ba) if ba <= ab else (a, b, ba, ab)
                back = examples[(fa, fb)]    # the weaker direction: fewer imports to remove
                pair_f.append((weak, strong, fa, fb, back))
    pair_f.sort(key=lambda x: (-x[1], x[0], x[2]))
    for weak, strong, fa, fb, back in pair_f[:TOP_N]:
        files = sorted({x for e in back for x in e})[:20]
        add("cycle", f"{short(fa)} and {short(fb)} depend on each other",
            files, min(1, math.log1p(strong) / math.log1p(200)) * (1 if weak <= 5 else 0.8),
            {"imports_main_direction": strong, "imports_back_direction": weak,
             "cut_these": [f"{s} -> {t}" for s, t in back[:10]]},
            [{"path": s, "start": lines.import_line(s, t), "end": lines.import_line(s, t),
              "why": f"imports {Path(t).name}, closing the cycle"} for s, t in back[:5]],
            [fa, fb])
    for i, s in enumerate(sorted(sccs, key=len, reverse=True)[:3]):
        if len(s) > 2:
            add("cycle", f"{len(s)} modules form one dependency tangle", [], min(1, len(s) / 20),
                {"modules": len(s), "imports_inside": sum(M[a][b]["weight"] for a, b in M.subgraph(s).edges())},
                [], list(s))

    # 3. hubs: many incoming AND many outgoing dependencies
    nodes = pd.DataFrame([G.nodes[n] for n in G])
    if len(nodes):
        fi_t, fo_t = max(10, nodes["fan_in"].quantile(.95)), max(10, nodes["fan_out"].quantile(.95))
        hubs = nodes[(nodes["fan_in"] >= fi_t) & (nodes["fan_out"] >= fo_t)].copy()
        hubs["s"] = pct_rank(nodes["fan_in"])[hubs.index] * pct_rank(nodes["fan_out"])[hubs.index]
        for _, r in hubs.sort_values("s", ascending=False).head(TOP_N).iterrows():
            add("hub", f"{short(r['id'])} is a dependency hub", [r["id"]], r["s"],
                {"fan_in": int(r["fan_in"]), "fan_out": int(r["fan_out"]), "thresholds": [fi_t, fo_t]},
                [{"path": r["id"], "start": 1, "end": 1, "why": "imported by and importing many files"}],
                [module_of(r["id"])])

    # 4. god files: very large and many functions
    big_t = max(800, m["nloc"].quantile(.99))
    for p, r in m[(m["nloc"] >= big_t) & (m["functions"] >= 10)].sort_values("nloc", ascending=False).head(TOP_N).iterrows():
        add("god_file", f"{short(p)} is very large ({int(r['nloc'])} lines)", [p],
            min(1, r["nloc"] / (3 * big_t)),
            {"nloc": int(r["nloc"]), "functions": int(r["functions"]), "long_functions": int(r["long_fns"]),
             "threshold": int(big_t)},
            [{"path": p, "start": int(r["worst_fn_start"]), "end": int(r["worst_fn_end"]),
              "why": f"largest complexity in {r['worst_fn']}"}], [r["module"]])

    # 5. unstable dependencies: a stable module depends on clearly less stable modules
    ud = []
    for a in M:
        deps = [b for b in M.successors(a) if inst.get(b, 0) > inst.get(a, 0) + 0.25]
        if M.in_degree(a) >= 5 and len(deps) >= 3 and len(deps) / max(1, M.out_degree(a)) >= 0.3:
            ud.append((len(deps) / M.out_degree(a), a, deps))
    for share, a, deps in sorted(ud, reverse=True)[:TOP_N]:
        ex = [e for b in deps for e in examples[(a, b)][:1]]
        add("unstable_dependency", f"Stable module {short(a)} depends on less stable modules",
            sorted({s for s, _ in ex})[:20], share,
            {"instability": inst.get(a), "unstable_targets": {b: inst.get(b) for b in deps[:10]},
             "dependents": M.in_degree(a)},
            [{"path": s, "start": lines.import_line(s, t), "end": lines.import_line(s, t),
              "why": f"depends on less stable {Path(t).name}"} for s, t in ex[:5]], [a])

    # 6. hidden coupling: files changing together across modules without any import between them
    code = c[c["path"].isin(m.index)]
    per_sha = code.groupby("sha")["path"].apply(lambda x: sorted(set(x)))
    per_sha = per_sha[per_sha.map(len).between(2, MAX_COMMIT_FILES)]
    pairs = Counter(pr for files in per_sha for pr in itertools.combinations(files, 2))
    n_changes = Counter(p for files in per_sha for p in files)
    hc = []
    for (a, b), co in pairs.items():
        if co < 5:
            continue
        conf = co / min(n_changes[a], n_changes[b])
        if conf < 0.5 or module_of(a) == module_of(b):
            continue
        na, nb = node_of(a), node_of(b)
        if na and nb and (G.has_edge(na, nb) or G.has_edge(nb, na) or na == nb):
            continue
        hc.append((co * conf, co, conf, a, b))
    for score, co, conf, a, b in sorted(hc, reverse=True)[:TOP_N]:
        add("hidden_coupling", f"{short(a)} and {short(b)} change together without an import",
            [a, b], min(1, score / 20),
            {"changed_together": co, "confidence": round(conf, 2), "static_dependency": False},
            [{"path": a, "start": 1, "end": 1, "why": f"co-changed {co} times"},
             {"path": b, "start": 1, "end": 1, "why": f"co-changed {co} times"}],
            [module_of(a), module_of(b)])

    # 7. knowledge risk: hotspot-ish files mostly changed by one person
    kr = m[(m["focused_commits"] >= 10) & (m["top_author_share"] >= 0.8) & (m["hotspot_score"] >= 0.5)]
    for p, r in kr.sort_values("commits", ascending=False).head(TOP_N).iterrows():
        add("knowledge_risk", f"{short(p)} is mostly maintained by one person", [p],
            r["top_author_share"] * r["hotspot_score"],
            {"commits": int(r["commits"]), "focused_commits": int(r["focused_commits"]), "authors": int(r["authors"]),
             "top_author_share": round(r["top_author_share"], 2)},
            [{"path": p, "start": 1, "end": 1, "why": "single maintainer"}], [r["module"]])

    # 8. untested churn: hotspots that usually change without tests
    ut = m[(m["hotspot_score"] >= 0.6) & (m["commits"] >= 10) & (m["test_cochange"] < 0.2)]
    for p, r in ut.sort_values("hotspot_score", ascending=False).head(TOP_N).iterrows():
        add("untested_churn", f"{short(p)} changes often without its tests", [p],
            r["hotspot_score"] * (1 - r["test_cochange"]),
            {"commits": int(r["commits"]), "share_with_tests": round(r["test_cochange"], 2)},
            [{"path": p, "start": int(r["worst_fn_start"]), "end": int(r["worst_fn_end"]),
              "why": "complex code changed without test changes"}], [r["module"]])

    # 9. architecture rule violations
    for rule in rules:
        bad = [(s, t) for s, t in G.edges() if fnmatch(s, rule["from"]) and any(fnmatch(t, x) for x in rule["to"])]
        if bad:
            add("violation", f"{rule['name']} ({len(bad)} imports)", sorted({s for s, _ in bad})[:20],
                min(1, math.log1p(len(bad)) / math.log1p(100)),
                {"rule": rule["name"], "violations": len(bad), "examples": [f"{s} -> {t}" for s, t in bad[:10]]},
                [{"path": s, "start": lines.import_line(s, t), "end": lines.import_line(s, t),
                  "why": f"imports {Path(t).name}"} for s, t in bad[:5]],
                sorted({module_of(s) for s, _ in bad})[:10])

    out = {"repo": name, "head_sha": meta["head_sha"], "schema_version": 1,
           "counts": dict(Counter(f["type"] for f in findings)),
           "findings": sorted(findings, key=lambda f: (f["type"], -f["severity"], f["id"]))}
    json.dump(out, open(data / "findings.json", "w"), indent=1)

    print(f"{len(m)} files, {len(mods)} modules, {len(sccs)} module cycle groups")
    for kind, n in out["counts"].items():
        top = [f for f in out["findings"] if f["type"] == kind][:2]
        print(f"  {kind:20s} {n:3d}   e.g. {' | '.join(f['title'] for f in top)}")

if __name__ == "__main__":
    main(sys.argv[1])