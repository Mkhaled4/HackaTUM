import json, sys
from collections import defaultdict

def build_index(files):
    """class name -> list of (dotted path, file id)"""
    idx = defaultdict(list)
    for f in files:
        dotted = f[:-5].replace("/", ".")          # drop .java
        idx[dotted.rsplit(".", 1)[-1]].append((dotted, f))
    return idx

def resolve(target, idx):
    parts = target.split(".")
    # try full name, then strip inner classes (a.b.Outer.Inner -> a.b.Outer)
    while len(parts) > 1:
        for dotted, f in idx.get(parts[-1], []):
            if dotted.endswith("." + ".".join(parts)):
                return f
        parts = parts[:-1]
    return None

if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    files = [n["id"] for n in d["nodes"] if n["id"].endswith(".java")]
    idx = build_index(files)
    hits = [(e["source"], resolve(e["target"], idx)) for e in d["edges"]]
    internal = [(s, t) for s, t in hits if t]
    print("edges", len(hits), "resolved internal", len(internal))
    for s, t in internal[:5]:
        print(s.split("/")[-1], "->", t.split("/")[-1])
