# Smart N AI

A research assistant that takes a question, searches academic and web sources, pulls out findings, checks them against the source text, and writes a cited report you can download as Markdown or PDF.

Built with FastAPI, LangGraph, Streamlit and the Groq API (`openai/gpt-oss-120b`).

## How it works

1. The planner turns the question into a few search queries.
2. The search step collects results from OpenAlex, arXiv and DuckDuckGo.
3. The research step extracts findings from the collected snippets.
4. The verification step compares each finding with its source snippet.
5. The analysis step computes simple statistics on any numeric metrics found.
6. The report step writes the final Markdown report with numbered references.

Only titles, abstracts and search snippets are read, not full papers. The verification step is a screening pass, so check important claims against the original sources.

## Run locally

You need Python 3.12 and a Groq API key.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
```

Put your key in `.env`, then start the API and the UI in two terminals:

```bash
uvicorn app.main:app --reload
streamlit run frontend/dashboard.py
```

- UI: http://localhost:8501
- API docs: http://localhost:8000/docs

Or run everything, including Postgres, with Docker:

```bash
docker compose up --build
```

## Deploy on Render (free plan)

The repo has a `render.yaml` that creates one web service and one Postgres database.

1. Push this project to a GitHub repository.
2. In Render, choose New > Blueprint and select the repository.
3. When asked, enter your `GROQ_API_KEY`.
4. Apply the blueprint and wait for the first deploy to finish.

The web service runs Streamlit on the public port and the FastAPI server on `127.0.0.1:8000` inside the same container, started by `start.sh`. The API is therefore not reachable from outside. If you want it public, deploy it as its own service with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.

Things to know about the free plan:

- The service goes to sleep after 15 minutes without traffic, and the next visit takes about a minute to wake it.
- The filesystem is wiped on every restart, so SQLite will not keep data. That is why the blueprint attaches Postgres.
- A free Postgres database expires after 30 days, and only one free database is allowed per Render workspace. If you already have one, delete the `databases` block in `render.yaml`, create a free database elsewhere (Neon works), and set `DATABASE_URL` yourself.
- If Groq returns rate limit errors, lower "Maximum sources" in the sidebar.

## Configuration

| Variable | Default | Notes |
| --- | --- | --- |
| `GROQ_API_KEY` | none | Required |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | |
| `DATABASE_URL` | `sqlite:///./smart_n_ai.db` | `postgres://` and `postgresql://` URLs are accepted |
| `API_BASE_URL` | `http://127.0.0.1:8000` | Where the UI finds the API |
| `REQUEST_TIMEOUT` | `25` | Seconds, for search requests |

## API

- `POST /api/research` with `{"query": "...", "max_sources": 12, "include_web": true, "include_academic": true}`
- `GET /api/research` lists recent runs
- `GET /api/research/{run_id}` returns one run
- `GET /api/research/{run_id}/pdf` downloads the report as PDF
- `GET /health`

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```
