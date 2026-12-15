# EcoWais

*Wais sa basura, wais sa bulsa.* A chatbot that helps Filipino households, students and small food businesses sort, reduce and compost waste.

**Live app:** https://ecowais-chatbot-genai.onrender.com

**Team:** Philip Andree C. Tupas and Jomar B. Ligas (DS314 final project)

## SDG and use case

SDG 12, Responsible Consumption and Production (targets 12.3, 12.5 and 12.8). Users can look up waste laws, sort items, estimate waste from a habit, plan composting and find types of drop-off places.

## Features

- RAG with BM25 keyword search over 25 documents (19 real-source summaries, 6 synthetic)
- Tools: knowledge search, item sorting, waste impact, composting plan, drop-off options, profile update
- Session memory: last 10 messages and a small profile
- LangGraph workflow with an input guard and a five-decision limit

## Setup

Use Python 3.11 or 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your Gemini key in `.env`. On macOS or Linux, use `python3`, `.venv/bin/python` and `cp`.

| Variable | Required | Value |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | Your Gemini API key |
| `GEMINI_MODEL` | No | Default `gemini-3.1-flash-lite` |

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

Open http://127.0.0.1:8000.

## Tests (no API key needed)

```powershell
.\.venv\Scripts\python.exe tests/test_retrieval.py
.\.venv\Scripts\python.exe tests/test_tools.py
.\.venv\Scripts\python.exe tests/test_memory.py
```

After editing `knowledge/sources/`, run `python scripts/build_knowledge.py`.

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`
- Environment variables: `GEMINI_API_KEY`, `GEMINI_MODEL`, `PYTHON_VERSION=3.12`

## Known limitations

- General guidance only; confirm local rules with the barangay or LGU.
- Item list, composting rules, drop-off types and some guides are synthetic.
- Impact figures use assumed weights; no CO2 estimates.
- The bot may choose a different tool than expected, list unused sources or add details not in its data.
- Memory clears on restart, after an hour idle or with New conversation.
- No rate limit, and the free server takes about a minute to wake.

Never commit `.env` or API keys.
