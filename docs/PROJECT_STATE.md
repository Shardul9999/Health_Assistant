# Current project state and handoff

Conversation handoff updated: **2026-11-29**. Last code review: **2026-10-29**. Code baseline: **`d35b705`** (2026-09-25); HEAD `b76138c` adds only docs/report/agent tooling.
This is a repository snapshot, not a claim that hosted services are currently healthy.
Start with this file and [KNOWLEDGE_GRAPH.md](KNOWLEDGE_GRAPH.md); then inspect only the
files relevant to the task and changes since this baseline.

## Report revision for faculty review (2026-11-29)

- The project now runs on Windows (moved from Linux on 2026-11-21). No LaTeX is installed
  locally; the report is compiled with the local Docker image `health-report-latex:local`
  (TeX Live medium plus the needed packages). See `output/pdf/README.md`.
- The report was revised against the department sample (`~/Downloads/ReportFinalProject (1)/main.tex`):
  student/guide details filled (guide and HOD are the same person, Prof. C. P. Navdeti;
  Director and Coordinator names taken from the sample), sample-style cover, certificate,
  declaration and acknowledgment, report-preparation meta text removed, chapters expanded
  (named previous solutions, numbered gaps, development stages, UI description, real code
  excerpts, test Result column, recommendations list, more external references).
  The result is a 48-page PDF; screenshots appear only if their files exist.
- Diagrams were left unchanged; the user plans to redraw them in a UML/diagram tool.
- Fresh checks 2026-11-29: backend `pytest -m "not live"` 275 passed, 7 skipped (retriever
  tests; local DB empty), frontend Vitest 16 passed, frontend build passed.
- Corpus check: manifest and `data/raw/` still hold the original 50 documents; the local
  Docker database has the schema but 0 documents. No post-report corpus additions were found.
- Still open: project dates, submission date, signatures, optional screenshots, diagrams.
- Later on 2026-11-29: corpus re-ingested into the local Docker DB (50 documents, 169
  chunks; the 3 Sep benchmark store had 168). Retriever tests now pass (8/8). A fifth
  screenshot slot `05-educational.png` was added to Chapter 5. VS Code LaTeX Workshop is
  configured in `.vscode/settings.json` to build via the Docker image.
- Diagrams replaced with TikZ sources in `output/pdf/figures/tikz/` (workflow, lifecycle,
  architecture, ER, Level-1 DFD, UML use case), styled after the department sample but
  drawn from the real code and schema. The sample's own diagrams carry Google C2PA
  "Created by Google Generative AI" metadata; ours are vector TikZ with no such metadata.
  Five screenshots are in Chapter 5; the report is 50 pages.
- Windows Smart App Control intermittently blocked `cryptography`'s `_rust.pyd` when
  starting uvicorn ("An Application Control policy has blocked this file"); simply
  retrying worked.

## Latest conversation decisions (2026-10-30)

The user asked to preserve the conversation through this point for future chats.

- The full report has been generated and delivered as a 43-page PDF and editable LaTeX
  ZIP (paths below), following the supplied sample report. Submission is planned for
  Saturday, 31 October 2026.
- Personal/academic details, guide and institutional contributor names, work/submission
  dates, signatures, optional acknowledgments/disclosure, repository URL and four real
  screenshots remain blank as explicitly requested. Do not invent or fill them.
- **The user rejected the generated diagrams' notation/presentation**, specifically the
  use-case, database ER and data-flow diagrams. The sample use-case diagram uses human
  stick-figure actors; the generated version used boxes. The user expects standard
  academic diagram notation matching the supplied sample, not simplified component
  illustrations. Previous layout verification does not mean the user accepted the figures.
- The user plans to **create replacement diagrams themselves**. No replacements have
  been received or integrated yet. Do not regenerate diagrams or claim this feedback is
  resolved unless the user requests it or provides their replacements.
- On receiving the user's diagrams (PNG, PDF or SVG), integrate them into the report,
  adjust sizing/captions and recompile/visually check the PDF. Preserve the written
  report and intentional blanks unless further changes are requested. The user need
  not edit LaTeX to have replacements integrated.
- For diagram guidance, match the sample's formal notation while retaining this project's
  actual implementation: UML actors/use-case ovals/system boundary; ER entities, keys,
  relationships and cardinalities; DFD processes, external entities, stores and labelled
  flows. The four actual tables are documents, chunks, sessions and messages. The
  message-to-chunk UUID-array link is logical, not an enforced foreign key.

Current generated figure references are `figures/usecase.pdf`, `figures/erdiagram.pdf`
and `figures/dfd.pdf` in the report source directory. They remain in the delivered PDF
until replacements arrive. The report is a draft pending user details and diagram revision,
not a fully approved submission. Preserve the external sample directory unchanged.

## Current implementation

The repository contains the full React/FastAPI chat application, safety and retrieval
gates, Groq→Gemini fallback, ownership-checked history, corpus ingestion, tests, deployment
configuration, benchmarks, and evaluation presentations. Default models are
`gemini-embedding-001` (768 dimensions), `openai/gpt-oss-120b`, and `gemini-2.5-flash`.
Default retrieval top-k is 5 with threshold 0.65. Settings are environment-overridable;
the repository's required safety floor must be preserved.

The original plan's milestones are design 2026-09-26, prototype 2026-10-31, final
2026-12-01. These are planned dates, not verified submission/completion status.
No new feature implementation was requested during this context-building task.

## Report submission context (2026-10-29)

The user identified `/home/ssh/Documents/Report_Format` as the required report format
for submission on Saturday (2026-10-31 given this session's date). It contains a
989-line `main.tex`, `Sggs logo.png`, and five diagram images: `architecture.png`,
`workflow.png`, `erdiagram_accurate.png`, `dfd.png`, and `usecase.png`.
The LaTeX source was inspected; it is a completed sample for **QuoteLogic (MEMS)**,
not the Health Assistant report. Sample student/guide details, dates, prose, references,
and diagrams must not be assumed to apply to this project.

Format: A4 report class, 12pt Times-style font, 1.5 line spacing, 1.25-inch side
margins, 1-inch top/bottom margins, page border, roman-numbered front matter.
Front matter includes cover, certificate, student declaration, acknowledgment,
abstract, contents, and lists of figures/tables. Chapters: Introduction; Literature
Survey; Approach Used; System Design; System Implementation & Testing; Future Scope;
Results and Discussion; Conclusions and Recommendations; followed by References.
The template was not modified and no report draft was created in this inspection.
The later request confirmed a complete report; see the report deliverables and latest
diagram-revision decisions above. This external directory may not exist in other clones.

## Full report completed (2026-10-29)

The user requested the full current-state report, leaving personal details, screenshots
and other user-supplied information blank. Deliverables:

- `output/pdf/health_assistant_report/Health_Assistant_Report.pdf`: 43 A4 pages.
- `output/pdf/Health_Assistant_Report_Source.zip`: 38-file editable LaTeX bundle.
- Entry point: `output/pdf/health_assistant_report/main.tex`.
- Personal fields: `metadata.tex` in the same directory; README lists all remaining
  inputs and the four screenshot filenames.

The report follows all eight sample chapters and includes preliminary pages, references,
five original system diagrams, two historical benchmark charts and four blank screenshot
slots. Primary research sources were checked. Benchmark results are labelled historical;
no clinical validation or new live benchmark is claimed. Institution/department/logo were
retained from the sample for user confirmation. The external template remains unchanged.

Verification: compilation succeeded with no unresolved references or overfull boxes;
all 43 pages were rendered and visually reviewed. Text checks found no sample-project
identity residue or content outside the page border. ZIP integrity passed.
Selected backend tests (red flags, educational cases, fallback, chunker, extraction):
**241 passed, 3 PostgreSQL-dependent cases skipped**. Frontend: **16 tests passed** and
production build passed. This updates the earlier documentation-only verification status
for this selected scope; the full backend suite and hosted deployment were not tested.
Tokenizer data needed downloading before the completed backend run.

No runtime source was changed. A temporary Docker LaTeX compiler was stopped after use.
Remaining user work: fill names/academic details/dates, review certificate and declaration,
complete optional acknowledgments/disclosure and repository URL, add real screenshots,
sign where appropriate and recompile before submission. The source bundle can be uploaded
to Overleaf using main.tex and pdfLaTeX. Sources and memory updates remain uncommitted.

## Recent committed work

Read newest Git history on each new task; this list is an index, not a complete changelog.

| Commit | Relevant work |
|---|---|
| `d35b705` | Removed accidental lock file |
| `bcf8df5`, `207f063` | Presentation cover and candidate/guide credentials |
| `9c5c815`, `36a34f8`, `bd00ab7` | Redesigned evaluation deck, SRS, TELOS feasibility and diagram polish |
| `e3146e8` | Provider authentication-error fallback support and evaluation presentation |
| `5a3c8f4` | Responsive sidebar toggle |
| `78ac3ed` | Benchmark rerun on 50-document corpus |
| `e471fe0`, `7d0ac96` | Demo coverage/refusals and documented deployment URLs |
| `ddc97d1` | Recorded ingestion of eight previously blocked CDC sources |
| `7f60f39` | Browser-save ingestion and extraction failure diagnostics |

## Existing local work at start of scan

These changes predated this task; preserve them and do not attribute them to this scan:

- Modified `.gitignore`.
- Untracked `AGENTS.md`, `GEMINI.md`, `.agents/` review-agent definitions.
- Untracked `backend/scripts/agent_monitor.py`, `backend/scripts/antigravity_control.py`.
- Untracked `STUDY_GUIDE(1).html`, `docs/project_development_lifecycle.png`, and `.svg`.

This task adds the knowledge graph and this handoff, and adds context-maintenance
instructions to the existing root instruction files. No runtime code, dependencies,
infrastructure, or user data were changed. Files are local until committed/shared.

## Verified nuances and limits

These are observations from source, not newly assigned implementation tasks:

- **Grounding enforcement:** empty retrieval structurally prevents LLM calls. Citation
  accuracy, no diagnosis, and claim-level grounding in generated text are prompt rules;
  there is no runtime output validator proving every generated claim is sourced.
  Benchmark citation matching checks title membership, not medical entailment.
- **Threshold:** 0.65 is the configured default and project requirement. Settings and
  internal retrieval arguments can override it; do not describe it as an immutable constant.
- **History:** messages are stored and displayed, but `build_messages()` sends only the
  current question and retrieved chunks. There is no prior-turn model context even within
  a session. Stored messages restore with empty citation cards, no red-flag category, and
  no restored no-context marker (`useChat.fromStored`).
- **SSE errors:** rate limiting and provider failures after stream start use `error`
  events in an HTTP 200 stream. The JSON endpoint uses HTTP 429/503. A missing/foreign
  session is an SSE `NOT_FOUND` event in the streaming path; ownership APIs use HTTP 404.
- **Persistence:** new session rows commit before the `session` event. User and assistant
  messages normally commit together at successful/fixed-response completion. Provider
  failure may leave a committed session without the uncommitted turn. The stream catches
  all session-resolution exceptions as `NOT_FOUND`; other infrastructure errors are not
  uniformly converted to SSE errors.
- **Fallback:** primary 401/403, rate limits, timeouts and eligible provider/connection
  errors can fall back. Non-transient pre-token failures need not fall back. Missing-key
  `RuntimeError` and an empty stream are not automatically equivalent to a transient error.
- **Audit:** `retrieved_chunk_ids` is a nullable UUID array without FK enforcement;
  fixed-response paths can have null provider/IDs. Replacing corpus chunks can break
  historical ID resolution. Do not claim immutable audit snapshots.
- **Health:** `/health` always returns 200; aggregate status checks DB and Redis
  reachability, while pgvector presence is a separate field. It does not validate
  LLM availability, ingestion completeness, or end-to-end readiness.
- **Safety timing:** benchmark matcher timings exclude HTTP/auth/DB overhead. Do not
  repeat a sub-millisecond detector result as full endpoint latency.

## Evidence and verification status

Reviewed application wiring, safety/retrieval/provider paths, persistence, frontend
state/protocol/rendering, test structure, dependency/deployment configuration, corpus
metadata/policy, project documentation and recent Git history. Inventoried supporting
scripts and deliverables. Did not inspect secrets, ingest licensed raw documents,
render presentation binaries, or contact deployed services.

Existing `docs/BENCHMARKS.md` reports a run dated **2026-09-03**: store of 50 documents /
168 chunks, 27/30 in-corpus hits, 12/12 red flags, and 27 generated answers. Those are
historical recorded results, not measurements made on 2026-10-29; Git commit dates and
the report's embedded date are distinct. Current database contents were not queried.

Application tests were not run for this documentation-only change. Do not inherit
the old root note's “283 tests” as a freshly verified passing result. Check commands:

```bash
# From backend/ with its environment active; excludes external provider calls
pytest tests/ -m "not live"

# From frontend/
npm test -- --run
npm run build
npm run lint
```

Documentation checks on 2026-10-29 passed: relative Markdown links, explicit repository
paths, balanced code fences, and `git diff --check` for tracked changes. The manifest's
`sources` array was parsed and confirmed to contain 50 entries.

DB/Redis integration tests may skip without infrastructure, and retrieval tests need
ingested chunks. Do not start a benchmark or ingestion merely to refresh project memory:
they can call paid/quota-limited services or write to the configured database.

## Keeping this memory current

At the start of a future task:

1. Read root `AGENTS.md`, this file, and the graph.
2. Run `git status --short`, `git log -8 --oneline`, and `git diff --stat`.
3. Compare committed changes with `git diff d35b705..HEAD --stat` (replace the baseline
   with the last reviewed commit after a future refresh). Include staged changes via
   `git diff --cached --stat`; inspect relevant untracked files too.
4. If history was rewritten or the baseline is unavailable, use current source and
   recent history to re-establish the affected sections; do not assume nothing changed.
5. Verify task-relevant details against source. Avoid rescanning unrelated architecture.

Before finishing substantive work, update this file with the date, inspected commit,
actual changes, decisions, checks/results/skips, outstanding work, and known limitations.
Update affected graph nodes/edges when architecture or contracts change. Keep pending
work separate from completed work and record uncommitted changes explicitly. Never
copy secrets, JWTs, personal health messages, or transcript dumps into these files.

There is no background watcher: freshness depends on future agents following these
instructions and on checking Git changes at startup. New chats need a tool that loads
the repository instructions. Keeping these files in version control makes the context
available across clones and machines; no commit was created by this task.
