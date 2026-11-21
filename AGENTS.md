# AI Health Symptom-Checker — Repository Instructions & Architecture Memory

## Persistent project context (added 2026-10-29)

For each new chat in this repository:

1. Read `docs/PROJECT_STATE.md` for the latest handoff and verification status.
2. Read `docs/KNOWLEDGE_GRAPH.md` for architecture, dependencies, data flow, and test mapping.
3. Check `git status --short`, recent Git history, and committed/staged/unstaged changes
   since the handoff baseline. Inspect relevant untracked work too. Do not overwrite it.
4. Use this context to avoid asking the user to explain the project again. Verify changed
   or task-specific details in source; do not blindly trust older summaries.
5. Before completing substantive work, update the handoff with changes, decisions,
   verification results/skips, remaining work, and the reviewed date/commit. Update the
   graph when architecture, contracts, dependencies, or safety behavior change.

The safety requirements below remain mandatory. For descriptions of implemented behavior,
prefer current source and tests over historical plans or prose. The handoff records known
nuances: SSE errors are events, history is not passed into generation, audit fields can
be null for fixed replies, and old test counts/benchmark timings are not fresh results.
Do not store credentials, user health data, or transcript dumps in project memory.
These files provide durable context when repository instructions are loaded; they do not
run a background monitor or grant permission to execute local agent tooling.

---


## Persistent project context (added 2026-10-29)

For each new chat in this repository:

1. Read `docs/PROJECT_STATE.md` for the latest handoff and verification status.
2. Read `docs/KNOWLEDGE_GRAPH.md` for architecture, dependencies, data flow, and test mapping.
3. Check `git status --short`, recent Git history, and committed/staged/unstaged changes
   since the handoff baseline. Inspect relevant untracked work too. Do not overwrite it.
4. Use this context to avoid asking the user to explain the project again. Verify changed
   or task-specific details in source; do not blindly trust older summaries.
5. Before completing substantive work, update the handoff with changes, decisions,
   verification results/skips, remaining work, and the reviewed date/commit. Update the
   graph when architecture, contracts, dependencies, or safety behavior change.

The safety requirements below remain mandatory. For descriptions of implemented behavior,
prefer current source and tests over historical plans or prose. The handoff records known
nuances: SSE errors are events, history is not passed into generation, audit fields can
be null for fixed replies, and old test counts/benchmark timings are not fresh results.
Do not store credentials, user health data, or transcript dumps in project memory.
These files provide durable context when repository instructions are loaded; they do not
run a background monitor or grant permission to execute local agent tooling.

---


> **Auto-loaded by Antigravity / Gemini for all future chats in this project.**
> Keep this knowledge in active context. Do not re-search the codebase to rediscover the core architecture.

---

## 1. Project Mission & Non-Negotiable Invariants

- **Thesis**: Grounding and safety must be properties of the architecture, not suggestions in the prompt.
- **Academic Context**: Final-year individual project mapped to UN SDG 3 (Good Health and Well-being).
- **Core Invariants**:
  1. **No Unsourced Claims**: Retrieval similarity floor ($0.65$) is strictly enforced. If 0 chunks clear the floor, the LLM is **never called**; the system halts and returns a predetermined refusal (`NO_CONTEXT_RESPONSE`).
  2. **No Diagnosis**: System prompt forbids diagnosis, prescriptions, drug dosages, numeric goals, and triage. Critical emergencies short-circuit **before** retrieval and LLM reasoning.
  3. **Traceability**: Inline citations must match exact source titles `[Title]`. Every assistant message stores `retrieved_chunk_ids`, `llm_provider`, and `latency_ms` in PostgreSQL for auditing.
- **Deliberately Out of Scope**: LangGraph/multi-agent orchestration, cross-encoder re-ranking, multi-tenancy, cross-session memory, mobile app.

---

## 2. Request Lifecycle & The 4-Step Pipeline

Every message via `POST /api/chat/stream` executes these steps in strict order:
1. **Rate Limit**: Redis Lua sliding window (10 requests / 60 seconds per Clerk `sub`). Fails open if Redis is down. Over limit $\to$ yields `429 RATE_LIMITED` event with live retry countdown.
2. **Red-Flag Scanner**: Regex on normalized raw message across 9 emergency categories. Sub-millisecond ($<0.1\text{ ms}$). Matches short-circuit instantly to fixed emergency text with Indian emergency numbers (112, 108, Tele-MANAS 14416). Retrieval & LLM are skipped entirely.
3. **Vector Retrieval**: Query embedded via Gemini `RETRIEVAL_QUERY` (768-dim) $\to$ pgvector `<=>` cosine distance search with floor $\ge 0.65$. If no chunks survive, halts with `NO_CONTEXT_RESPONSE`.
4. **LLM Generation**: Groq primary (`openai/gpt-oss-120b`, 8s timeout) with fallback to Gemini (`gemini-2.5-flash`, 12s timeout). Streamed token-by-token over Server-Sent Events (SSE).

---

## 3. Directory & File Reference

### Backend (`backend/app/`)
- `main.py`: FastAPI initialization, CORS (`allowed_origins`), lifespan handler disposing Redis/SQLAlchemy.
- `config.py`: Pydantic `BaseSettings` (`gemini-embedding-001`, `openai/gpt-oss-120b`, `gemini-2.5-flash`).
- `deps.py`: `CurrentUser` dependency verifying Clerk JWT and binding `user_id` to `structlog` ContextVars and `request.state`.
- `api/chat.py`: `POST /api/chat` (synchronous) and `POST /api/chat/stream` (SSE). Generator manages its own DB session.
- `api/sessions.py`: Session CRUD (`GET /api/sessions`, `GET .../messages`, `DELETE ...` soft-delete).
- `api/health.py`: `GET /health` unauthenticated check for Postgres + pgvector and Redis reachability.
- `safety/red_flags.py`:
  - Categories: `CARDIAC`, `BREATHING`, `STROKE`, `BLEEDING`, `HEAD_INJURY`, `CONSCIOUSNESS`, `ANAPHYLAXIS`, `SEIZURE`, `SELF_HARM`. Checked in enum order.
  - **Hedge Asymmetry**: Window cleans hedges (`not sure if`, `no idea`) before checking denials. *"no chest pain"* does not escalate; *"not sure if this is chest pain"* escalates.
  - **Educational Exemption**: `_EDUCATIONAL_OPENER` + no `_PERSONAL_REPORT` allows condition nouns (e.g. *"what is a stroke"*). Never exempts `SELF_HARM`. Passes still append `educational_notice` for top 5 emergency topics.
- `safety/disclaimers.py`: Fixed text: `STANDARD_DISCLAIMER`, `NO_CONTEXT_RESPONSE`, `_ESCALATIONS` (India 112, 108, 14416).
- `rag/embeddings.py`: `gemini-embedding-001`, Matryoshka 3072 $\to$ 768 dims, asymmetric task types (`RETRIEVAL_DOCUMENT` vs `RETRIEVAL_QUERY`). Normalizes truncated vectors to unit length ($1.0$).
- `rag/retriever.py`: pgvector cosine search (`1 - (c.embedding <=> :query)`). Orders by raw operator `<=>` to use HNSW index. Discards `< 0.65`.
- `rag/prompts.py`: System prompt, `<user_message>` delimiters, prompt injection defense, inline `[Title]` citation rule.
- `rag/chunker.py`: Splits on headings $\to$ packs paragraphs to 400–600 tokens with 80-token overlap (`tiktoken` `cl100k_base`).
- `rag/extract.py`: Trafilatura + Chrome/Edge single-file `.mhtml` MIME parser + PDF (`pymupdf`) + bot-block page sniffer.
- `llm/client.py`: Primary Groq $\to$ Fallback Gemini. Emits `provider_switch` mid-stream to discard partial tokens and regenerate cleanly.
- `llm/groq_provider.py`: `openai/gpt-oss-120b` with `reasoning_effort="low"`.
- `llm/gemini_provider.py`: `gemini-2.5-flash` with `thinking_budget=0` and `automatic_function_calling=disable`.
- `core/rate_limit.py`: Atomic Lua script sliding window over Redis sorted set (`ratelimit:<user_id>`). Fails open.
- `core/auth.py`: Clerk RS256 JWT verification using `PyJWKClient` (auto key rotation, 5s clock skew leeway).
- `db/models.py`: SQLAlchemy async models (`Document`, `Chunk`, `Session`, `Message`).
- `migrations/versions/0001_initial_schema.py`: Tables + HNSW index on `chunks (embedding vector_cosine_ops)`.

### Frontend (`frontend/src/`)
- `lib/sse.ts`: Custom `ReadableStream` parser using `TextDecoder({ stream: true })` and `drainBuffer()`. Handles arbitrary network chunk boundaries and split multi-byte UTF-8 bytes.
- `lib/api.ts`: Fetch wrapper attaching dynamic Clerk token via `getToken()`.
- `hooks/useChat.ts`: Chat state machine. `streamingSessionRef` prevents incoming session IDs from cancelling their own active stream.
- `components/EmergencyBanner.tsx`: High-visibility red alert card with `tel:112`, `tel:108`, `tel:14416` buttons (never a chat bubble).
- `components/SourceCitations.tsx`: Collapsible citation list with org badges (WHO, NHS, CDC, NIH) and cosine scores.
- `components/DisclaimerBar.tsx`: Standing non-dismissible medical disclaimer at the top.
- `components/RateLimitNotice.tsx`: 429 banner with live second countdown.

### Data & Licensing (`data/`)
- `corpus_manifest.json`: 50 vetted sources across WHO, NHS, CDC, and NIH.
- `CORPUS_NOTES.md`:
  - **MedlinePlus Excluded**: Dropped due to proprietary A.D.A.M. & AHFS vendor copyright terms that forbid ingestion into health IT/EHR systems.
  - Includes India-specific conditions: Dengue, Malaria, Tuberculosis, Typhoid, Snakebite envenoming, Heat stroke.

---

## 4. Critical Implementation Rules & Gotchas

1. **FastAPI Generator DB Session**:
   In `POST /api/chat/stream`, do NOT use `Depends(get_db)`. FastAPI terminates dependency-managed sessions when the route returns, which crashes streaming generators. Use `async with AsyncSessionLocal() as db:` inside `_chat_events`.
2. **Immediate Session Row Commit**:
   Commit the new `Session` row immediately before yielding the first SSE event. Otherwise, client sidebar fetching will 404 on the announced session ID while generation is in progress.
3. **IDOR & Security Returns**:
   A session ID belonging to another user must return **404**, never 403. Confirming an ID exists leaks data.
4. **HNSW Vector Index Usage**:
   Never write `ORDER BY similarity DESC` in SQL. pgvector requires `ORDER BY c.embedding <=> CAST(:query_vector AS vector)` to trigger index scans.
5. **Gemini Thinking Budget**:
   `gemini-2.5-flash` thinks by default, eating max output tokens. Always set `thinking_budget=0` for extractive context tasks.
6. **Starlette ContextVar Trap**:
   Starlette runs middleware in a separate async task from endpoints. A `ContextVar` set in an auth dependency won't be seen by middleware exit logs. Also save `user_id` on `request.state.user_id`.

---

## 5. Development & Testing Commands

```bash
# Infrastructure
docker compose up -d                        # Postgres 16 (pgvector) + Redis 7

# Backend
cd backend
source .venv/bin/activate                   # or .venv/Scripts/activate
uvicorn app.main:app --reload               # http://localhost:8000
pytest tests/                               # run 283 pytest suite

# Frontend
cd frontend
npm run dev                                 # http://localhost:5173
npm test -- --run                           # run Vitest suite (SSE parsing)

# Corpus Tools
python backend/scripts/ingest.py --all      # Ingest all raw HTML/MHTML files
python backend/scripts/benchmark.py         # Generate docs/BENCHMARKS.md
```
