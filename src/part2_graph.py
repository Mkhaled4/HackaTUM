"""Part 2: Emerge output -> data/<repo>/graph.json (internal file graph + metrics)"""
import json, os, sys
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

def ts_resolver(files, aliases):
    fileset = set(files)
    def resolve(target, src):
        cands = []
        for prefix, repl in aliases.items():
            if target.startswith(prefix):
                cands.append(repl + target[len(prefix):])
        if target.startswith("."):
            cands.append(os.path.normpath(os.path.join(os.path.dirname(src), target)))
        cands.append(target)
        for c in cands:
            for ext in ("", ".ts", ".tsx", "/index.ts", "/index.tsx"):
                if c + ext in fileset:
                    return c + ext
        return None
    return resolve

RESOLVERS = {"java": lambda files, cfg: java_resolver(files),
             "typescript": lambda files, cfg: ts_resolver(files, cfg.get("aliases", {}))}

def main(name):
    analyses = yaml.safe_load(open(ROOT / "configs" / "analyses.yaml"))[name]
    nodes, edges, stats = {}, set(), {}
    for part, cfg in analyses.items():
        d = json.load(open(ROOT / "data" / name / "emerge" / part / "emerge-file_result_dependency_graph-data.json"))
        id_map = {}                                # emerge id -> repo path, for real files only
        for n in d["nodes"]:
            if "metric_sloc-in-file" not in n:     # external / unresolved targets have no file metrics
                continue
            path = to_repo_path(n["id"], cfg["source"], name)
            id_map[n["id"]] = path
            nodes[path] = {"id": path, "language": cfg["lang"], "part": part,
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
                edges.add((src, tgt)); internal += 1
            else:
                external[e["target"]] += 1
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