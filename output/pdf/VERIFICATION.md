# Report verification

Last verified on 29 November 2026.

- Compiled with pdfLaTeX (TeX Live 2026): 50 A4 pages (including five application screenshots and six TikZ diagrams), no undefined references or
  citations, no overfull boxes.
- Cover, certificate, declaration and acknowledgment follow the department sample report.
- Backend test suite (`pytest tests/ -m "not live"`): 275 passed, 7 skipped, 0 failed.
  The 7 skipped tests are retriever tests that need an ingested corpus; the local
  database was empty.
- Frontend Vitest suite: 16 passed. Frontend production build: passed.
- Benchmark figures are from the recorded run of 3 September 2026 (`docs/BENCHMARKS.md`);
  the benchmark was not re-run.
- Corpus: 50 documents in the manifest and `data/raw/`; no sources were added after the
  original report.
- Remaining blanks: project start date, submission date and signatures (end date: 1st of December 2026).
