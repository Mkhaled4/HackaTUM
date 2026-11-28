"""Part 3: graph.json + commits.csv -> metrics.csv, modules.csv, findings.json"""
import re, hashlib, itertools, json, math, os, subprocess, sys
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
    """Reads source files to point at exact lines: the import to remove, the code that uses it, a function."""
    COMMENT = re.compile(r"^\s*(?:\*|//|#|/\*)")
    IMPORT = re.compile(r"^\s*(?:import|from|export .* from|package|#include)\b|\brequire\(")

    def __init__(self, repo):
        self.repo, self.cache = repo, {}

    def text(self, src):
        if src not in self.cache:
            try:
                self.cache[src] = (self.repo / src).read_text(errors="ignore").splitlines()
            except OSError:
                self.cache[src] = []
        return self.cache[src]

    def code(self, src, line):
        t = self.text(src)
        return t[line - 1].strip()[:160] if 0 < line <= len(t) else ""

    def import_line(self, src, tgt):
        t = self.text(src)[:600]
        stem = Path(tgt).stem if Path(tgt).suffix else Path(tgt).name
        if stem in ("index", "__init__"):
            stem = Path(tgt).parent.name
        hits = [i for i, l in enumerate(t, 1) if stem in l]
        imp = [i for i in hits if any(k in t[i - 1] for k in ("import", "from", "require"))]
        return (imp or hits or [1])[0]

    def imported_names(self, line_text, tgt):
        """Names the import brings in: {A, B} (TS), last segment (Java), 'import a, b' (Python), package (Go)."""
        m = re.search(r"\{([^}]*)\}", line_text)
        if m:
            return [n.split(" as ")[-1].strip() for n in m.group(1).split(",") if n.strip()]
        m = re.search(r"\.(\w+)\s*;", line_text)                                    # Java
        if m and m.group(1) != "*":
            return [m.group(1)]
        m = re.search(r"\bimport\s+([\w ,]+)$", line_text)                          # Python
        if m and "from" in line_text:
            return [n.split(" as ")[-1].strip() for n in m.group(1).split(",") if n.strip()]
        m = re.search(r'(?:(\w+)\s+)?"[^"]*/(\w+)"', line_text)                       # Go
        if m:
            return [m.group(1) or m.group(2)]
        m = re.search(r"import\s+(\w+)\s+from", line_text)                            # default import
        if m:
            return [m.group(1)]
        return [Path(tgt).stem]

    def uses(self, src, tgt, imp_line, limit=6):
        """Lines in src (outside the import block) that use what the import brings in."""
        t = self.text(src)
        names = [n for n in self.imported_names(self.code(src, imp_line), tgt) if len(n) > 1]
        if not names:
            return []
        rx = re.compile(r"\b(?:" + "|".join(map(re.escape, names)) + r")\b")
        return [i for i, l in enumerate(t, 1) if i != imp_line and not self.IMPORT.search(l) and not self.COMMENT.match(l) and rx.search(l)][:limit]

    BARREL_NAMES = {"index.ts", "index.tsx", "index.js", "index.jsx", "__init__.py"}
    REEXPORT = re.compile(r"^\s*(?:export\s+(?:\*|\{|type\s*\{).*from|import\b|from\s+\S+\s+import|__all__)")

    def is_barrel(self, src):
        """index.ts / __init__.py that only re-exports: a doorway, not a real hub."""
        if Path(src).name not in self.BARREL_NAMES:
            return False
        code = [l for l in self.text(src) if l.strip() and not self.COMMENT.match(l)]
        return not code or sum(bool(self.REEXPORT.match(l)) for l in code) / len(code) >= 0.8

    def import_block(self, src):
        rows = [i for i, l in enumerate(self.text(src)[:600], 1) if self.IMPORT.search(l)]
        return (rows[0], rows[-1]) if rows else (1, 1)


# ---------------------------------------------------------------- main
def main(name):
    repo, data = ROOT / "repos" / name, ROOT / "data" / name
    analyses = yaml.safe_load(open(ROOT / "configs" / "analyses.yaml"))[name.split("@")[0]]
    rules = yaml.safe_load(open(ROOT / "configs" / "rules.yaml")).get(name.split("@")[0]) or []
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

    def edge_loc(s, t, why, action):
        """An import to remove: its line, its code, and the lines that use it (to rewrite)."""
        ln = lines.import_line(s, t)
        return {"path": s, "start": ln, "end": ln, "why": why, "action": action,
                "code": lines.code(s, ln), "uses": lines.uses(s, t, ln)}

    def fn_loc(p, r, why, action):
        a, b = int(r["worst_fn_start"]), int(r["worst_fn_end"])
        return {"path": p, "start": a, "end": b, "why": why, "action": action, "code": lines.code(p, a)}

    # 1. hotspots: changed often AND complex
    hs = m[active & (m["ccn_total"] > 0)].sort_values("hotspot_score", ascending=False).head(TOP_N)
    for p, r in hs.iterrows():
        add("hotspot", f"{short(p)} changes often and is complex", [p], r["hotspot_score"],
            {k: (r[k].item() if hasattr(r[k], "item") else r[k]) for k in
             ("commits", "bugfixes", "bugfix_share", "high_impact_bugs", "churn", "authors", "ccn_total", "ccn_max", "nloc", "functions")}
            | {"bug_types": {t: int(r["bugs_" + t]) for t in BUG_TYPES if r["bugs_" + t] > 0}},
            [fn_loc(p, r, f"most complex function {r['worst_fn']} (complexity {int(r['ccn_max'])})",
                    f"Split {r['worst_fn']} into smaller functions and add tests before the next change")],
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
            [edge_loc(s, t, f"imports {Path(t).name}, closing the cycle",
                      f"Remove this import so {short(fa)} no longer depends on {short(fb)}; "
                      f"move what it needs into {short(fa)} or a shared module") for s, t in back[:10]],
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
        barrels = hubs["id"].map(lines.is_barrel)
        if barrels.any():
            print(f"  skipped {int(barrels.sum())} barrel files (re-export only) as hubs:",
                  [short(x) for x in hubs[barrels]["id"][:5]])
        hubs = hubs[~barrels]
        hubs["s"] = pct_rank(nodes["fan_in"])[hubs.index] * pct_rank(nodes["fan_out"])[hubs.index]
        for _, r in hubs.sort_values("s", ascending=False).head(TOP_N).iterrows():
            add("hub", f"{short(r['id'])} is a dependency hub", [r["id"]], r["s"],
                {"fan_in": int(r["fan_in"]), "fan_out": int(r["fan_out"]), "thresholds": [fi_t, fo_t]},
                [(lambda a, b: {"path": r["id"], "start": a, "end": b, "why": "imported by and importing many files",
                                "action": f"{int(r['fan_in'])} files import it and it imports {int(r['fan_out'])}: split it by "
                                          "responsibility, starting with the imports that are only used by one part",
                                "code": lines.code(r["id"], a)})(*lines.import_block(r["id"]))],
                [module_of(r["id"])])

    # 4. god files: very large and many functions
    big_t = max(800, m["nloc"].quantile(.99))
    for p, r in m[(m["nloc"] >= big_t) & (m["functions"] >= 10)].sort_values("nloc", ascending=False).head(TOP_N).iterrows():
        add("god_file", f"{short(p)} is very large ({int(r['nloc'])} lines)", [p],
            min(1, r["nloc"] / (3 * big_t)),
            {"nloc": int(r["nloc"]), "functions": int(r["functions"]), "long_functions": int(r["long_fns"]),
             "threshold": int(big_t)},
            [fn_loc(p, r, f"largest complexity in {r['worst_fn']}",
                    f"Split the file by responsibility; start by moving {r['worst_fn']} into its own class or module")],
            [r["module"]])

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
            [edge_loc(s, t, f"depends on less stable {Path(t).name}",
                      f"Depend on an interface owned by {short(a)} instead of importing {Path(t).name} directly")
             for s, t in ex[:10]], [a])

    # 6. hidden coupling: files changing together across modules without any import between them
    code = c[c["path"].isin(m.index)]
    per_sha = code.groupby("sha")["path"].apply(lambda x: sorted(set(x)))
    per_sha = per_sha[per_sha.map(len).between(2, MAX_COMMIT_FILES)]
    pairs = Counter(pr for files in per_sha for pr in itertools.combinations(files, 2))
    # weighted: a pair in a 2-file commit counts 1, in a 30-file commit 1/29 (evidence of a real link vs. a bulk change)
    wpairs = Counter()
    for files in per_sha:
        for pr in itertools.combinations(files, 2):
            wpairs[pr] += 1 / (len(files) - 1)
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
        w = wpairs[(a, b)]
        if w < 1:                                      # mostly bulk commits: not a real coupling
            continue
        hc.append((w * conf, co, conf, a, b, w))
    for score, co, conf, a, b, w in sorted(hc, reverse=True)[:TOP_N]:
        add("hidden_coupling", f"{short(a)} and {short(b)} change together without an import",
            [a, b], min(1, score / 8),
            {"changed_together": co, "weighted_changed_together": round(w, 1), "confidence": round(conf, 2),
             "static_dependency": False},
            [{"path": x, "start": 1, "end": 1, "why": f"co-changed {co} times",
              "action": f"Changed together {co} times without importing each other: look for duplicated logic "
                        f"or an implicit contract with {Path(y).name} and extract it"} for x, y in ((a, b), (b, a))],
            [module_of(a), module_of(b)])

    # 7. knowledge risk: hotspot-ish files mostly changed by one person
    kr = m[(m["focused_commits"] >= 10) & (m["top_author_share"] >= 0.8) & (m["hotspot_score"] >= 0.5)]
    for p, r in kr.sort_values("commits", ascending=False).head(TOP_N).iterrows():
        add("knowledge_risk", f"{short(p)} is mostly maintained by one person", [p],
            r["top_author_share"] * r["hotspot_score"],
            {"commits": int(r["commits"]), "focused_commits": int(r["focused_commits"]), "authors": int(r["authors"]),
             "top_author_share": round(r["top_author_share"], 2)},
            [{"path": p, "start": 1, "end": 1, "why": "single maintainer",
              "action": "Have a second person review or pair on the next changes to this file"}], [r["module"]])

    # 8. untested churn: hotspots that usually change without tests
    ut = m[(m["hotspot_score"] >= 0.6) & (m["commits"] >= 10) & (m["test_cochange"] < 0.2)]
    for p, r in ut.sort_values("hotspot_score", ascending=False).head(TOP_N).iterrows():
        add("untested_churn", f"{short(p)} changes often without its tests", [p],
            r["hotspot_score"] * (1 - r["test_cochange"]),
            {"commits": int(r["commits"]), "share_with_tests": round(r["test_cochange"], 2)},
            [fn_loc(p, r, "complex code changed without test changes",
                    f"Add tests that cover {r['worst_fn']} before changing it again")], [r["module"]])

    # 9. architecture rule violations
    for rule in rules:
        bad = [(s, t) for s, t in G.edges() if fnmatch(s, rule["from"]) and any(fnmatch(t, x) for x in rule["to"])]
        if bad:
            add("violation", f"{rule['name']} ({len(bad)} imports)", sorted({s for s, _ in bad})[:20],
                min(1, math.log1p(len(bad)) / math.log1p(100)),
                {"rule": rule["name"], "violations": len(bad), "examples": [f"{s} -> {t}" for s, t in bad[:10]]},
                [edge_loc(s, t, f"imports {Path(t).name}",
                          f"Breaks '{rule['name']}': remove this import or move the code to an allowed layer")
                 for s, t in bad[:10]],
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