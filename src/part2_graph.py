"""Part 2: Emerge output -> data/<repo>/graph.json (internal file graph + metrics)"""
import json, os, re, sys
from collections import defaultdict
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent

def to_repo_path(node_id, source, repo_name):
    """Emerge ids start with the source folder's name, e.g. 'java/de/...' -> 'src/main/java/de/...'."""
    rel = node_id.split("/", 1)[1] if "/" in node_id else node_id
    return os.path.normpath(os.path.join(source, rel))

# ---------- resolvers: import string -> repo path (or None) ----------
def java_resolver(files):
    idx = defaultdict(list)                       # class name -> [(dotted path, file)]
    for f in files:
        if f.endswith(".java"):
            dotted = f[:-5].replace("/", ".")
            idx[dotted.rsplit(".", 1)[-1]].append((dotted, f))
    def resolve(target, src):
        parts = target.split(".")
        while len(parts) > 1:                     # strip inner classes: a.b.Outer.Inner -> a.b.Outer
            for dotted, f in idx.get(parts[-1], []):
                if dotted.endswith("." + ".".join(parts)):
                    return f
            parts = parts[:-1]
        return None
    return resolve

def apply_aliases(target, aliases):
    """tsconfig-style alias rewrite; longest key first; '*' in a key is a wildcard."""
    out = []
    for key in sorted(aliases, key=len, reverse=True):
        repl = aliases[key]
        if "*" in key:
            m = re.match("^" + re.escape(key).replace(r"\*", "([^/]+)") + "(.*)$", target)
            if m:
                out.append(repl.replace("*", m.group(1)) + m.group(2))
        elif target == key or target.startswith(key.rstrip("/") + "/"):
            out.append(repl.rstrip("/") + target[len(key.rstrip("/")):])
    return out

def ts_resolver(files, cfg):
    fileset, aliases, roots = set(files), cfg.get("aliases", {}), cfg.get("roots", [])
    def resolve(target, src):
        cands = apply_aliases(target, aliases)
        if target.startswith("."):
            cands.append(os.path.normpath(os.path.join(os.path.dirname(src), target)))
        cands += [os.path.join(r, target) for r in roots] + [target]
        for c in cands:
            for ext in ("", ".ts", ".tsx", "/index.ts", "/index.tsx"):
                if c + ext in fileset:
                    return c + ext
        return None
    return resolve

def python_resolver(files, cfg):
    fileset, source = set(files), cfg["source"]
    def resolve(target, src):
        mod = target.split("/", 1)[1] if "/" in target else target   # Emerge prefixes the source folder name
        parts = mod.split("/")
        for n in ([len(parts), len(parts) - 1] if len(parts) > 2 else [len(parts)]):  # 'from a.b import name' -> a/b
            base = "/".join(parts[:n])
            if not base:
                continue
            for root in ("", source):
                for c in (os.path.join(root, base) + ".py", os.path.join(root, base, "__init__.py")):
                    if os.path.normpath(c) in fileset:
                        return os.path.normpath(c)
        return None
    return resolve

def go_resolver(files, cfg):
    """Go imports name a package (= a directory); edges point to the package directory."""
    dirs, aliases = {os.path.dirname(f) for f in files}, cfg.get("aliases", {})
    def resolve(target, src):
        for c in apply_aliases(target, aliases):
            c = os.path.normpath(c)
            if c in dirs:
                return c
        return None
    return resolve

JAVA_NOISE = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"', re.S)

def same_package_edges(repo, files):
    """Java classes in the same package use each other WITHOUT an import: find them by class name."""
    by_pkg = defaultdict(dict)
    for f in files:
        if f.endswith((".java", ".kt")):
            by_pkg[os.path.dirname(f)][Path(f).stem] = f
    found = set()
    for classes in by_pkg.values():
        if len(classes) < 2:
            continue
        rx = re.compile(r"\b(" + "|".join(map(re.escape, classes)) + r")\b")
        for name, f in classes.items():
            try:
                text = JAVA_NOISE.sub("", (repo / f).read_text(errors="ignore"))   # ignore comments and strings
            except OSError:
                continue
            found.update((f, classes[m]) for m in set(rx.findall(text)) if m != name)
    return found

RESOLVERS = {"java": lambda files, cfg: java_resolver(files),
             "typescript": ts_resolver, "python": python_resolver, "go": go_resolver}

def collapse_to_packages(nodes, edges, files, part):
    """Go depends on packages, not files: merge each directory's files into one package node."""
    pkg_of = {f: os.path.dirname(f) for f in files}
    for f in files:
        n, pkg = nodes.pop(f), pkg_of[f]
        p = nodes.setdefault(pkg, {"id": pkg, "kind": "package", "language": n["language"], "part": part,
                                   "sloc": 0, "methods": 0, "files": 0, "cluster": n["cluster"]})
        p["kind"], p["sloc"], p["methods"] = "package", p["sloc"] + n["sloc"], p["methods"] + n["methods"]
        p["files"] = p.get("files", 0) + 1
    new = {(pkg_of.get(s, s), pkg_of.get(t, t)) for s, t in edges}
    edges.clear()
    edges.update((s, t) for s, t in new if s != t)

def main(name):
    analyses = yaml.safe_load(open(ROOT / "configs" / "analyses.yaml"))[name.split("@")[0]]
    nodes, edges, stats = {}, set(), {}
    for part, cfg in analyses.items():
        d = json.load(open(ROOT / "data" / name / "emerge" / part / "emerge-file_result_dependency_graph-data.json"))
        id_map = {}                                # emerge id -> repo path, for real files only
        for n in d["nodes"]:
            if "metric_sloc-in-file" not in n:     # external / unresolved targets have no file metrics
                continue
            path = to_repo_path(n["id"], cfg["source"], name)
            id_map[n["id"]] = path
            nodes[path] = {"id": path, "kind": "file", "language": cfg["lang"], "part": part,
                           "sloc": n.get("metric_sloc-in-file", 0),
                           "methods": n.get("metric_number-of-methods-in-file", 0),
                           "cluster": f"{part}-{n.get('metric_file_result_dependency_graph_louvain-modularity-in-file', -1)}"}
        resolve = RESOLVERS[cfg["lang"]](list(id_map.values()), cfg)
        external, internal = defaultdict(int), 0
        for e in d["edges"]:
            src = id_map.get(e["source"])
            if not src:
                continue
            tgt = id_map.get(e["target"]) or resolve(e["target"], src)
            if tgt and tgt != src:
                if tgt not in nodes:               # Go package directory -> package node
                    nodes[tgt] = {"id": tgt, "kind": "package", "language": cfg["lang"], "part": part,
                                  "sloc": 0, "methods": 0, "cluster": f"{part}-pkg"}
                edges.add((src, tgt)); internal += 1
            else:
                external[e["target"]] += 1

        if cfg["lang"] in ("java", "kotlin"):
            extra = same_package_edges(ROOT / "repos" / name, list(id_map.values())) - edges
            edges.update(extra); internal += len(extra)
            print(f"{part}: +{len(extra)} same-package edges (no import needed in Java)")
        if cfg["lang"] == "go":
            collapse_to_packages(nodes, edges, set(id_map.values()), part)
        stats[part] = {"files": len(id_map), "edges_total": len(d["edges"]), "internal": internal,
                       "external_top": sorted(external.items(), key=lambda x: -x[1])[:10]}

    fan_in, fan_out = defaultdict(int), defaultdict(int)
    for s, t in edges:
        fan_out[s] += 1; fan_in[t] += 1
    for p, n in nodes.items():
        n["fan_in"], n["fan_out"] = fan_in[p], fan_out[p]
        tot = n["fan_in"] + n["fan_out"]
        n["instability"] = round(n["fan_out"] / tot, 3) if tot else 0.0

    out = {"repo": name, "schema_version": 1, "stats": stats,
           "nodes": sorted(nodes.values(), key=lambda n: n["id"]),
           "edges": [{"source": s, "target": t} for s, t in sorted(edges)]}
    json.dump(out, open(ROOT / "data" / name / "graph.json", "w"), indent=1)

    for part, s in stats.items():
        print(f"{part}: {s['files']} files, {s['internal']} internal edges of {s['edges_total']}")
        print("   top external:", [k for k, _ in s["external_top"][:6]])
    top = sorted(nodes.values(), key=lambda n: -n["fan_in"])[:5]
    print("highest fan-in:", [(n["id"].split("/")[-1], n["fan_in"]) for n in top])

if __name__ == "__main__":
    main(sys.argv[1])