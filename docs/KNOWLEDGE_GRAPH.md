# Project knowledge graph

Source review: 2026-10-29, commit `d35b705` plus the local working tree.
Read [PROJECT_STATE.md](PROJECT_STATE.md) for freshness, recent work, and verification limits.
Paths below are repository-relative unless linked. This is a navigation and dependency
graph, not an additional application subsystem. Code is evidence of implementation;
the root instructions remain the required safety contract.

## Mission and boundaries

Final-year individual project supporting UN SDG 3: explain vetted health information
with traceable sources, refuse unsupported questions, and route emergency reports to
fixed India-specific escalation text. No diagnosis, prescriptions, dosages, numeric
health goals, or model-driven triage. No LangGraph, multi-agent application orchestration,
cross-encoder re-ranking, multi-tenancy, cross-session model memory, or mobile app.

## Runtime graph

```mermaid
flowchart TD
  Clerk[Clerk authentication] --> UI[React App and session sidebar]
  UI --> Chat[useChat]
  Chat --> Fetch[api.ts: fresh JWT per request]
  Fetch --> Auth[FastAPI CurrentUser / RS256 JWKS verification]
  Auth --> Route[api/chat.py]
  Route --> Limit[Redis Lua sliding window]
  Limit -->|denied| Error[RATE_LIMITED]
  Limit -->|allowed or Redis unavailable| Session[Resolve owned session; commit new session]
  Session --> Safety[red_flags.assess]
  Safety -->|emergency| Fixed[Fixed escalation; persist; return]
  Safety -->|ordinary or educational exemption| Embed[Gemini query embedding]
  Embed --> Search[pgvector cosine search; top 5]
  Search --> Floor[Keep similarity at least 0.65]
  Floor -->|empty| Refuse[Fixed no-context response; persist; return]
  Floor -->|context available| Prompt[Prompt plus source chunks plus current question]
  Prompt --> Groq[Groq primary]
  Groq -->|eligible failure| Gemini[Gemini fallback]
  Groq --> Answer[Generated answer]
  Gemini --> Answer
  Answer --> Notice[Append fixed educational notice when applicable]
  Notice --> Audit[Persist content, chunk IDs, provider, latency]
  Route --> SSE[SSE events]
  SSE --> Parser[sse.ts incremental UTF-8 parser]
  Parser --> Chat
  Chat --> Render[MessageBubble / EmergencyBanner / SourceCitations]
```

Authentication and request validation precede the four pipeline stages. Session database
work happens between rate limiting and red-flag assessment. Emergency handling avoids
retrieval and generation, but still needs authentication and persistence.

## Source nodes and responsibilities

| Node | Implementation | Relationships and constraints |
|---|---|---|
| Application shell | `frontend/src/main.tsx`, `App.tsx`, `index.css` | Clerk provider, signed-out landing, signed-in chat, responsive sidebar, persistent disclaimer; Tailwind 4 via Vite plugin |
| Chat UI | `frontend/src/components/ChatWindow.tsx`, `MessageBubble.tsx` | Compose/send/stop, history loading, simple prose/bold/bullets/citation formatting; emergency messages use a separate banner |
| Session UI | `frontend/src/hooks/useSessions.ts`, `components/SessionSidebar.tsx` | Fetch, select, create locally, adopt server ID, optimistic deletion and refresh |
| Chat state | `frontend/src/hooks/useChat.ts` | Owns abort controller and streamed text; `streamingSessionRef` prevents its own new session event from cancelling generation |
| Client protocol | `frontend/src/lib/api.ts`, `lib/sse.ts`, `types/index.ts` | Fresh Clerk token per request; fetch supports authenticated POST streaming; parser tolerates split frames and UTF-8 bytes |
| Safety UI | `EmergencyBanner.tsx`, `DisclaimerBar.tsx`, `RateLimitNotice.tsx`, `SourceCitations.tsx` under components | Emergency phone links, standing disclaimer, retry countdown, source metadata and cosine score |
| App wiring | `backend/app/main.py`, `config.py` | Router registration, CORS, logging, environment settings; shutdown closes Redis and DB engine |
| Authentication | `backend/app/deps.py`, `core/auth.py`, `api/protected.py` | Bearer JWT → cached JWKS verification → Clerk subject; `/api/me`; `request.state.user_id` bridges middleware task boundary |
| Rate limit | `backend/app/core/rate_limit.py`, `core/redis_client.py` | Atomic sorted-set Lua window; default 10/60 seconds per subject; fails open on Redis/OSError failures |
| Chat controller | `backend/app/api/chat.py`, `schemas/chat.py` | JSON and SSE paths; input 1–4000 characters; initial title is first line truncated to 60 characters, not an LLM call |
| Session ownership | `backend/app/services/sessions.py`, `api/sessions.py` | All reads scope by Clerk subject and exclude deleted sessions; unavailable/foreign IDs return 404; DELETE stamps `deleted_at` |
| Emergency gate | `backend/app/safety/red_flags.py`, `disclaimers.py` | Nine categories; normalization, hedge/denial handling, educational exemption, fixed notices and escalation responses |
| Query and document embeddings | `backend/app/rag/embeddings.py` | Shared model/dimension configuration; distinct retrieval task types; unit normalization; batching/throttling/retries for ingestion |
| Retrieval gate | `backend/app/rag/retriever.py` | `ORDER BY c.embedding <=> CAST(:query_vector AS vector)`; threshold filtering after top-k selection; empty context prevents generation |
| Prompt construction | `backend/app/rag/prompts.py` | Source blocks, exact `[Title]` citation instruction, untrusted question delimiters; only current question and retrieved context enter generation |
| Provider coordinator | `backend/app/llm/client.py` | Streaming and complete interfaces; fallback policy; `provider_switch` means discard primary partial text on server and client |
| Provider adapters | `backend/app/llm/groq_provider.py`, `gemini_provider.py`, `llm/__init__.py` | Groq 8-second SDK timeout, reasoning effort low; Gemini 12-second request timeout, thinking budget zero, automatic function calling disabled |
| Persistence | `backend/app/db/models.py`, `db/session.py`, `backend/migrations/` | Async SQLAlchemy; Alembic schema and HNSW cosine index; streaming generator owns its session |
| Operations | `backend/app/core/logging.py`, `core/exceptions.py`, `api/health.py` | Request/user context logs, controlled error payloads, unauthenticated dependency health |

## Protocol edges

| Endpoint/event | Producer → consumer | Meaning |
|---|---|---|
| `POST /api/chat` | JSON request → `ChatResponse` | Non-streaming equivalent pipeline; HTTP 429/503 for handled rate/provider failures |
| `POST /api/chat/stream` | `_chat_events` → `readEventStream` → `useChat` | HTTP streaming response; errors after streaming begins are events, not replacement HTTP status codes |
| `session` | resolved committed session → `useSessions.adoptSession` | Update active ID and sidebar without aborting the originating stream |
| `sources` | retrieved chunks → citation cards | UUID, exact title, URL, org, license, snippet, similarity |
| `token` | provider/fixed notice → assistant content | Append text |
| `provider_switch` | fallback coordinator → server parts and UI text buffer | Clear previous partial answer and start again |
| `red_flag` | safety gate → emergency banner | Whole fixed message plus category, no model generation |
| `no_context` | retrieval gate → refusal display | Fixed response; no model generation |
| `done` | persisted result → final UI metadata | Provider (nullable), latency, red-flag status |
| `error` | controller → error/countdown UI | `RATE_LIMITED`, `NOT_FOUND`, or `LLM_UNAVAILABLE` in handled SSE branches |
| `GET /api/sessions` | owned sessions → sidebar | Newest session first |
| `GET /api/sessions/{id}/messages` | owned history → `fromStored` | Chronological persisted messages; citation payload is not reconstructed |
| `DELETE /api/sessions/{id}` | owned session → soft deletion | 204 response |
| `GET /health` | DB/Redis probes → health payload | HTTP 200 even when degraded; does not test provider credentials or corpus completeness |

## Data graph

```mermaid
erDiagram
  DOCUMENT ||--o{ CHUNK : contains
  SESSION ||--o{ MESSAGE : contains
  CLERK_SUBJECT ||--o{ SESSION : owns
  MESSAGE }o..o{ CHUNK : references_UUID_array
  DOCUMENT {
    uuid id PK
    text title
    text source_url
    text source_org
    text license
    string content_hash UK
  }
  CHUNK {
    uuid id PK
    uuid document_id FK
    vector embedding_768
    text content
    int chunk_index
    int token_count
  }
  SESSION {
    uuid id PK
    text clerk_user_id
    text title
    timestamp deleted_at
  }
  MESSAGE {
    uuid id PK
    uuid session_id FK
    text role
    text content
    uuid_array retrieved_chunk_ids
    text llm_provider
    int latency_ms
    boolean was_red_flag
  }
```

`CLERK_SUBJECT` is an external identity, not a local table. The message/chunk link is
an audit UUID array, not a foreign-key-enforced association. Provider and chunk IDs
can be null on fixed safety paths; generated responses carry their retrieved IDs.
Force re-ingestion can replace chunks, so this is not an immutable source archive.

## Corpus and evaluation graph

```mermaid
flowchart LR
  Notes[CORPUS_NOTES licensing rules] --> Manifest[corpus_manifest.json]
  Manifest --> Verify[verify_corpus.py URL checks]
  Manifest --> Fetch[fetch_corpus.py / manual browser save]
  Fetch --> Raw[data/raw - ignored]
  Raw --> Extract[rag/extract.py]
  Extract --> Clean[ingest.py cleaning and content hash]
  Clean --> Chunk[rag/chunker.py]
  Chunk --> Embed[embed_documents]
  Embed --> Store[documents and chunks]
  Store --> Retrieval[retriever.py]
  Retrieval --> Bench[benchmark.py]
  Bench --> Results[BENCHMARKS.md / benchmark_results.json / similarity.svg]
```

Manifest contains 50 source entries across WHO, NHS, CDC, and NIH. The repository's
licensing policy excludes MedlinePlus; follow [CORPUS_NOTES.md](../data/CORPUS_NOTES.md)
before adding sources. This memory records project policy, not a fresh legal review.
Raw/processed content is ignored. A manifest entry is not proof of current ingestion.
Extraction supports HTML, MIME MHTML, PDF, and plain text, with block-page diagnostics.
Chunking uses `cl100k_base`, headings, 400–600-token target chunks and 80-token overlap.
Unchanged cleaned content hashes make ingestion a no-op; `--force` replaces content.

## Test and change-impact graph

| Change area | Tests/evidence to consult |
|---|---|
| Emergency patterns, hedges, exemptions, notices | `backend/tests/test_red_flags.py`, `test_red_flags_educational.py`, `test_chat_pipeline.py` |
| Retrieval SQL, threshold, metadata | `backend/tests/test_retriever.py`, `test_chat_pipeline.py`; DB/corpus required for integration coverage |
| Provider selection and failures | `backend/tests/test_fallback.py`; preserve mid-stream reset and auth-error fallback behavior |
| Ownership or auth | `backend/tests/test_auth.py`; preserve 404 behavior and soft-delete filtering |
| Redis window or retry countdown | `backend/tests/test_rate_limit.py`, `test_chat_pipeline.py`; Redis-dependent tests may skip |
| Extraction or corpus processing | `backend/tests/test_extract.py`, `test_chunker.py`; source policy in corpus notes |
| SSE names/payloads or streaming UI | `frontend/src/lib/sse.test.ts`; coordinate Python schemas, SSE producer, TS union, parser and hook; parser tests alone do not prove hook behavior |
| UI components/styles | Frontend build and focused visual verification; no dedicated component test suite found in this scan |

`backend/tests/conftest.py` closes shared DB/Redis pools after each test to avoid event-loop
reuse failures. The `live` marker calls external APIs. Existing integration fixtures may
skip when infrastructure or ingested chunks are unavailable: always report skips.

## Deployment and supporting artifacts

Local: `docker-compose.yml` runs pgvector/Postgres 16 and ephemeral Redis 7; backend and
Vite run on the host. `backend/Dockerfile` runs migrations then Uvicorn as a non-root user.
`render.yaml` configures the backend; `frontend/vercel.json` configures SPA hosting.
README records Vercel/Render with Neon and Upstash; live deployment was not checked in
this review. Read README for connection-string, CORS, Vercel root-directory and corpus
re-ingestion details before deployment. Never copy `.env` values into memory.

`PROJECT_PLAN.md` is the original phased specification, not current implementation proof.
`docs/DESIGN.md` explains architectural decisions; `docs/DEMO.md` is the demo runbook.
`backend/scripts/generate_presentation.py` and `update_redesigned_deck.py` produce academic
presentation artifacts under `docs/`. PDF/PPTX and lifecycle images are deliverables,
not runtime dependencies. Study guides are learning material. Local `agent_monitor.py`,
`antigravity_control.py` and `.agents/agents/` are development tooling, not application
multi-agent architecture; no tooling was executed during the scan.


### Full academic report artifact (2026-10-29)

`output/pdf/health_assistant_report/main.tex` includes `metadata.tex`, `frontmatter.tex`,
eight files under `chapters/`, and `references.tex` to compile the 43-page report PDF.
`make_figures.py` generates four Graphviz diagrams; `make_dfd.py` generates the logical
DFD; `make_charts.py` plots the bundled historical `benchmark_snapshot.json`.
Included diagram PDFs mean these generators are not required for ordinary LaTeX builds.
Screenshot filenames are checked conditionally: absent images render explicit blank slots.
`README.md` in the report folder is the completion/build guide; `VERIFICATION.md` records
artifact checks. `output/pdf/Health_Assistant_Report_Source.zip` is the portable source
bundle. Report artefacts are documentation outputs, not runtime application dependencies.


### Report revision status (2026-10-30)

The generated use-case, ER and DFD figures are not user-approved: their notation did not
match the expected formal diagrams in the sample. The user plans to create replacements.
Keep the existing report as a draft; integrate supplied replacements and rebuild when
available. See PROJECT_STATE.md for the latest conversation decisions and remaining inputs.
