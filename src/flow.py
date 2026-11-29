"""Flow data: layers of the code base + the calls behind every REST endpoint -> exports/<repo>/flow.json

Layers come from names and annotations (Spring, Angular). A part without such conventions falls back to its
modules ordered by dependency. Endpoints: Java Spring only. Calls are read from the source in the order they
are written: calls on injected fields and on the class's own methods. Conditions are not evaluated; static
helpers, events and interfaces with several implementations are not followed.
Started by src/structure.py. Only reads repos/<name> and exports/<name>."""
import bisect, json, math, os, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
import lizard
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
JAVA_LAYERS = [("web", "Web resources", "Receive HTTP requests"), ("service", "Services", "Business logic"),
               ("repository", "Repositories", "Read and write the database"), ("domain", "Domain", "Entities and their data")]
TS_LAYERS = [("routes", "Routes", "Map URLs to pages"), ("component", "UI components", "What the user sees"),
             ("fe_service", "Frontend services", "Shared logic and server access")]
MIN_COVERAGE = 0.35                 # named layers must hold at least this share of a part's files
MAX_LEVELS = 5

NOISE = re.compile(r'//[^\n]*|/\*.*?\*/|"""(?:\\.|[^\\])*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'', re.S)
HTTP = re.compile(r"@(Get|Post|Put|Delete|Patch|Request)Mapping\b")
WRAPPERS = "Optional|ObjectProvider|Lazy|Provider"
FIELD = re.compile(r"^[ \t]*(?:@\w+[ \t]+)*(?:(?:private|protected|public)[ \t]+(?:static[ \t]+)?(?:final[ \t]+)?|final[ \t]+)"
                   rf"(?:({WRAPPERS})<(\w+)>|(\w+)(?:<[^;=()\n]*>)?)[ \t]+(\w+)[ \t]*[;=]", re.M)
WRAPPER_CALLS = {"get", "map", "flatMap", "filter", "or", "orElse", "orElseGet", "orElseThrow", "ifPresent", "ifPresentOrElse",
                 "isPresent", "isEmpty", "stream", "getObject", "getIfAvailable", "ifAvailable", "getIfUnique", "toString"}
CALL = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(\w+)\s*\.\s*(\w+)\s*\(")
UNWRAP = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(\w+)\s*\.\s*(?:get|orElseThrow|getObject|getIfAvailable)\s*\(")
NEXT_CALL = re.compile(r"\s*\.\s*(\w+)\s*\(")
LAMBDA = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(\w+)\s*\.\s*(?:ifPresent|ifPresentOrElse|map|flatMap|filter|ifAvailable)\s*\(\s*\(?\s*(\w+)\s*\)?\s*->")
LOCAL = re.compile(r"\b([A-Z]\w*)\s+(\w+)\s*=(?!=)")
LOCAL_VAR = re.compile(r"\bvar\s+(\w+)\s*=\s*(?:this\s*\.\s*)?(\w+)\s*\.\s*(?:get|orElseThrow|getObject|getIfAvailable)\s*\(")
REF = re.compile(r"(?<![\w.])(\w+)\s*::\s*(\w+)")
OWN = re.compile(r"(?<![\w.@])(?:(this|super)\s*\.\s*)?(\w+)\s*\(")
NEW = re.compile(r"\bnew\s*$")


def blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))

def closing(text, i):
    """Index after the bracket that closes text[i]."""
    depth = 0
    for j in range(i, len(text)):
        if text[j] in "([{":
            depth += 1
        elif text[j] in ")]}":
            depth -= 1
            if depth == 0:
                return j + 1
    return len(text)

def arguments(text, i, generics=False):
    """Number of arguments in the bracket that opens at text[i]."""
    inner, depth, n = text[i + 1:closing(text, i) - 1], 0, 1
    if not inner.strip():
        return 0
    for j, c in enumerate(inner):
        if c in "([{" or (generics and c == "<"):
            depth += 1
        elif c in ")]}" or (generics and c == ">" and inner[j - 1:j] != "-"):
            depth -= 1
        elif c == "," and depth == 0:
            n += 1
    return n

# ------------------------------------------------------------------ layers
def java_layer(path, text):
    name = Path(path).stem
    has = lambda *a: re.search(r"^@(?:%s)\b" % "|".join(a), text, re.M)
    if has("RestController") or re.search(r"(Resource|Controller)$", name) or (has("Controller") and HTTP.search(text)):
        return "web"
    if has("Repository") or name.endswith("Repository"):
        return "repository"
    if has("Service") or re.search(r"Service(Impl)?$", name):
        return "service"
    if has("Entity", "Embeddable", "MappedSuperclass") or re.search(r"/(domain|entity|entities|model)/", path):
        return "domain"
    return None

def ts_layer(path, text):
    if re.search(r"(^|[./-])(routes?|routing)(\.module)?\.tsx?$", path):
        return "routes"
    if path.endswith(".component.ts") or re.search(r"^@Component\s*\(", text, re.M):
        return "component"
    if re.search(r"service\.ts$", path) or re.search(r"^@Injectable\s*\(", text, re.M):
        return "fe_service"
    return None

def build_layers(graph, modules, module_of, text_of):
    """[{part, kind, layers: [{id, name, about, files}], rest: [files]}]; top layer first."""
    out = []
    by_part = defaultdict(list)
    for n in graph["nodes"]:
        by_part[n["part"]].append(n)
    for part in sorted(by_part, key=lambda p: (p != "frontend", p)):
        nodes, lang = by_part[part], by_part[part][0]["language"]
        spec, rule = {"java": (JAVA_LAYERS, java_layer), "typescript": (TS_LAYERS, ts_layer)}.get(lang, ([], None))
        found = defaultdict(list)
        for n in nodes:
            found[rule(n["id"], text_of(n["id"])) if rule else None].append(n["id"])
        layers = [{"id": i, "name": name, "about": about, "files": found[i]} for i, name, about in spec if found[i]]
        if len(layers) >= 2 and sum(len(l["files"]) for l in layers) >= MIN_COVERAGE * len(nodes):
            out.append({"part": part, "language": lang, "kind": "named", "layers": layers, "rest": found[None]})
            continue
        in_mod = defaultdict(list)
        for n in nodes:
            in_mod[module_of(n["id"])].append(n["id"])
        mods = sorted(in_mod, key=lambda m: (-modules.get(m, 0), m))            # high instability = depends on the others
        k = min(MAX_LEVELS, max(1, math.ceil(len(mods) / 3)))
        step = math.ceil(len(mods) / k)
        layers = []
        for i in range(0, len(mods), step):
            group = mods[i:i + step]
            names = list(dict.fromkeys("root" if m == "." else m.split("/")[-1] for m in
                                       sorted(group, key=lambda m: -len(in_mod[m]))))
            layers.append({"id": f"{part}-level{len(layers) + 1}", "name": ", ".join(names[:3]) + (f" +{len(names) - 3}" if len(names) > 3 else ""),
                           "about": f"Level {len(layers) + 1}", "files": [f for m in group for f in in_mod[m]]})
        out.append({"part": part, "language": lang, "kind": "modules", "layers": layers, "rest": []})
    return out

# ------------------------------------------------------------------ Java classes
def load_class(args):
    repo, path = args
    try:
        raw = (Path(repo) / path).read_text(errors="ignore").replace("\r\n", "\n")
        functions = lizard.analyze_file.analyze_source_code(path, raw).function_list
    except Exception:
        return None
    text = NOISE.sub(blank, raw)
    lines, starts = text.split("\n"), [0]
    for l in lines:
        starts.append(starts[-1] + len(l) + 1)
    name = Path(path).stem
    decl = re.search(r"\b(class|interface|enum|record)\s+%s\b([^{]*)\{" % re.escape(name), text)
    head = re.sub(r"<[^<>]*>", "", re.sub(r"<[^<>]*>", "", decl.group(2))) if decl else ""
    ext = re.search(r"\bextends\s+([\w., ]+?)(?:\bimplements\b|\bpermits\b|$)", head.strip())
    imp = re.search(r"\bimplements\s+([\w., ]+?)(?:\bpermits\b|$)", head.strip())
    names = lambda m: [x.strip().split(".")[-1] for x in m.group(1).split(",") if x.strip()] if m else []
    c = {"path": path, "name": name, "kind": decl.group(1) if decl else "class", "extends": names(ext), "implements": names(imp),
         "package": os.path.dirname(path), "imports": dict((m.group(2), m.group(1) + "." + m.group(2)) for m in
                                                           re.finditer(r"^import\s+([\w.]+)\.(\w+)\s*;", text, re.M)),
         "fields": {m.group(4): (m.group(2) or m.group(3), bool(m.group(1))) for m in FIELD.finditer(text)},
         "methods": defaultdict(list), "declared": {}, "mappings": len(HTTP.findall(text)), "base": ""}
    if decl:                                                        # class-level @RequestMapping
        m = list(HTTP.finditer(text, 0, decl.start()))
        c["base"] = (urls(raw, text, m[-1]) or [""])[0] if m and m[-1].group(1) == "Request" else ""
    for fn in functions:
        short, a = fn.name.split("::")[-1], starts[fn.start_line - 1]
        sig = re.compile(r"\b%s\s*\(" % re.escape(short)).search(text, a)
        end = starts[min(fn.end_line, len(lines))]
        if not sig or sig.start() >= end:
            continue
        after = closing(text, sig.end() - 1)
        brace = text.find("{", after, end)
        if brace < 0:
            continue
        i = fn.start_line - 2                                      # annotations above the signature
        while i >= 0 and fn.start_line - i < 40 and not re.search(r"[;{}]\s*$", lines[i]):
            i -= 1
        top = starts[i + 1]
        method = {"params": arguments(text, sig.end() - 1, True), "start": fn.start_line, "end": fn.end_line,
                  "body": text[brace + 1:end], "offset": brace + 1, "http": []}
        for m in HTTP.finditer(text, top, sig.start()):
            args = text[m.end():closing(text, m.end())] if text[m.end():m.end() + 1] == "(" else ""
            verbs = [m.group(1).upper()] if m.group(1) != "Request" else re.findall(r"RequestMethod\.(\w+)", args) or ["ANY"]
            method["http"] += [(v, u) for v in verbs for u in urls(raw, text, m) or [""]]
        c["methods"][short].append(method)
    for m in re.finditer(r"^[ \t]+[\w<>\[\],.? @]+?[ \t](\w+)\s*\(", text, re.M):    # declarations without a body (interfaces)
        c["declared"].setdefault(m.group(1), text.count("\n", 0, m.start(1)) + 1)
    c["starts"] = starts
    c["layer"] = java_layer(path, text) or "other"
    return c

def urls(raw, text, m):
    """Paths of a mapping annotation: string literals, without produces/consumes/... values."""
    if text[m.end():m.end() + 1] != "(":
        return []
    args = raw[m.end() + 1:closing(text, m.end()) - 1]
    args = re.sub(r"\b(?:produces|consumes|params|headers|name|method)\s*=\s*(?:\{[^}]*\}|[^,]+)", "", args)
    out, join = [], False                                          # literals and constants, "a" + CONST is one path
    for lit, word, sign in re.findall(r'"((?:\\.|[^"\\])*)"|((?:\w+\.)*\w+)|([+,={}])', args):
        if sign:
            join = sign == "+"
            continue
        if word in ("value", "path"):
            continue
        if word:
            const = word.split(".")[-1]
            m = re.search(r'\b%s\s*=\s*"([^"]*)"' % re.escape(const), raw)
            lit = m.group(1) if m else "{" + const + "}"
        if join and out:
            out[-1] += lit
        else:
            out.append(lit)
        join = False
    return [re.sub(r"\{(\w+):.*?\}+(?=/|$)", r"{\1}", u) for u in out]      # {login:regex} -> {login}

class Code:
    def __init__(self, classes):
        self.by_path = {c["path"]: c for c in classes}
        self.by_name = defaultdict(list)
        self.implementers = defaultdict(list)
        for c in classes:
            self.by_name[c["name"]].append(c)
        for c in classes:
            for i in c["implements"]:
                t = self.resolve(i, c)
                if t:
                    self.implementers[t["path"]].append(c)

    def resolve(self, name, at):
        """Simple class name used in class `at` -> class (import, then same package, then unique name)."""
        cands = self.by_name.get(name, [])
        full = at["imports"].get(name)
        if full:
            return next((c for c in cands if c["path"][:-5].replace("/", ".").endswith("." + full)), None)
        same = [c for c in cands if c["package"] == at["package"]]
        return same[0] if same else (cands[0] if len(cands) == 1 else None)

    def parents(self, c, seen=()):
        for n in c["extends"]:
            p = self.resolve(n, c)
            if p and p["path"] not in seen:
                yield p
                yield from self.parents(p, (*seen, p["path"]))

    def fields(self, c):
        """Field name -> (class, is Optional-like), own fields first."""
        if "all_fields" not in c:
            out = {}
            for k in [c, *self.parents(c)]:
                for f, (t, opt) in k["fields"].items():
                    target = self.resolve(t, k)
                    if target and f not in out:
                        out[f] = (target, opt)
            c["all_fields"] = out
        return c["all_fields"]

    def find(self, c, name, n_args):
        """(class, method index) that a call on class c runs; index -1 = declared or generated, no body."""
        chain = [c, *self.parents(c)]
        if c["kind"] == "interface" and c["layer"] != "repository":
            impl = self.implementers.get(c["path"], [])
            if len(impl) == 1:
                chain = [impl[0], *self.parents(impl[0]), *chain]
        for k in chain:
            ms = k["methods"].get(name)
            if ms:
                return k, next((i for i, m in enumerate(ms) if m["params"] == n_args), 0)
        for k in chain:
            if name in k["declared"]:
                return k, -1
        return c, -1

    def calls(self, c, method):
        """[(class, name, index, class it is called on, line)] in the order they are written."""
        body, fields, hits, alias = method["body"], self.fields(c), {}, defaultdict(list)
        optional = lambda f: f in fields and fields[f][1]
        types = {t["name"]: t for t, _ in fields.values()}
        for m in LAMBDA.finditer(body):                            # field.ifPresent(x -> x.method())
            if optional(m.group(1)):
                alias[m.group(2)].append((m.start(2), fields[m.group(1)][0]))
        for m in LOCAL.finditer(body):
            if m.group(1) in types:
                alias[m.group(2)].append((m.start(2), types[m.group(1)]))
        for m in LOCAL_VAR.finditer(body):
            if optional(m.group(2)):
                alias[m.group(1)].append((m.start(1), fields[m.group(2)][0]))
        def target(var, pos):                                      # the same short name can be reused: last one before pos
            local = max((x for x in alias.get(var, []) if x[0] <= pos), key=lambda x: x[0], default=None)
            t = (local[1], False) if local else fields.get(var)
            return t if t and t[0]["layer"] != "domain" and not t[0]["name"].lower().endswith("dto") else None
        def add(pos, cls, name, n_args):
            k, i = self.find(cls, name, n_args)
            if i < 0 and name not in k["declared"] and cls["layer"] != "repository":
                return                                             # not a method of that class: a shadowed variable or an accessor
            shown = cls if k is cls or any(k is p for p in self.parents(cls)) else k      # inherited: name the class that is called
            hits.setdefault(pos, (k, name, i, shown))
        for m in CALL.finditer(body):
            t = target(m.group(1), m.start(2))
            if t and not (t[1] and m.group(2) in WRAPPER_CALLS):
                add(m.start(2), t[0], m.group(2), arguments(body, m.end() - 1))
        for m in UNWRAP.finditer(body):                            # optionalField.orElseThrow(...).method(...)
            t = target(m.group(1), m.start())
            n = NEXT_CALL.match(body, closing(body, m.end() - 1)) if t and t[1] else None
            if n:
                add(n.start(1), t[0], n.group(1), arguments(body, n.end() - 1))
        for m in REF.finditer(body):                               # field::method, this::method, Type::method of an Optional field
            var = m.group(1)
            t = (c, False) if var == "this" else target(var, m.start())
            if not t and var in types and any(opt and x is types[var] for x, opt in fields.values()):
                t = (types[var], False)
            if t and (var != "this" or any(m.group(2) in k["methods"] for k in [c, *self.parents(c)])):
                add(m.start(2), t[0], m.group(2), -1)
        for m in OWN.finditer(body):
            if NEW.search(body, max(0, m.start() - 8), m.start()):
                continue
            chain = list(self.parents(c)) if m.group(1) == "super" else [c, *self.parents(c)]
            k = next((k for k in chain if m.group(2) in k["methods"]), None)
            if k:
                add(m.start(2), k, m.group(2), arguments(body, m.end() - 1))
        out, seen = [], set()
        for pos in sorted(hits):
            k, name, i, shown = hits[pos]
            if (shown["path"], k["path"], name, i) in seen or (i >= 0 and k["methods"][name][i] is method):
                continue
            seen.add((shown["path"], k["path"], name, i))
            out.append((k, name, i, shown, bisect.bisect_right(c["starts"], method["offset"] + pos)))
        return out

def build_endpoints(repo, paths, module_of):
    with Pool() as pool:
        classes = [c for c in pool.map(load_class, [(str(repo), p) for p in paths], chunksize=40) if c]
    code = Code(classes)
    steps, index = [], {}                                          # every reachable method once
    def step(c, name, i, shown):
        key = (shown["path"], c["path"], name, i)
        if key not in index:
            index[key] = len(steps)
            m = c["methods"][name][i] if i >= 0 else None
            line = c["declared"].get(name, 0)
            steps.append({"f": c["path"], "c": shown["name"], "m": name, "l": shown["layer"] if shown["layer"] in ("web", "service", "repository") else "other",
                          "a": m["start"] if m else line, "b": m["end"] if m else line, "to": []})
            todo.append((key, c, m))
        return index[key]
    todo, endpoints = [], []
    for c in sorted(classes, key=lambda c: c["path"]):
        for name, ms in c["methods"].items():
            for i, m in enumerate(ms):
                for verb, url in m["http"]:
                    full = "/" + "/".join(x.strip("/") for x in (c["base"], url) if x.strip("/"))
                    endpoints.append({"v": verb, "u": full, "s": step(c, name, i, c), "mod": module_of(c["path"])})
    while todo:
        key, c, m = todo.pop()
        if m:
            steps[index[key]]["to"] = [[step(k, n, i, shown), line] for k, n, i, shown, line in code.calls(c, m)]
    endpoints.sort(key=lambda e: (e["mod"], e["u"], e["v"]))
    return endpoints, steps, sum(c["mappings"] for c in classes)

# ------------------------------------------------------------------ main
def main(name):
    repo, out = ROOT / "repos" / name, ROOT / "exports" / name
    graph = json.load(open(out / "graph.json"))
    metrics = pd.read_csv(out / "metrics.csv", index_col="path")
    instability = pd.read_csv(out / "modules.csv", index_col="module")["instability"].to_dict()
    mod = metrics["module"].to_dict()
    package_mod = {os.path.dirname(p): m for p, m in mod.items()}  # Go: graph nodes are folders
    module_of = lambda p: mod.get(p) or package_mod.get(p) or os.path.dirname(p)
    def text_of(path):
        try:
            return (repo / path).read_text(errors="ignore")
        except OSError:
            return ""
    layers = build_layers(graph, instability, module_of, text_of)
    java = [p for p in metrics.index if p.endswith(".java")]
    endpoints, steps, found = build_endpoints(repo, java, module_of) if java else ([], [], 0)
    json.dump({"repo": name, "head_sha": json.load(open(out / "meta.json"))["head_sha"], "schema_version": 1,
               "parts": layers, "endpoints": endpoints, "steps": steps},
              open(out / "flow.json", "w"), ensure_ascii=False, separators=(",", ":"))
    for p in layers:
        print(f"  {p['part']} ({p['kind']}): " + ", ".join(f"{l['name']} {len(l['files'])}" for l in p["layers"]) + f", rest {len(p['rest'])}")
    print(f"{name}: {len(endpoints)} endpoints, {len(steps)} methods behind them -> {out / 'flow.json'}")

if __name__ == "__main__":
    main(sys.argv[1])
