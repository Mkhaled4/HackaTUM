"""Writes an Emerge config per (repo, part) from configs/analyses.yaml and runs Emerge."""
import subprocess, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
EMERGE_LANG = {"java": ("java", [".java"]), "typescript": ("typescript", [".ts", ".tsx"]),
               "python": ("py", [".py"]), "go": ("go", [".go"])}
IGNORE_DIRS = ["node_modules", "__pycache__", "__tests__", "__mocks__", "migrations", "mocks", "testdata",
               "spec", "test", "tests", "storybook", "cypress", "playwright", "i18n", "xtend-gen", "src-gen"]
IGNORE_FILES = [".spec.ts", ".test.ts", ".test.tsx", ".stories.tsx", ".d.ts", "_test.go"]

def main(name):
    analyses = yaml.safe_load(open(ROOT / "configs" / "analyses.yaml"))[name.split("@")[0]]
    for part, cfg in analyses.items():
        lang, exts = EMERGE_LANG[cfg["lang"]]
        out = ROOT / "data" / name / "emerge" / part
        out.mkdir(parents=True, exist_ok=True)
        conf = {"project_name": f"{name}-{part}", "loglevel": "error", "analyses": [{
            "analysis_name": part,
            "source_directory": str((ROOT / "repos" / name / cfg["source"]).resolve()),
            "only_permit_languages": [lang], "only_permit_file_extensions": exts,
            "ignore_directories_containing": IGNORE_DIRS, "ignore_files_containing": IGNORE_FILES,
            "file_scan": ["number_of_methods", "source_lines_of_code", "dependency_graph",
                          "fan_in_out", "louvain_modularity"],
            "export": [{"directory": str(out)}, "json", "d3"]}]}
        path = ROOT / "configs" / "emerge" / f"{name}-{part}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        yaml.safe_dump(conf, open(path, "w"), sort_keys=False)
        print(f"running emerge: {name} {part} ...", flush=True)
        subprocess.run(["emerge", "-c", str(path)], check=False, stdout=subprocess.DEVNULL)
        ok = (out / "emerge-file_result_dependency_graph-data.json").exists()
        print("   done" if ok else "   FAILED: no graph data written")

if __name__ == "__main__":
    main(sys.argv[1])