# Decisions

Active decisions, with what came before and why. Superseded decisions are listed at the end with their replacement; their IDs are kept because other files and commits cite them.

## Active

| # | Date | Decision | Before | Reason |
|---|---|---|---|---|
| D01 | 2026-11-29 | One new project joining harvest, topics and interface | Three separate repositories | One platform generating dashboards for several programs; the old repositories stay as the papers' record |
| D02 | 2026-11-29 | Vue 3 with FUSE UI on the web, FastAPI for the API | Dash imitating FUSE | FUSE is built for Vue; a Python backend reuses the pipelines |
| D03 | 2026-11-29 | PostgreSQL | DuckDB | Login, job queue and versions need concurrent writes |
| D05 | 2026-11-29 | Paper 2's NMF K=10 is the baseline and is reproduced | Frozen model, no new studies | Comparability with the published paper |
| D07 | 2026-11-29 | OpenAlex classifier on the GPU, API as fallback | Both routes in Paper 2 | Call volume and cost |
| D08 | 2026-11-29 | The platform replaces `astas-interface` at astas.overclk.tech; Luiz deploys it (D73) | `astas-interface` online | One interface for the questionnaire |
| D09 | 2026-11-29 | Fixed dictionary of the 5 UFN programs | Program as a free parameter | Only 5 collections, rarely changing |
| D10 | 2026-11-29 | The TEDE collection defines the program; former names are display only | Name as in the record | The same program changed names over time |
| D11 | 2026-11-29 | Two views: admin and dashboard | Requirements by layer | Separates who generates from who reads |
| D12 | 2026-11-29 | OpenAlex never enters generation or model choice, only comparison | OpenAlex reference corpus in Paper 2 coherence | Otherwise both would agree by construction |
| D13 | 2026-11-29 | The default model is chosen here, starting from Paper 2's candidates | NMF K=10 only | Paper 2 left improvements as future work |
| D18 | 2026-11-29 | Pilot by the research team before CEP approval | Pilot with outsiders | Test without collecting participant data |
| D19 | 2026-11-29 | Earlier code is adapted and improved, not copied | Port | Final version; each improvement recorded |
| D21 | 2026-11-30 | Three language layers; AI translations flagged and made at generation; `?lang=` switch | — | Separates author text from AI text |
| D23 | 2026-11-30 | Admin at `/admin`, dashboard at `/dashboard/{slug}`, fixed slugs | Secret admin path (D04) | A secret path protects no more than login and confused users |
| D24 | 2026-11-30 | Data model: `User` for the admin only; separate `Researcher`; role on `Authorship`; up to 3 OpenAlex topics per work; topics bound to a run; OpenAlex hierarchy in one table | Tables per level | Fewer tables, usual names, same query power |
| D26 | 2026-11-30 | No researcher page; names appear on the work with a TEDE link | One page per person | Simplicity and focus on topics |
| D27 | 2026-11-30 | PostgreSQL as the only store (pgvector, cache table); `media/` for files; CSV only for export | Parquet and npy files (D25) | One place for the data |
| D28 | 2026-11-30 | Committee as text only | Committee as person (Paper 1) | It neither builds the work nor the self-assessment |
| D29 | 2026-11-30 | Keywords as lists, not grouped | Own table | Topics already play that role |
| D31 | 2026-11-30 | Phases: exploration → pilot → freeze → collection → analysis | Fixed collection date | CEP approval pending |
| D33 | 2026-11-30 | MIT licence for code and docs | Undefined | Permissive, same as FUSE UI; TEDE data is not in the repository |
| D34 | 2026-11-30 | All 5 programs can go through the pipeline and get a dashboard; the 4 not validated show a neutral notice. Only PPGNano has full verification and questionnaire | Undefined | Shows generality without claiming validity where it was not measured |
| D35 | 2026-11-30 | Trend periods: PPGNano 2008–2014, 2015–2020, 2021–2026; other programs three equal periods from the first year | Undefined | Comparability with Paper 2 |
| D36 | 2026-11-30 | Three modeling inputs: A (EN metadata), B (PT full text), C (LLM aspect profile with literal evidence) | One main input | Tests LLM-mediated text against two baselines; literature favours aspect rewriting over generic summaries |
| D37 | 2026-11-30 | Direct Ollama calls with validated JSON and pgvector; no LangChain, no ChromaDB (retrieval is tested as a strategy in D53) | LangChain with ChromaDB | Fewer layers; pgvector is already there |
| D38 | 2026-11-30 | The harvest covers the whole TEDE incrementally; the other 4 programs are available but outside the dissertation (with D34) | Undefined | PPGNano is the case study; the rest reuses the code |
| D39 | 2026-11-30 | Admin account created on the first-visit setup screen; Argon2id; 7-day server session; 15-min lock after 10 errors | Admin in `.env` (D30) | Industry standard with established libraries |
| D40 | 2026-11-30 | `uv` with a lockfile for Python | pip with requirements | Exact reproducibility |
| D41 | 2026-11-30 | Model chosen by internal criteria only; OpenAlex, trend and questionnaire are external validation | Choosing by OpenAlex agreement | Avoids circularity |
| D42 | 2026-11-30 | Every embedding from any method is stored in pgvector | Main models only | One place, reuse across methods |
| D43 | 2026-11-30 | Local LLM primary; an external API (OpenAI-compatible, e.g. GLM, or Gemini) only if the local one fails a 20-work calibration with criteria fixed in advance | Choice by preference | Keeps local (cheaper, reproducible, private) only if reliable |
| D46 | 2026-11-30 | Mobile bottom bar with the 4 sections built from FUSE Buttons | Navbar and Sheet (D22) | Worked well in `astas-interface`; composing components is normal use |
| D47 | 2026-11-30 | Navigable prototype in stage 2 with Paper 2 data exported once to JSON (`data/fixtures/`, out of git), read-only from `astas-interface` | Interface only in stage 10 | Validates navigation early |
| D48 | 2026-11-30 | Logos in two versions per theme (`-on-light`, `-on-dark`); originals as received, derived files only swap colours | One file per logo | PPGNano's logo is white and UFN's dark blue; each vanishes in one theme |
| D49 | 2026-11-30 | Animation only with FUSE presets; no animated counting; non-square matrices as Table; chart values written outside tooltips | Assumed features | It is what the FUSE docs offer |
| D50 | 2026-11-30 | Name: AI-Driven Scientific Trend Analysis System | "… Scientometrics Trend …" | "Scientometrics" does not describe the system and clashes with "Trend Analysis" |
| D51 | 2026-11-30 | Placeholder ASTAS logo (own network mark plus text) until a hired designer delivers | Text only | Stock network icons require licence or attribution |
| D53 | 2026-11-30 | LLM context and configuration decided by experiment: strategies S1–S5 (including retrieval) and Qwen3 settings C1–C3 | Fixed 16K, no RAG (D44) | Models use the middle of long contexts poorly; Qwen's and Ollama's temperature advice conflict |
| D54 | 2026-11-30 | Libraries: FUSE first, no React; established libraries for gaps (Cytoscape.js for the network, own Vue component); no 3D | Candidate graph library (D45) | No imitation; 3D adds nothing and weighs on phones |
| D55 | 2026-11-30 | DB sessions: random token (`secrets`) in a `__Host-` `HttpOnly` `Secure` `SameSite=Strict` cookie, only its SHA-256 stored; argon2-cffi; lock counted in the DB; no auth framework, no JWT | Session library to choose | OWASP pattern for a single-admin panel: little code, revocable |
| D56 | 2026-11-30 | SDGs per work by the open OpenAlex classifier, run locally, as a functional requirement | SDGs as a bonus | Open (MIT/CC0) and small; links works and topics to the 2030 Agenda |
| D57 | 2026-11-30 | GPU: one job at a time; Ollama unloaded before each GPU job; topic classifier in 8 bits (8.3 GB) | No rule | Classifier and Qwen3-14B together exceed 16 GB |
| D58 | 2026-11-30 | PDFs synced by TEDE's MD5: missing → download; different → overwrite; equal → keep; runs when cleaning is redone | Checksum as record only | Avoids re-downloads and fixes replaced files |
| D60 | 2026-11-30 | The questionnaire report is tested with mock answers generated on the spot and deleted; neither data nor generator enter git | Versioned synthetic CSV | See the report before collection without polluting the repository. During the test, a temporary CSV with the mock rows and the team's own pilot answers (D18) may exist outside the repository; it is deleted after the report is printed |
| D63 | 2026-12-01 | Only the 17 SDGs the model predicts: Ipea names in PT, OpenAlex names in EN; Brazil's SDG 18 not predicted | UN names in PT | Ipea is the Brazilian reference |
| D64 | 2026-12-01 | Questionnaire only validates topics: role, training area, a known topic or "no defined area", 5-point statements as separate multiple-choice questions with "não sei" apart, 2 SDG statements, one comment | Blocks A–E with SUS and block F (D62) | Fewer questions, better participation, simple CSV |
| D65 | 2026-12-01 | SDGs together with the OpenAlex classification, tested like the other algorithms (consistency, coverage, diversity, LLM agreement); coloured text tags without icons; no comparison with works outside the program | Separate stage with human judges and icons (D61) | SDGs are an add-on; keep it simple |
| D66 | 2026-12-01 | Answers exported through the official Forms CSV download after closing, read through a codebook (question text → item; label → 1–5) | Reading by column position; Forms API | Documented by Google, no credentials, robust to column order |
| D67 | 2026-12-01 | Final address astas.overclk.tech (server and domain run by Luiz, an Overclock co-founder); collection on this platform's dashboard; separate multiple-choice questions instead of a grid | Collection on `astas-interface`; grid | One platform; a wide grid scrolls sideways on phones |
| D68 | 2026-12-01 | The agent installs FUSE and chooses components in E2-09; the docs' component list is a suggestion | Fixing the list now | Component code is visible only after install |
| D69 | 2026-12-01 | Docling tested on Docker with the GPU (`python:3.12-slim`, torch 2.14.1+cu130 before docling 2.155.0): 5.6 vs 1.1 pages/s on CPU | Untested | Real test on 185 PPGNano pages; it also showed unreliable headings |
| D70 | 2026-12-01 | Layered extraction (PyMuPDF, pypdf, OCR only where missing); sections from outline, table of contents and heading patterns; OCR ready with PaddleOCR-VL-1.6 (GLM-OCR alternative); Docling only for tables | Docling as default (D52) | On 244 works: introduction 244, conclusion 243, 0.65 s/work on CPU; no context page needs OCR; Docling misread headings and is ~30× slower |
| D71 | 2026-12-01 | Final version before extraction: skip embargoed files; drop partials by name (`parcial`, `incomplet`, `_vp`); among several full files keep the most complete; use a partial only if nothing else exists (`partial_only`, empty sections `omitted`) | First file of the record | 47 records with more than one PDF (38 with all files readable, 9 with the full one embargoed), 3 with only a partial (`guides/pdf_extraction/versions.md`) |
| D73 | 2026-12-01 | Public server and deployment out of scope; Luiz sets them up. The code only guarantees that the dashboard reads the published version | VPS rules (D59, D72) | Not the research focus; Luiz runs the server |
| D74 | 2026-12-01 | Admin questionnaire page: CSV read in memory, never stored, through the codebook; charts and a simple report; PDF through the browser's print | Storing answers; server-side PDF | Minimum for the qualitative evaluation; questions change in YAML only |
| D75 | 2026-12-01 | Engineering and usability review: concrete statements, "Não sei avaliar / não vi", dashboard link before consent; invite "Avaliar os tópicos"; topic colours by large area with the code written; dashboard SDGs only ≥ 0.5; training areas grouped into 5 in reports; data model with PDF versions, sections, similar works and projection | Questionnaire and screens of D63/D64 | Findings of the two reviewers; invite, colours, SDG threshold and G3 decided by Luiz |
| D76 | 2026-12-01 | Questionnaire of about 5 minutes: only choice questions with branching, one optional text field at the end. English abstract: metadata, else PDF, else flagged AI translation. Admin setup code generated in the log if `.env` has none | 10 minutes and two text fields (D75) | Long forms and text fields drive people away |
| D77 | 2026-12-01 | Code, comments, tests and documentation in English; dashboard, admin and reports in Portuguese by default with English available. Documentation slimmed: open items became backlog tasks or decisions; flow and environment merged into backlog and architecture | Portuguese docs with a pending-items file (D32) | One language for the code base; nothing left ambiguous |
| D78 | 2026-12-02 | `pub` tables come from the same column mixins as `work` ([declarative mixins](https://docs.sqlalchemy.org/en/20/orm/declarative_mixins.html)), as separate classes with `snapshot_id` and a composite key `(snapshot_id, id)`; only the tables the dashboard reads go to `pub`; `pub.active_snapshot` is the only source of what is live | Same classes for both schemas through `schema_translate_map` | `pub` rows carry `snapshot_id` and the same id repeats across snapshots, so one class cannot serve both |
| D79 | 2026-12-02 | Worker image `python:3.12-slim`; the `gpu` profile adds PyTorch from the [CUDA 13.0 index](https://download.pytorch.org/whl/cu130), the `cpu` profile the same base without CUDA; each stage adds its own dependencies | Pinned `nvidia/cuda` base with everything installed in stage 2 | The wheels carry the CUDA libraries (D69, `guides/docling_docker.md`); versions pinned only when a stage needs them |
| D80 | 2026-12-02 | Small hand-written test fixtures (a few records, no generator) live in `tests/` and enter git; CI and Playwright on GitHub run on them. The mock-data rule covers demonstration data and Paper 2 data, which stay local | Rule read as covering every test file | Tests and the GitHub workflow need data; hand-written fixtures are part of the test, not mock data |
| D81 | 2026-12-02 | The `web` service is the [official nginx image](https://hub.docker.com/_/nginx) serving the Vite build, with SPA fallback, `/api` proxied to `api` and [`access_log off`](https://nginx.org/en/docs/http/ngx_http_log_module.html#access_log) on public routes; the Vite dev server only outside Compose. The generated admin setup code is stored as a SHA-256 in `setting`, so restarts and several API processes share it | Web server undefined; code only in memory | Public routes without access log (NFR08); one setup code per installation |
| D82 | 2026-12-02 | FUSE 0.8.0 installed by its CLI; components used as shipped (`fuse-ui diff`: everything up to date): Button, Sheet, Navbar, Sidebar, Container, Error Page, Card, Alert, Skeleton, `useColorMode`, `useMediaQuery` (plus Collapsible, Container, Scroll Area, Tooltip and Background Pattern pulled in by them). Navigation by width: bottom bar of Buttons below 768 px (D46), Navbar from 768 px (its links fold into its own menu below 1280 px, as FUSE ships it), Sidebar from 1280 px. Phone targets reach 44 px through the `class` prop; FUSE's own strings follow the language through a reactive `createFuseLocale`; the Error Page heading gets `tabindex="-1"` at runtime for focus. App Shell was tried and dropped: Sidebar and Navbar composed directly fit the three layouts with less code | Component list as a suggestion (D68) | Only what the base layout uses; nothing imitated or edited |
| D83 | 2026-12-02 | Area colours (`config/palette.yaml`) are FUSE primitives chosen by exhaustive search for the largest smallest CIEDE2000 difference under normal vision, protanopia, deuteranopia and tritanopia ([Machado et al., 2009](https://doi.org/10.1109/TVCG.2009.113), via [culori](https://culorijs.org/api/)), with 3:1 against page and card ([WCAG 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)) in both themes; checked by a test | Hues picked by eye | The first pick (blue, green, purple, orange) had ΔE 2.9 between blue and purple under deuteranopia |
| D84 | 2026-12-02 | Versions: the newest release at least 14 days old, except where FUSE's registry sets a newer floor (reka-ui 2.12.0, @lucide/vue 1.85.0, tailwind-merge 3.7.3); TypeScript 6.0.3, not 7, because typescript-eslint 8.73 supports `<6.1.0` | Latest of everything | A fresh release has had no time to be fixed or yanked; the linter's peer range decides TypeScript |
| D85 | 2026-12-02 | `make ci` = Ruff, mypy, pytest-cov (floor 90%), pip-audit, ESLint, vue-tsc, Vitest, Playwright with axe-core, npm audit, mermaid-cli, gitleaks (history) and hadolint, every tool from a pinned image or lockfile; the GitHub workflow only calls `make ci`; a plain git hook (`core.hooksPath`) runs Ruff and gitleaks on staged changes through their images | pre-commit framework; CI defined twice | One definition of the checks; the hook needs only Docker, which the project already requires |
| D86 | 2026-12-02 | Footer in one row: "Desenvolvido por" + Overclock logo on one side, program and UFN logos on the other, all smaller (16 and 28 px tall) and grey (`grayscale(1)`, 70% opacity); composed with FUSE Container, Site Footer dropped | NFR13 credit "Desenvolvido por Luiz Batista Cardoso · design com FUSE UI, da Overclock" under a stacked logo block | Decided by Luiz on the prototype: less contrast and less weight at the end of every page. Logos are exempt from contrast minimums ([WCAG 1.4.3, logotypes](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)) |
| D87 | 2026-12-02 | Início opens with the program name and text; the program's vertical mark sits at the right as a watermark (grey, 12% opacity, 10% in dark), behind the text, `clamp(8rem, 22vw, 15rem)` tall, inside the page flow so it scrolls away; it enters with FUSE `animate-focus` and the text with `animate-slide-up` (300 ms, 75–150 ms stagger), all ending at once under reduced motion. The UFN logo leaves the top. `config/programs.yaml` gains `vertical_on_light`/`vertical_on_dark` | Program and UFN logos above the name | Decided by Luiz on the prototype: the name comes first, the mark stays as identity without competing with it |
| D88 | 2026-12-02 | Início: the program's vertical mark at the left of the name, in its own colours (blue on light; white at 90% opacity on dark, close to the text), `clamp(4rem, 14vw, 7rem)` tall, same FUSE entrances as D87. Footer: Overclock credit on one side and only the UFN logo on the other (the program logo is already on Início and in the header), held on one row at every width from 240 px with sizes that follow the screen | D87 watermark; footer wrapping to two lines on phones | Decided by Luiz on the prototype: the watermark was too faint to read as identity, and the program logo in the footer was redundant |

## Superseded

| # | Was | Replaced by |
|---|---|---|
| D04 | Admin on a secret path | D23 |
| D06 | Qwen3 14B with Gemini Flash as fallback | D43 |
| D14 | Questionnaire with "nenhum representa" | D64 |
| D15 | Data out of git; VPS receives only the published version | D27, D73 |
| D16 | Only FUSE components; missing things dropped | D45, D54 |
| D17 | Qualitative panel with an LLM draft | D74 |
| D20 | Extractor chosen by testing six tools | D70 |
| D87 | Program mark on Início as a watermark | D88 |
| D22 | Navbar and Sheet on phones | D46 |
| D25 | Parquet and npy artifacts | D27 |
| D30 | Admin created from `.env` | D39 |
| D32 | Documentation reduced to eight files | D77 |
| D44 | Fixed 16K context, no RAG | D53 |
| D45 | Graph library candidate | D54 |
| D52 | Docling on GPU as default extractor | D70 |
| D59 | VPS with an optional API worker | D73 |
| D61 | SDG stage with human judges and UN icons | D65 |
| D62 | Questionnaire block F per work | D64 |
| D72 | Deploy before collection, `pg_dump` of the frozen version | D73 |
