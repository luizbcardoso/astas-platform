# 01 Requirements

Two views: the **admin** generates and publishes; the **dashboard** shows the published version. Requirements are identified and verifiable ([ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html)); the evidence for each task is in `05_backlog.md`.

## Admin (`/admin`)

| ID | Requirement | Description |
|---|---|---|
| FR-A01 | Access | On the first visit, with no user in the database, a setup screen creates the account (e-mail and password) only with a one-time code (`ADMIN_SETUP_TOKEN`); if `.env` has none, the API generates one at startup, stores only its SHA-256 in `setting` (one code per installation, D81) and prints it in the log; it expires once the account exists. Password ≥ 12 characters ([NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html)), Argon2id hash. Server-side session in a `HttpOnly`, `Secure`, `SameSite=Strict` cookie, valid 7 days, new token at every login; state-changing admin routes check `Origin`. 10 wrong attempts lock the account for 15 min. Password and e-mail change in the admin settings. Without a session, `/admin/**` goes to login and the API returns 401. Established libraries only ([OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html), [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)). |
| FR-A02 | Programs | Fixed dictionary of the 5 UFN programs (`config/programs.yaml`): collection, slug, former names, description, founding date, logo. In the admin: which programs to process and to publish, and the questionnaire link (database only). The OAI-PMH URL comes from `.env`, with a connection test (`Identify`). |
| FR-A03 | Harvest | [OAI-PMH 2.0](https://www.openarchives.org/OAI/openarchivesprotocol.html) (`xoai`), full or incremental (`from=`), resumable. The total is checked against `completeListSize` and the web page. Reports new, changed, unchanged and deleted records (`<header status="deleted">`); a deleted record leaves the next published version. |
| FR-A04 | Cleaning and load | Paper 1 rules, adapted: names, language, keywords, dates, deduplication, year from the cover. Every correction is audited. Records whose program does not match the collection go to review. |
| FR-A05 | Full text | PDFs synced by the MD5 that TEDE gives in xoai (`ORIGINAL` bundle, `checksum`): missing → download; different → download and overwrite; equal → keep. Runs whenever cleaning is redone. The final version is chosen before extraction (D71); extraction is layered, with sections from the outline and table of contents (D70, `guides/pdf_extraction/`). English abstract: from the metadata, else from the PDF, else an LLM translation of the original, flagged as AI, made after calibration (`03_method.md`). Only what changed is reprocessed. |
| FR-A06 | Modeling | Model, input, K or minimum size, seeds and vocabulary are configurable; the default is set in stage 5. Uses the GPU when present. Each run is stored with parameters and versions. |
| FR-A07 | Labels and facets | PT and EN label per topic by LLM, editable. Facets (nanosystem, application, methods) with the text excerpt that supports them. Topic codes are stable within a version and ordered by size (T01 is the largest). |
| FR-A08 | OpenAlex | [Classifier v2](https://github.com/ourresearch/openalex-topic-classification) on the GPU, API as fallback. Up to 3 topics per work, with rank and probability, plus the Domain → Field → Subfield → Topic hierarchy ([Topics](https://docs.openalex.org/api-entities/topics)). |
| FR-A09 | Related literature | OpenAlex articles closest to each topic and each work, with the reason they were chosen (`03_method.md`). |
| FR-A10 | Comparison and trend | Local topic × OpenAlex at the 4 levels, yearly world and Brazil series, trend and absence analysis (`notes/openalex_absence.md`). |
| FR-A11 | Metrics | Metrics per run, overall and per topic, compared across runs (`03_method.md`). |
| FR-A12 | Reports | Report per run and per program: admin page with tables exportable as CSV and printable to PDF from the browser, like FR-A16. PT by default, EN on request. |
| FR-A13 | Jobs | Every stage is a job in a PostgreSQL queue. One job at a time overall (D57), claimed with `SELECT … FOR UPDATE SKIP LOCKED`; state, log, progress, heartbeat (stalled jobs return to the queue) and cancellation checked between items. The CLI enqueues into the same queue. |
| FR-A14 | Review | Merging duplicate researchers and checking program names. |
| FR-A15 | Publication | Publish, unpublish, roll back and freeze during data collection. A frozen version cannot be unpublished or replaced, and its labels cannot be edited; only the admin unfreezes, with an audit record. |
| FR-A16 | Qualitative analysis | Admin page that reads the Google Forms CSV in memory (never stored) through `config/questionnaire.yaml` and shows charts and a simple report, printable to PDF; PT by default, EN on request (`questionnaire.md`). |
| FR-A17 | SDGs | Each work gets UN Sustainable Development Goals from the [open OpenAlex classifier](https://github.com/ourresearch/openalex-sdgs), run locally alongside the OpenAlex classification: [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) over the English title and abstract plus a 17-goal head. Stores the mean score of 3 runs. Analyses use OpenAlex's 0.4 cut-off; the dashboard shows only ≥ 0.5 (D75). Aggregated per topic and program, never compared with works outside the program. Validated like the other algorithms (`notes/sdg.md`). |
| FR-A18 | Similar works and map | Per run: the 5 most similar works of each work by the chosen embedding (`related_work`) and a 2D projection with method and seed recorded (`paper_projection`); UMAP with a fixed seed as the starting point, decided in stage 5. |

## Dashboard (`/dashboard/{slug}`)

| ID | Requirement | Description |
|---|---|---|
| FR-D01 | Routes | Slugs `ppgnano`, `ppgecimat`, `ppgcsv`, `ppgsmi`, `ppgehl`. `/` redirects to `/dashboard`, which lists published programs. Subpages: `topicos/T03`, `trabalhos/{id}` (last number of the handle, e.g. `1000` of `UFN-BDTD/1000`), `mundo`, `metodo`. Unknown routes show the FUSE error page; the API returns 404 for slugs, topics or works not in `pub`. Programs not validated with their community show a neutral notice (never PPGNano). |
| FR-D02 | Overview | Works, dissertations and theses, distribution by year, supervisors, co-supervision, open access. |
| FR-D03 | Topics | Catalogue T01…Tn with label, terms, size, area and evolution. A topic's area is the most frequent OpenAlex Domain (rank 1) among its works; a tie gives "multidisciplinary". |
| FR-D04 | Topic | Terms, representative works, facets, evolution, the "This topic in the world" block (OpenAlex hierarchy, trend, coverage notice) and related literature. |
| FR-D05 | Topics × works | 2D map of works coloured by area and a period × topic matrix. Choosing a topic highlights its points and lists its works below; on phones the map is illustrative and the list is the path. |
| FR-D06 | Search | At the top of Início, Tópicos and Trabalhos. Word or phrase over title, abstract and keywords (PT and EN) and names, accent-insensitive ([`unaccent`](https://www.postgresql.org/docs/current/unaccent.html)), ignoring stop words, with partial matches. Above the works, a "topics where the term appears" summary with counts and links. |
| FR-D07 | Work | Metadata, authors and supervisors, committee (text), topics, SDGs, OpenAlex topics, similar works, related literature, link to TEDE and to its PDF on TEDE. |
| FR-D08 | Method | Short "Como foi feito" page: meaning of the name, the SDGs ASTAS itself serves, data sources, model, metrics in plain language, limits. |
| FR-D09 | Questionnaire | "Avaliar os tópicos" invite to the form, shown only when the program has a link (`04_interface.md`). |
| FR-D10 | Language and theme | Portuguese by default with a switch to English; light and dark; mobile first. |
| FR-D11 | SDGs | Small coloured tags on the work, only the 17 goals the model predicts: Ipea names in PT ([Ipea](https://www.ipea.gov.br/ods/)), OpenAlex names in EN ([`/sdgs`](https://api.openalex.org/sdgs)). No icons. Only scores ≥ 0.5. SDG distribution per topic and program, SDG filter in search, and an "automatically tagged by AI" note under the tags. |

## Non-functional

| ID | Requirement |
|---|---|
| NFR01 | `docker compose --profile gpu up -d` (or `COMPOSE_PROFILES=gpu` in `.env`) starts database, API, web and worker; without a GPU, `--profile cpu`. Configuration in `.env`. |
| NFR02 | PostgreSQL with pgvector is the only database. PDFs and figures in `media/`; extracted sections in the database (`paper_section`). Schema `work` is separate from schema `pub` (published version). |
| NFR03 | The dashboard reads only `pub`: p95 under 1 s with 160 concurrent users, no GPU, measured with [k6](https://grafana.com/docs/k6/latest/) on the local machine. |
| NFR04 | Generation on the NVIDIA GPU when present. Without a GPU, jobs with an API alternative (OpenAlex, external LLM) use it, only when the admin chooses. |
| NFR05 | `media/`, `data/` and `cache/` stay out of git. |
| NFR06 | [FUSE UI](https://fuseui.overclk.tech/llms.txt) components as shipped. Animation through the [Animation](https://fuseui.overclk.tech/animation.md) module, respecting [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion). |
| NFR07 | Screens checked at 360, 768 and 1280 px, light and dark, PT and EN. Nothing depends on hover. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) AA: contrast, visible focus, correct `lang`, touch targets ≥ 44 × 44 px on phones. |
| NFR08 | Public part: no login, no tracking cookies, no access log. The questionnaire CSV is read in memory, never stored, never sent to external APIs or LLMs. |
| NFR09 | Secrets only in `.env`; the repository ships `.env.example`. |
| NFR10 | UI texts only in the translation files. |
| NFR11 | Each run and published version records seeds, versions, models, input hashes and machine. |
| NFR12 | Every relevant admin and job action is logged (action, metric, time) as JSON lines. |
| NFR13 | Footer in the App Shell footer: "Desenvolvido por" with the Overclock logo (EN: "Developed by") and the UFN logo; logos small and grey; one row from 768 px, stacked on phones (D86, D96). |
