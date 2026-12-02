# 05 Backlog

## Phases

| Phase | What happens |
|---|---|
| **1. Exploration and refinement (current)** | Build the platform and test the methods; topics may change |
| 2. Pilot | Luiz and the supervisor use the dashboard and the form; feedback goes to Claude for the final version |
| 3. Freeze | After the pilot and the CEP approval: final form and frozen version (T01…Tn fixed) |
| 4. Collection | Link sent; the version does not change until the end |
| 5. Analysis | Questionnaire report, cross-check with the metrics, writing |

Every task is done only with its evidence. Each stage ends with a gate and a `docs/stageN.md` recording versions, numbers, what worked and what failed. (L) marks tasks that depend on Luiz.

## Stage 0–1. Planning: done

Requirements, architecture, method, interface, decisions and references; Docling on Docker tested (`guides/docling_docker.md`); PDF extraction tested on the 244 works with the version rule (`guides/pdf_extraction/`); questionnaire and codebook (`questionnaire.md`, `config/questionnaire.yaml`); SDG model, names, colours and validation (`notes/sdg.md`, `config/sdgs.yaml`). Seed data in `data/seed/`.

**Gate:** plan approved by Luiz. (L)

## Stage 2. Infrastructure

| ID | Task | Evidence |
|---|---|---|
| E2-01 | Layout `api/`, `worker/`, `web/`, `tests/`, `.gitignore` | clean `git status` |
| E2-02 | Compose: `db` (pgvector), `api`, `web`, `worker` (profiles `gpu`, `cpu`), healthchecks, `extra_hosts`; exact versions pinned, including the `pgvector/pgvector`, `nginx` and `python:3.12-slim` tags and the PyTorch `+cu130` wheel (D79, D81) | all services healthy; `nvidia-smi` in the worker; worker reaches Ollama; versions in `stage2.md` |
| E2-03 | Configuration validated from `.env` | a missing variable gives a readable error |
| E2-04 | Migrations for `work` and `pub` (`02_architecture.md`), `vector` and `unaccent` in the first one | `upgrade` and `downgrade` clean; tables checked by tests |
| E2-05 | Shared JSON-lines logger | test |
| E2-06 | PostgreSQL job queue (`SKIP LOCKED`, heartbeat, cancellation), also from the CLI (FR-A13) | two workers never take the same job; a stalled job returns to the queue; a sample job goes queued → done |
| E2-07 | First-visit setup with the one-time code, login, DB session, password change (FR-A01, D55) | tests: setup only without users and with the right code, short password refused, wrong password, lock after 10 errors, expiry, password and e-mail change, 401 without session |
| E2-08 | Public routes (FR-D01) | tests: list, program, 404 |
| E2-09 | The agent installs FUSE and chooses components (D68); theme, `config/palette.yaml` validated, i18n (PT default, EN), base layout with navigation accessibility (`04_interface.md`) | E2-10 screenshots without errors, approved by Luiz |
| E2-10 | Automatic screenshot test (Playwright), including 240 px | fails on console errors and horizontal overflow |
| E2-11 | Mermaid diagram validation | no errors |
| E2-12 | Local CI (`make ci`: lint, tests, build, diagrams) and an equivalent GitHub workflow | `make ci` passes |
| E2-13 | Navigable prototype: the 4 sections, topic and work pages, with Paper 2 data exported once to JSON in `data/fixtures/` by a one-off script in `scripts/` (outside the application code), loaded into `pub` and read through the E2-08 API; decide whether the work network stays | navigation reviewed on phone and desktop; adjustments recorded |

**Gate:** everything starts with `docker compose --profile gpu up -d`; prototype approved. (L)

## Stage 3. Data

| ID | Task | Evidence |
|---|---|---|
| E3-01 | Survey the `astas-minimal` rules and what to improve | summary in `stage3.md` |
| E3-02 | Confirm program acronyms, descriptions, dates and the edital's training areas, with sources | `config/programs.yaml` and `config/training_areas.yaml` with sources |
| E3-03 | Full and incremental OAI-PMH harvest (FR-A03) | 1116 records = `completeListSize`; an incremental run right after finds nothing new |
| E3-04 | Per-collection check against the web page | differences explained |
| E3-05 | Audited cleaning (FR-A04) | Paper 1 counts or difference explained |
| E3-06 | Researchers: merge and review | 1915 people or difference explained |
| E3-07 | Deduplication | 31 pairs (23 in PPGNano); similarity 0.80–0.97 |
| E3-08 | Year from the cover; program × collection | 10 of 12 in PPGNano; disagreements in review |
| E3-09 | Load and files in `media/`, MD5 sync (D58) | 1085 works, 244 in PPGNano |
| E3-10 | Admin screens: Programas, Coleta, Limpeza e revisão | end-to-end test |

**Gate:** 1085 works, 244 in PPGNano, or the difference explained.

## Stage 4. Corpus

| ID | Task | Evidence |
|---|---|---|
| E4-01 | Port the version choice (D71) into the load, with the reason in the database and review cases in the admin | `guides/pdf_extraction/versions.md` reproduced; 12 partial-only works flagged |
| E4-02 | Port the layered extraction and section cutting (`guides/pdf_extraction/`, including its porting notes), with tests per catalogue group | tests per group; introduction in 244 and conclusion in 243 of 244 |
| E4-03 | 30 works checked by eye (start and end of each section), stratified by catalogue group | sample approved (L) |
| E4-04 | Tokens per section with the Qwen3 tokenizer; confirm the context fits strategy S1 | token distribution |
| E4-05 | Whole corpus; OCR (PaddleOCR-VL-1.6, licence checked) only if a context page needs it; Docling only for tables if needed | introduction and conclusion in ≥ 242 of 244 |
| E4-06 | English abstract: metadata, else PDF, else AI translation flagged as AI. Metadata and PDF sources here; AI translations only **after** LLM calibration (E5-04a), in stage 5 | count per source; all AI translations, up to 20, read by Luiz |
| E4-07 | Embeddings in pgvector for the texts available now; input A is completed after the AI translations (stage 5) | nearest-neighbour test on a known work |
| E4-08 | Admin screen Textos | end-to-end test |

**Gate:** sections for all works; English abstracts from metadata or PDF, with sources recorded (AI translations come in stage 5).

## Stage 5. Model

| ID | Task | Evidence |
|---|---|---|
| E5-01 | Reproduce Paper 2's NMF K=10 on Paper 2's own input texts | AMI ≥ 0.95 against Paper 2's assignments, or difference explained |
| E5-02 | Metrics with tests (FR-A11) | Paper 2 values reproduced |
| E5-03 | Candidate grid | runs stored |
| E5-04a | LLM settings C1, C2, C3 on the calibration sample | table: valid JSON, evidence, agreement, stability, time |
| E5-04b | Context strategies S1–S5 on the same sample | table: evidence, fields, agreement with S5, time, memory; RAG kept or dropped with the reason |
| E5-04c | LLM profile (input C) on the corpus, compared with A and B | metrics and AMI table |
| E5-05 | Selection rule and independent checks | documented ranking |
| E5-06 | Default model and its admin configuration | reproducible default run |
| E5-07 | Admin screens Modelagem and Rótulos (the latter filled in stage 6); similar works and 2D projection per run (FR-A18) | end-to-end test |

**Order:** E5-01 → E5-02 → E5-04a → E4-06 AI translations and input-A embeddings → E5-03 → E5-04b → E5-04c → E5-05 → E5-06 → E5-07. The grid needs English abstracts for all works.

**Gate:** default model chosen by internal criteria only, numbers recorded.

## Stage 6. Labels and facets

| ID | Task | Evidence |
|---|---|---|
| E6-01 | PT and EN labels, editable, codes ordered by size | labels approved by Luiz, recorded in `stage6.md` (L) |
| E6-02 | Reassignment from labels with 2 models | accuracy and kappa against Paper 2 |
| E6-03 | Facets with evidence and agreement | kappa; 30-work sample checked |

**Gate:** labels approved by Luiz; reassignment and facet kappa recorded in `stage6.md`.

## Stage 7. OpenAlex and SDGs

| ID | Task | Evidence |
|---|---|---|
| E7-01 | OpenAlex taxonomy loaded | counts equal to the API |
| E7-02 | Local classifier in 8 bits inside the container (in Paper 2 it ran outside), API as fallback | ≥ 95% agreement with Paper 2 on the primary topic |
| E7-03 | Cross-tab at the 4 levels | tables and figure |
| E7-04 | Yearly world and Brazil series | 3 counts checked by hand |
| E7-05 | Trend and absence with sensitivity | `notes/openalex_absence.md` with the run's numbers |
| E7-06 | Sources on OpenAlex coverage by language and document type | references checked |
| E7-07 | SDGs (FR-A17): install `openalex-sdgs`, reproduce the published scores (`--check`) | equal to the published ones |
| E7-08 | SDGs of the 244 works in 3 runs, mean; consistency, coverage, diversity (`notes/sdg.md`) | metrics table |
| E7-09 | SDGs: 30 works judged by a local LLM with OpenAlex's rubric | precision, recall, F1, kappa next to the published numbers |
| E7-10 | Admin screen OpenAlex e ODS | end-to-end test |

**Gate:** classifier agreement, cross-tabs, series and SDG metrics recorded in `stage7.md`.

## Stage 8. Related literature

| ID | Task | Evidence |
|---|---|---|
| E8-01 | Good-practice sources | references checked |
| E8-02 | Cached candidates | count per topic |
| E8-03 | Scoring and reason | test with a known case |
| E8-04 | Evaluation against the baselines | precision@10 |

**Gate:** precision@10 against the baselines recorded, including what failed.

## Stage 9. Reports and publication

| ID | Task | Evidence |
|---|---|---|
| E9-01 | Report per run and program (FR-A12), PT default, EN | PPGNano report printed to PDF |
| E9-02 | Publish, unpublish, roll back, freeze (FR-A15) with `pub.active_snapshot` | tests, including the edit lock on a frozen version |
| E9-03 | Admin screens Relatórios, Publicação and Jobs | end-to-end test |

**Gate:** PPGNano report approved by Luiz; a version published, unpublished and rolled back in tests.

## Stage 10. Dashboard

| ID | Task | Evidence |
|---|---|---|
| E10-01 | Início (FR-D02) | E2-10 screenshots approved by Luiz |
| E10-02 | Tópicos and topic page (FR-D03, FR-D04), with the questionnaire invite | E2-10 screenshots approved by Luiz |
| E10-03 | Map and matrix (FR-D05) | choosing a topic highlights points and lists works; cards on phones |
| E10-04 | Search on Início, Tópicos and Trabalhos, with the per-topic summary (FR-D06) | "nanopartícula" and "nanoparticula" give the same result; an English term matches `title_en`/`abstract_en`; a phrase with stop words gives partial matches |
| E10-05 | Trabalho, Como foi feito and the invites (FR-D07–D09) | E2-10 screenshots approved by Luiz |
| E10-06 | AI badges, validated palette, animation, 240 px | screenshots |
| E10-07 | Load with k6 on the local machine | p95 < 1 s with 160 users |
| E10-08 | SDG tags on the work, distribution per topic, Início card, search filter (FR-D11) | screenshots with tag contrast checked |
| E10-09 | Mundo (FR-A10 on screen) | screenshots; coverage notice visible |

**Gate:** the published dashboard passes screenshots and load. The public server is out of scope; Luiz sets it up (D73).

## Stage 11. Questionnaire

| ID | Task | Evidence |
|---|---|---|
| E11-01 | Build the form in Google Forms from `questionnaire.md`, kept closed (L) | form built |
| E11-02 | Admin questionnaire page (FR-A16): CSV through the codebook, charts, report, print to PDF, PT default and EN | tests with a CSV of known values |
| E11-03 | Test: Luiz and the supervisor answer; the agent adds random answers in a temporary file outside the repository, prints the report and deletes the file (D60) | report PDF reviewed by Luiz (L) |
| E11-04 | Adjust questions and page from the test | `questionnaire.md` and `config/questionnaire.yaml` updated |
| E11-05 | After CEP approval: freeze the version, T01…Tn in the form, approved TCLE, link in the admin (L) | `frozen_at` set; same codes in form and dashboard |
| E11-06 | Real CSV at the end of collection, read on the page | same result as a hand-checked sample |

**Gate before sending the link:** CEP approval **and** a frozen version online. If the approval comes first, the form waits.

## Stage 12. Public repository

| ID | Task | Evidence |
|---|---|---|
| E12-01 | README with a from-scratch tutorial | followed in a clean folder |
| E12-02 | CONTRIBUTING and licence (MIT) | files present |

**Gate:** the tutorial followed from scratch in a clean folder.

## Outside the code

- ASTAS logo by a designer, replacing the placeholder files with the same names (L).
- CEP approval (L).
