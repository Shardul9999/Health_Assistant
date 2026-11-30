# AI-Powered Health Symptom-Checker

A health information assistant that answers questions **only** from vetted medical
reference material (WHO, NHS, CDC, NIH) and cites its sources in every answer. If no
source covers the question, it refuses instead of guessing. If a message describes an
emergency, it shows emergency numbers immediately, without calling the AI model at all.

> **Informational only.** Not medical advice, and not a substitute for professional
> diagnosis. In an emergency in India call **112**, or an ambulance on **108**.

**Live app:** https://health-assistant-lake.vercel.app

![Chat interface with a cited answer](output/pdf/screenshots/01-chat.png)

---

## How it works

The project's core idea is that grounding and safety should be enforced by the code
itself, not just requested in the prompt. Every message passes through four steps in
order, and two of them can stop the request before any model is called:

| Step | What happens | Early exit |
|---|---|---|
| 1. Rate limit | Redis sliding window: 10 requests per 60 seconds per user | "Too many requests" with a countdown |
| 2. Red-flag scan | Pattern scan for 9 emergency categories (chest pain, stroke, breathing, self-harm and others) | Fixed emergency message with 112, 108 and Tele-MANAS 14416. **No AI call.** |
| 3. Retrieval | Question embedded with Gemini; top 5 passages found with pgvector, keeping only those with cosine similarity ≥ 0.65 | Fixed "no reliable source" refusal. **No AI call.** |
| 4. Generation | Groq (`gpt-oss-120b`) writes the answer from the retrieved passages only, citing exact source titles; falls back to Gemini 2.5 Flash if Groq fails | — |

Answers stream to the browser token by token. Every stored answer records which source
passages it used, which model produced it and how long it took.

| Emergency message | Question outside the corpus |
|---|---|
| ![Emergency banner](output/pdf/screenshots/03-emergency.png) | ![No-context refusal](output/pdf/screenshots/04-refusal.png) |

## Features

- **Cited answers:** inline `[Source Title]` citations and an expandable source panel
  with organisation, link, licence and similarity score
- **Deterministic emergency handling** with Indian emergency numbers and one-tap call buttons
- **Refusal instead of guessing** when the corpus has no relevant passage
- **Provider fallback:** if the primary model fails mid-answer, the partial text is
  discarded and the fallback model answers cleanly
- **Per-user conversation history** with Clerk sign-in; one user can never see another's sessions
- **Vetted corpus** of 50 documents, including India-relevant topics such as dengue,
  malaria, tuberculosis, typhoid, snakebite and heat illness

## Results

From the recorded benchmark of 50 questions ([full report](docs/BENCHMARKS.md)):

| Measure | Result |
|---|---|
| In-corpus questions answered with sources | 27 / 30 |
| Out-of-corpus questions correctly refused | 8 / 8 |
| Emergency messages escalated without any AI call | 12 / 12 |
| Citations matching a retrieved source | 129 / 129 |
| Median time for a full answer | about 2.5 s (first token after about 1.1 s) |
| Red-flag check | about 0.1 ms |

Automated tests: 283 backend tests (pytest) and 16 frontend tests (Vitest).

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS |
| Backend | Python 3.11, FastAPI, SQLAlchemy (async), Alembic |
| Database | PostgreSQL 16 with pgvector (HNSW index) |
| Rate limiting | Redis 7 (atomic Lua script) |
| Authentication | Clerk (RS256 JWT) |
| AI services | Gemini embeddings (`gemini-embedding-001`, 768 dims), Groq `openai/gpt-oss-120b`, Gemini 2.5 Flash |
| Hosting | Vercel (frontend), Render (backend), Neon (Postgres), Upstash (Redis) |

---

## Running it locally

### Prerequisites

- Docker Desktop
- Python 3.11
- Node.js 20+
- Free accounts for Clerk, Groq and Google AI Studio (Postgres and Redis run in Docker)

### 1. API keys

| Service | Where to get the key | Goes in |
|---|---|---|
| Clerk | [dashboard.clerk.com](https://dashboard.clerk.com) → your app → API Keys | Publishable key → `frontend/.env`; secret key and JWKS URL → `backend/.env` |
| Groq | [console.groq.com/keys](https://console.groq.com/keys) | `backend/.env` |
| Gemini | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | `backend/.env` |

```bash
cp backend/.env.example backend/.env      # fill in the secrets
cp frontend/.env.example frontend/.env    # fill in the publishable key
```

`.env` files are gitignored. Never commit real values.

### 2. Database and Redis

```bash
docker compose up -d
```

This starts PostgreSQL 16 with pgvector on port 5432 and Redis 7 on port 6379.

### 3. Backend

```bash
cd backend
py -3.11 -m venv .venv                    # Windows; python3.11 -m venv .venv elsewhere
.venv/Scripts/activate                    # source .venv/bin/activate elsewhere
pip install -r requirements.txt
alembic upgrade head                      # creates the four tables and the HNSW index
uvicorn app.main:app --reload --port 8000
```

Check it with `curl http://localhost:8000/health`, which should report the database,
pgvector and Redis as reachable.

### 4. Frontend

```bash
cd frontend
npm install
npm run dev            # http://localhost:5173
```

### 5. Load the reference corpus

The source documents are listed in [`data/corpus_manifest.json`](data/corpus_manifest.json).
The downloaded files live in `data/raw/`, which is gitignored for licensing reasons (see
[`data/CORPUS_NOTES.md`](data/CORPUS_NOTES.md)), so a fresh clone has to fetch them:

```bash
cd backend
python scripts/fetch_corpus.py       # downloads every page the sites allow
python scripts/ingest.py --all       # extracts, chunks and embeds everything in data/raw/
```

Eight CDC pages block automated downloads. `fetch_corpus.py` lists them; open each in a
browser, save it with `Ctrl+S` (single-file `.mhtml` is simplest), rename the file to its
manifest id (for example `data/raw/cdc-stroke-signs.mhtml`) and run `ingest.py --all` again.
Ingestion skips documents whose text hasn't changed, so re-running it is safe.

### Tests

```bash
cd backend && pytest -m "not live"     # "live" tests call the real Gemini API
cd frontend && npm test -- --run
```

The retriever tests skip themselves until the corpus has been ingested.

---

## Deploying your own copy

The repository includes a Render blueprint ([`render.yaml`](render.yaml)) for the backend
and a Vercel config ([`frontend/vercel.json`](frontend/vercel.json)) for the frontend.
Points that are easy to get wrong:

- **Postgres:** use a provider with pgvector (Neon works). Write the URL as
  `postgresql+asyncpg://...` and remove the query string (asyncpg rejects `sslmode=`).
  On Neon, use the direct endpoint, not the `-pooler` one.
- **Redis:** use the Redis protocol URL (`rediss://...`), not a REST URL.
- **Backend:** set every `sync: false` variable in the Render dashboard, set
  `ENVIRONMENT=production`, and put the frontend's production domain in `ALLOWED_ORIGINS`.
  A missing origin there is the usual reason the frontend loads but can't reach the API.
- **Frontend:** set the Vercel root directory to `frontend`, set
  `VITE_CLERK_PUBLISHABLE_KEY` and `VITE_API_BASE_URL`, and turn off Deployment Protection.
- **Corpus:** run `python scripts/ingest.py --all` with `DATABASE_URL` pointing at the
  hosted database.

On Render's free tier the backend sleeps after 15 minutes idle, so the first request
afterwards takes 30–60 seconds. Open the
[health endpoint](https://health-assistant-api-3aoy.onrender.com/health) first to wake it.

## Benchmarks

```bash
cd backend
python scripts/benchmark.py            # full run; writes docs/BENCHMARKS.md
python scripts/benchmark.py --limit 10 # quick sample
```

The run is paced to stay within Groq's free-tier token budget.

## Repository layout

```
backend/    FastAPI service: auth, rate limiting, safety, retrieval, generation, persistence
frontend/   React + TypeScript single-page app
data/       Corpus manifest and licensing notes (downloaded sources are gitignored)
docs/       Design document, benchmarks, demo script, evaluation presentation
output/pdf/ Project report (LaTeX source, figures, screenshots and compiled PDF)
```

## Documentation

- [Project report (PDF)](output/pdf/health_assistant_report/Health_Assistant_Report.pdf):
  full write-up with design diagrams, test cases and results
- [Design document](docs/DESIGN.md): architecture and the reasoning behind it
- [Benchmarks](docs/BENCHMARKS.md): measured latency, retrieval and citation results
- [Demo script](docs/DEMO.md): questions to show what the assistant can and cannot answer

## Safety rules

These are requirements of the design, not optional polish:

- Emergency messages are answered with fixed text before retrieval, with no AI call.
- If retrieval finds nothing above the similarity threshold, the assistant says so
  instead of answering from the model's own knowledge.
- The assistant never diagnoses, prescribes or gives dosages.
- The medical disclaimer is always visible and cannot be dismissed.
- User messages are treated as data, never as instructions.

## About

Final-year project by **Shardul Shripad Hingane**, Department of Information Technology,
Shri Guru Gobind Singhji Institute of Engineering and Technology, Nanded, under the
guidance of **Prof. C. P. Navdeti**. The project supports UN Sustainable Development
Goal 3, Good Health and Well-being.
