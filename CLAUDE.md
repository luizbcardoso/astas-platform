# CLAUDE.md

Context for the ASTAS Platform. Read in this order: `README.md`, `docs/01_requirements.md`, `docs/02_architecture.md`, `docs/03_method.md`, `docs/04_interface.md`, `docs/05_backlog.md` and `docs/decisions.md`. Read when the task needs it: `docs/questionnaire.md`, `docs/guides/` (tested, with reference code), `docs/notes/` and `config/`.

## Current phase

**Exploration and refinement.** Models and topics may change; nothing is frozen. Phases and gates are in `docs/05_backlog.md`.

**Next step:** E2-01, after the plan is approved. Each stage starts with a short plan approved by Luiz.

## Earlier repositories (read-only)

`/home/lb/astas-minimal`, `/home/lb/astas-topicmodel` and `/home/lb/astas-interface`. Never change them. Their code is the base; here it is adapted and improved, and each improvement is recorded in `docs/decisions.md`. The NMF K=10 of Paper 2 is the baseline and must be reproduced.

## Language

- Code, identifiers, comments, tests, commit messages and documentation: **English**.
- Dashboard, admin and reports: **Portuguese by default**, with a switch to English. Every UI string lives in the translation files (`pt-BR.json`, `en.json`).
- The questionnaire (Google Forms) is in Portuguese; its exact texts are in `docs/questionnaire.md` and `config/questionnaire.yaml`.
- Always answer Luiz in Portuguese (plans, questions, summaries), even when his prompt is in English. Keep IDs, paths, commands and quoted Portuguese UI strings exactly as in the docs.

## Rules

- The dashboard reads only the published version. No model, embedding or LLM runs at visit time.
- The public part has no login, no tracking cookies and no access log: the uvicorn and web-server access logs are off on public routes. The action log (NFR12) covers jobs and admin actions.
- The questionnaire CSV is read in memory on the admin page, never stored in the database or on disk, and never sent to external APIs or LLMs.
- PostgreSQL (with pgvector) is the only database. No DuckDB, except in the one-off E2-13 script that exports fixtures from `astas-interface` (read-only), outside the application code.
- Use FUSE UI components as the library ships them (https://fuseui.overclk.tech/llms.txt). No React. What FUSE lacks is not imitated: compose its components or use an established library, such as Cytoscape.js for the network (D54). `add` copies component code into the project: do not edit it; adjust through tokens and props, and record any exception in `docs/decisions.md`.
- Check versions and APIs in the official documentation before use. Do not invent functions, components or references.
- Every technical claim in `docs/` links its source. Checked versions go in `docs/references.md`.
- Secrets only in `.env`.
- Mock data (e.g. test questionnaire answers) and the code that generates it never enter git: create it outside the repository, use it, delete it. Small hand-written test fixtures in `tests/` are part of the tests and do enter git (D80).
- Server deployment is out of scope (D73).

## Code

- Simple, readable, easy to maintain. No obvious comments.
- Log every relevant action (action, metric, time) as one JSON line per event on stdout (`action`, `metric`, `seconds`); jobs also write their own log.

## Way of working

- Plan before implementing and wait for approval.
- Small steps, one commit per step (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`), no push. CI runs locally (`make ci`: lint, tests, build, diagrams); the GitHub workflow mirrors it for when Luiz pushes.
- A task is done only with the evidence in `docs/05_backlog.md`: tests, numbers or screenshots.
- Record in `docs/` what worked **and what failed**, with versions and numbers: decisions in `docs/decisions.md`, checked sources in `docs/references.md`, each stage's closing in `docs/stageN.md`, experiment details in `docs/experiments/`.
- Screens checked at 360, 768 and 1280 px, light and dark, PT and EN. Nothing depends on hover.
