# LLM App Setup (Python + OpenRouter)

## 1. Folder structure

```
my-llm-app/
├── .env
├── .gitignore
├── requirements.txt
└── main.py
```

## 2. Get an API key

Create a key at <https://openrouter.ai/settings/keys>.

## 3. Create the files

### `.env`

```
LLM_API_KEY=sk-or-v1-your-key-here
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=google/gemini-3.1-flash-lite
```

- Replace the key with your real one.
- Use any model ID from <https://openrouter.ai/models>, including the `provider/` prefix.
- On Windows, check that the file isn't saved as `.env.txt`.

### `.gitignore`

```
.env
.venv/
__pycache__/
```

### `requirements.txt`

```
openai
python-dotenv
```

### `main.py`

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

required = ["LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL"]
missing = [name for name in required if not os.getenv(name)]
if missing:
    raise SystemExit(f"Missing in .env: {', '.join(missing)}")

client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)

response = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[{"role": "user", "content": "Hello"}],
)

print(response.choices[0].message.content)
```

## 4. Run it

Open a terminal inside `my-llm-app`.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```
