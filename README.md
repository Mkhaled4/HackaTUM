# Repo Analyzer

One command for a GitHub repo: clone, auto-config, full analysis pipeline, two versions (March 2025 and now), and export for the website.

## Requirements

- Python 3
- Git
- Emerge, available on your `PATH`
- An LLM API key (optional)

## Setup

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## LLM settings (optional)

Create a `.env` file in the project root:

```
LLM_API_KEY=sk-or-v1-your-key-here
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=google/gemini-3.1-flash-lite
```

## Usage

```bash
# Repo name is taken from the URL
python analyze.py https://github.com/owner/repo

# Choose the name yourself
python analyze.py https://github.com/owner/repo --name foo

# Start the website when finished
python analyze.py https://github.com/owner/repo --serve
```

If the repo was already cloned under that name, it is updated with `git pull --ff-only`.

## Pipeline

1. Clone or update the repo
2. Auto-config (languages, source folders, aliases)
3. Git history
4. Emerge (dependency parsing)
5. Dependency graph
6. Findings
7. Report and priorities
8. Export
9. Version snapshots (March 2025 and now)
10. Export again, with history

The run stops at the first step that fails.

## Output

| Folder | Content |
| --- | --- |
| `repos/<name>` | Cloned repository |
| `data/<name>` | Analysis data |
| `exports/<name>` | Files for the website |

With `--serve`, open <http://localhost:8000/site/> and pick the repo in the dropdown.

## Notes

- The name is converted to lower case, and unsupported characters become `-`.
- Words that Emerge skips in paths (such as `test`, `spec` or `mock`) are replaced in the folder name. For example, `test` becomes `tst`.
- To compare with a different older version, change `COMPARE_WITH` in `analyze.py`.
