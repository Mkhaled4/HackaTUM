"""Part 6: every tracked file + a short explanation -> exports/<repo>/structure.json (the "Repo structure" view)

Explanations use no language model. Per file, the first source that gives something is used:
  1. the file's own doc comment (Javadoc, TSDoc, Python docstring, Go package comment, Markdown heading)
  2. a summary from the file name, the names it defines and the analysis metrics
Only reads repos/<name> and exports/<name>. Usage: python src/structure.py <name>"""
import ast, json, re, subprocess, sys, traceback, warnings
from pathlib import Path
import pandas as pd
import flow

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 2_000_000           # bigger files: no line count
MAX_TEXT = 420
KIND = {"java": "Java", "kt": "Kotlin", "ts": "TypeScript", "tsx": "TypeScript", "js": "JavaScript", "mjs": "JavaScript",
        "jsx": "JavaScript", "py": "Python", "go": "Go", "xtend": "Xtend", "html": "HTML", "scss": "Stylesheet",
        "css": "Stylesheet", "less": "Stylesheet", "sql": "SQL", "sh": "Shell script", "bat": "Batch script",
        "yml": "YAML", "yaml": "YAML", "xml": "XML", "json": "JSON", "toml": "TOML", "properties": "Properties",
        "gradle": "Gradle", "md": "Markdown", "mdx": "Markdown", "rst": "reStructuredText", "adoc": "AsciiDoc",
        "txt": "Text", "csv": "CSV", "svg": "Image", "png": "Image", "jpg": "Image", "jpeg": "Image", "gif": "Image",
        "ico": "Image", "webp": "Image", "pdf": "PDF", "woff": "Font", "woff2": "Font", "ttf": "Font"}
KNOWN = {"dockerfile": "Docker image definition", "makefile": "Make build file", "package.json": "Node package manifest",
         "package-lock.json": "Locked Node dependency versions", "pnpm-lock.yaml": "Locked Node dependency versions",
         "yarn.lock": "Locked Node dependency versions", "tsconfig.json": "TypeScript compiler settings",
         "pom.xml": "Maven build file", "build.gradle": "Gradle build file", "settings.gradle": "Gradle project settings",
         "gradlew": "Gradle wrapper script", "go.mod": "Go module definition", "go.sum": "Locked Go dependency versions",
         "requirements.txt": "Python dependency list", "pyproject.toml": "Python project settings",
         "license": "License text", "license.txt": "License text", ".gitignore": "Paths that git ignores",
         ".editorconfig": "Editor formatting settings", "__init__.py": "Python package marker"}
# (pattern on the file name, role); first match wins
ROLES = [(re.compile(p), r) for p, r in (
    (r"(\.(spec|test)\.[jt]sx?|_test\.go|(Test|Tests|IT|IntegrationTest)\.(java|kt))$|^test_.*\.py$", "test"),
    (r"\.component\.(ts|js)$", "UI component"), (r"\.component\.html$", "UI component template"),
    (r"\.component\.(scss|css|less)$", "UI component styles"), (r"\.service\.ts$|Service(Impl)?\.(java|kt)$", "service"),
    (r"\.(routes?|routing)(\.module)?\.ts$", "route definitions"), (r"\.module\.ts$", "module"),
    (r"\.directive\.ts$", "directive"), (r"\.pipe\.ts$", "pipe"), (r"\.guard\.ts$", "route guard"),
    (r"\.interceptor\.ts$|Interceptor\.java$", "interceptor"), (r"\.model\.ts$", "data model"),
    (r"Resource\.java$", "web resource"), (r"Controller\.(java|kt|ts)$", "controller"),
    (r"Repository\.(java|kt)$", "repository"), (r"(DTO|Dto)\.java$|\.dto\.ts$", "data transfer object"),
    (r"(Config|Configuration|Properties)\.(java|kt)$", "configuration class"), (r"Exception\.java$", "exception"),
    (r"(Util|Utils|Helper)\.(java|kt)$|\.utils?\.(ts|js|py)$", "helper code"), (r"Api\.java$", "module API"))]
DECL = re.compile(r"^(?:export\s+|default\s+|declare\s+|public\s+|abstract\s+|final\s+|sealed\s+|non-sealed\s+|async\s+)*"
                  r"(class|interface|@interface|enum|record|function|const|type|namespace|object)\s+(?:enum\s+)?([A-Za-z_$][\w$]*)", re.M)
DOC = re.compile(r"/\*\*(.*?)\*/", re.S)
BOILERPLATE = re.compile(r"licensed (?:to|under)|copyright|auto[- ]?generated|all rights reserved|eslint-disable|@fileoverview\s*$", re.I)


# ------------------------------------------------------------------ cleaning
def clean(text):
    """Comment body -> plain text: description only, without * borders, @tags, {@link} and HTML."""
    out = []
    for line in text.splitlines():
        line = re.sub(r"^\s*\*? ?", "", line).rstrip()
        if re.match(r"\s*@\w+", line):                              # @param, @author ... end the description
            break
        out.append(line)
    t = re.sub(r"\{@\w+\s+([^}]*)\}", lambda m: m.group(1).split()[-1].lstrip("#") if m.group(1).split() else "", "\n".join(out))
    t = re.sub(r"</?[a-zA-Z][^<>]*>", " ", t)
    t = t.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&").replace("&nbsp;", " ")
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)                # markdown links
    t = re.sub(r"\s+([.,;:])(?=\s|$)", r"\1", re.sub(r"\s+", " ", t)).strip(" -=#*`")
    if len(t) < 12 or BOILERPLATE.search(t):
        return ""
    return t if len(t) <= MAX_TEXT else t[:MAX_TEXT].rsplit(" ", 1)[0] + " …"

def squash(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

# ------------------------------------------------------------------ doc comments
def brace_doc(text, stem):
    """Java/Kotlin/TS/JS: the doc comment of the declaration the file is named after (or of its only one)."""
    decls = list(DECL.finditer(text))
    if not decls:
        return "", "", []
    names = [d.group(2) for d in decls]
    main = next((d for d in decls if squash(d.group(2)) == squash(stem)), decls[0] if len(decls) == 1 else None)
    if main is None:
        return "", "", names
    doc = None
    for doc in DOC.finditer(text, 0, main.start()):
        pass
    if doc:
        between = text[doc.end():main.start()].strip()
        if not between or between.startswith("@"):                   # only annotations in between
            t = clean(doc.group(1))
            if t:
                return t, "Doc comment of " + main.group(2), names
    return "", "", names

def python_doc(text):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return "", "", []
    defs = [n for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
    t = clean(ast.get_docstring(tree) or "")
    if t:
        return t, "Module docstring", [n.name for n in defs]
    if len(defs) == 1 and (t := clean(ast.get_docstring(defs[0]) or "")):
        return t, "Docstring of " + defs[0].name, [defs[0].name]
    return "", "", [n.name for n in defs]

def go_doc(text):
    names = re.findall(r"^(?:type|func)\s+([A-Z]\w*)", text, re.M)
    m = re.search(r"((?:^//[^\n]*\n)+)package\s+\w+", text, re.M)
    t = clean(re.sub(r"^//\s?", "", m.group(1), flags=re.M)) if m else ""
    return t, "Package comment" if t else "", names

def markdown_doc(text):
    front = re.match(r"---\n(.*?)\n---", text, re.S)
    m = re.search(r"^title:\s*(.+)$", front.group(1), re.M) if front else None
    if m:
        t = clean(m.group(1).strip("\"' "))
        return t, "Page title" if t else "", []
    m = re.search(r"^#{1,3}\s+(.+?)\s*#*$", text, re.M)
    t = clean(m.group(1)) if m else ""
    return t, "Heading" if t else "", []

def doc_of(path, text):
    ext = Path(path).suffix.lower().lstrip(".")
    if ext in ("java", "kt", "ts", "tsx", "js", "jsx", "mjs"):
        return brace_doc(text, Path(path).stem)
    if ext == "py":
        return python_doc(text)
    if ext == "go":
        return go_doc(text)
    if ext in ("md", "mdx"):
        return markdown_doc(text)
    return "", "", []

# ------------------------------------------------------------------ fallback summary
def kind_of(path):
    p = Path(path)
    ext = p.suffix.lower().lstrip(".")
    if "dockerfile" in p.name.lower():
        return "Docker"
    return KIND.get(ext) or (ext.upper() + " file" if ext else "File")

def plural(n, one):
    return f"{n:,} {one}" if n == 1 else f"{n:,} {one}s"

def summary(path, kind, names, metric):
    name = Path(path).name
    known = KNOWN.get(name.lower())
    role = next((r for rx, r in ROLES if rx.search(name)), "")
    folder = "/".join(Path(path).parent.parts[-2:])
    head = known or " ".join(x for x in (kind, role or ("file" if not kind.endswith(("file", "script")) else "")) if x)
    parts = [head + (f" in {folder}" if folder else "") + "."]
    shown = list(dict.fromkeys(names))
    if shown and not known and not (len(shown) == 1 and squash(shown[0]) == squash(Path(path).stem)):
        parts.append("Defines " + ", ".join(shown[:3]) + (f" and {len(shown) - 3} more" if len(shown) > 3 else "") + ".")
    if metric is not None:
        # Go: fan-in belongs to the package, not to the file
        own = metric["graph_node"] == path
        facts = [plural(int(metric["functions"]), "function")] if metric["functions"] else []
        if own and metric["fan_in"]:
            facts.append("used by " + plural(int(metric["fan_in"]), "file"))
        if facts:
            parts.append(", ".join(facts).replace("used", "Used" if len(facts) == 1 else "used", 1) + ".")
    return " ".join(parts)


# ------------------------------------------------------------------ main
def tracked(repo):
    """Regular tracked files (no symlinks, no submodules)."""
    out = subprocess.run(["git", "-C", str(repo), "ls-files", "-s", "-z"], capture_output=True, text=True,
                         errors="replace", check=True).stdout
    rows = (r.split("\t", 1) for r in out.split("\0") if "\t" in r)
    return sorted({p for head, p in rows if head.startswith("100")})

def read(f):
    """File text, or None for binary, huge or missing files."""
    try:
        if f.is_symlink() or f.stat().st_size > MAX_BYTES:
            return None
        raw = f.read_bytes()
    except OSError:
        return None
    return None if b"\0" in raw[:8000] else raw.decode("utf-8", errors="ignore").replace("\r\n", "\n")

def main(name):
    repo, out = ROOT / "repos" / name, ROOT / "exports" / name
    meta = json.load(open(out / "meta.json"))
    metrics = pd.read_csv(out / "metrics.csv", index_col="path")
    by_path = metrics.to_dict("index")
    files, documented = [], 0
    for p in tracked(repo):
        text = read(repo / p)
        kind, metric = kind_of(p), by_path.get(p)
        doc, source, names = doc_of(p, text) if text else ("", "", [])
        documented += bool(doc and metric is not None)
        files.append({"p": p, "n": text.count("\n") + 1 if text else 0, "k": kind, "a": int(metric is not None),
                      "t": doc or summary(p, kind, names, metric),
                      "s": source or "File name and analysis"})
    json.dump({"repo": name, "head_sha": meta["head_sha"], "schema_version": 1, "files": files},
              open(out / "structure.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"{name}: {len(files)} files, {documented} of {len(by_path)} analysed files explained by their own doc comment "
          f"-> {out / 'structure.json'}")
    try:
        flow.main(name)
    except Exception:                        # the Flow view is optional: keep the map and the rest of the analysis
        (out / "flow.json").unlink(missing_ok=True)
        print("FAILED: flow data, the Flow view will be empty")
        traceback.print_exc()

if __name__ == "__main__":
    main(sys.argv[1])
