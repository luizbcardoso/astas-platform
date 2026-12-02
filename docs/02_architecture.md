# 02 Architecture

## Stack

| Layer | Technology |
|---|---|
| Web (admin and dashboard) | [Vue 3](https://vuejs.org/guide/introduction.html), [Vue Router](https://router.vuejs.org/), [Vite](https://vite.dev/guide/), [TypeScript](https://www.typescriptlang.org/docs/), [vue-i18n](https://vue-i18n.intlify.dev/), [FUSE UI](https://fuseui.overclk.tech/llms.txt) (on [Tailwind CSS v4](https://tailwindcss.com/docs/installation/using-vite) and [Reka UI](https://reka-ui.com/)) |
| API | Python 3.12, [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy 2](https://docs.sqlalchemy.org/en/20/), [Alembic](https://alembic.sqlalchemy.org/en/latest/), [Pydantic](https://docs.pydantic.dev/latest/) |
| Worker | Python 3.12 with CUDA: harvest ([OAI-PMH 2.0](https://www.openarchives.org/OAI/openarchivesprotocol.html)), PDF extraction, models, [OpenAlex classifier](https://github.com/ourresearch/openalex-topic-classification), [SDG classifier](https://github.com/ourresearch/openalex-sdgs) |
| Dependencies | [`uv`](https://docs.astral.sh/uv/) with `uv.lock`; `npm` with [`package-lock.json`](https://docs.npmjs.com/cli/v10/configuring-npm/package-lock-json); exact versions, pinned in stage 2 after checking the official docs |
| Database | [PostgreSQL](https://www.postgresql.org/docs/current/) with [pgvector](https://github.com/pgvector/pgvector) (image `pgvector/pgvector`) |
| LLM | [Ollama](https://docs.ollama.com/) local ([Qwen3 14B](https://huggingface.co/Qwen/Qwen3-14B)) as primary; an OpenAI-compatible API (e.g. [GLM](https://docs.z.ai/guides/overview/quick-start)) or [Gemini](https://ai.google.dev/gemini-api/docs/openai) only if the local model fails calibration (D43) |
| Orchestration | [Docker Compose](https://docs.docker.com/compose/), worker in the `gpu` or `cpu` [profile](https://docs.docker.com/compose/how-tos/profiles/) ([GPU reservation](https://docs.docker.com/compose/how-tos/gpu-support/)) on `python:3.12-slim`, PyTorch `+cu130` only in `gpu` (D79) |
| Web server | [nginx](https://hub.docker.com/_/nginx) serving the Vite build, SPA fallback, `/api` proxied to `api`, [`access_log off`](https://nginx.org/en/docs/http/ngx_http_log_module.html#access_log) on public routes (D81) |

**Optional tools** (kept only if they prove useful in the stated test):

| Tool | For | Kept if |
|---|---|---|
| [Cytoscape.js](https://js.cytoscape.org/) | Work network | It shows something the "similar works" list does not, within Core Web Vitals (E2-13) |
| [Docling](https://docling-project.github.io/docling/) | Tables and figures | An analysis needs tables (none today; `guides/docling_docker.md`) |
| [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) | OCR of pages without text | A context page has no text (none in PPGNano) |
| Passage retrieval (RAG) | LLM context | It beats the other context strategies (E5-04b) |
| External LLM API | Calibration ceiling | The local Qwen3 is not reliable (D43; Luiz decides) |

## Layout

| Folder | Content |
|---|---|
| `core/` | Code shared by API and worker: configuration, logger, database models, job queue |
| `api/` | FastAPI app (public and admin routes) |
| `worker/` | Job runner and CLI (`python -m worker`) |
| `migrations/` | Alembic migrations |
| `web/` | Vue app and nginx configuration; `web/public/brand/` holds the logos |
| `docker/` | Dockerfiles |
| `tests/` | pytest, with hand-written fixtures (D80) |
| `config/` | Fixed YAML (programs, SDGs, questionnaire, training areas) |

`core/` is not in E2-01's original list: API and worker share the models and the queue, and neither should import the other.

## Routes

| Route | Access | Use |
|---|---|---|
| `/` | public | redirects to `/dashboard` |
| `/dashboard` | public | published programs |
| `/dashboard/{slug}/…` | public | `topicos/T03`, `trabalhos/{id}` (last number of the handle), `mundo`, `metodo` |
| `/admin/…` | login | admin panel |
| `/api/public/…` | public, read-only on `pub` | dashboard data |
| `/api/admin/…` | session | admin data and jobs |

## Data model

```mermaid
classDiagram
    direction LR
    Program "1" -- "*" Paper
    Paper "1" -- "*" Authorship
    Researcher "1" -- "*" Authorship
    Paper "1" -- "*" PaperFile
    Paper "1" -- "*" PaperSection
    Program "1" -- "*" ModelRun
    ModelRun "1" -- "*" Topic
    Paper "*" -- "*" Topic : PaperTopic
    Paper "*" -- "0..3" OpenAlexTopic : PaperOpenAlexTopic
    Paper "*" -- "*" Sdg : PaperSdg
    OpenAlexTopic "*" --> "0..1" OpenAlexTopic : parent
    Snapshot "*" --> "1" ModelRun
    Program "1" -- "*" Snapshot
```

| Entity | Main fields | Note |
|---|---|---|
| `Program` | `collection` (text, e.g. `280`), `slug`, `acronym`, `name` (jsonb pt/en; falls back to pt), `former_names[]`, `description`, `founded_on`, `logo` (jsonb light/dark; falls back to the acronym), `survey_url`, `process_enabled`, `publish_enabled`, `is_validated` | Fixed fields from `config/programs.yaml`; `survey_url` and the `*_enabled` flags only in the database |
| `Paper` | `program_id`, `handle` (`UFN-BDTD/1000`), `oai_identifier`, `degree` (master, doctorate), `year`, `year_source` (metadata, cover), `language`, `text_status` (full, partial_only, none), `defended_on`, `title`, `title_en`, `abstract_pt`, `abstract_en`, `keywords_pt[]`, `keywords_en[]`, `committee[]`, `access_rights`, `source_url`, `provenance` (jsonb) | `provenance` records what was AI-translated and by which model, field by field. The committee is text only |
| `Researcher` | `name`, `aliases[]` | Person in the works; no login |
| `Authorship` | `paper_id`, `researcher_id`, `role` (author, advisor, co_advisor), `position` | The role belongs to the link |
| `PaperFile` | `original_name`, `bundle`, `path`, `md5`, `sha256`, `source_url`, `name_signal` (partial, full, neutral), `access_status` (on_disk, embargoed, missing), `page_count`, `page_sources` (jsonb: pages per extraction layer), `is_chosen`, `choice_reason`, `needs_review` | PDF in `media/`; MD5 sync (D58); version choice (D71) |
| `PaperSection` | `paper_id`, `file_id`, `kind` (resumo, abstract, introduction, objectives, methods, results, articles, conclusion, references), `title`, `first_page`, `last_page`, `method` (outline, toc, pattern, front), `status` (found, omitted, out_of_range), `char_count`, `text` | Extraction output (D70) |
| `ModelRun` | `program_id`, `params` (jsonb: method, seeds, projection), `status`, `started_at`, `finished_at` | One modeling run |
| `Topic` | `run_id`, `code` (T01…, by size), `label` (jsonb pt/en), `terms[]` | Local topic of a run |
| `PaperTopic` | `paper_id`, `topic_id`, `weight`, `is_primary` | |
| `OpenAlexTopic` | `id`, `level` (domain, field, subfield, topic), `name`, `parent_id` | Whole hierarchy in one table |
| `PaperOpenAlexTopic` | `paper_id`, `openalex_topic_id`, `rank` (1–3), `score`, `source` (local, api) | Rank 1 is the primary topic |
| `Sdg` | `id` (1–17), `name` (jsonb pt/en), `short` (jsonb pt/en), `color` | Loaded from `config/sdgs.yaml` |
| `PaperSdg` | `paper_id`, `sdg_id`, `score`, `source` (local, api) | All 17 scores, mean of 3 runs; analyses cut at 0.4, dashboard at 0.5 |
| `Snapshot` | `program_id`, `run_id`, `version`, `status` (draft, published, archived), `published_at`, `frozen_at`, `manifest` (jsonb) | A frozen snapshot cannot be unpublished or replaced and its labels are locked; unfreezing is audited |
| `User` (table `app_user`; `user` is reserved in PostgreSQL) | `email`, `password_hash`, `last_login_at` | Argon2id ([RFC 9106](https://www.rfc-editor.org/rfc/rfc9106); OWASP minimum 19 MiB, t=2, p=1) with [argon2-cffi](https://argon2-cffi.readthedocs.io/) |

**Support tables:**
- `user_session`: `token_hash` (SHA-256 of the random token from [`secrets`](https://docs.python.org/3/library/secrets.html); only the cookie holds the token), `user_id`, `created_at`, `expires_at`, `last_seen_at`.
- `login_attempt`: errors per account for the 15-min lock. With a single admin an attacker can lock Luiz out for 15 min; accepted and documented.
- `setting`: `key`, `value`, `updated_at`; `.env` gives defaults (e.g. `OPENALEX_ROUTE`, `LLM_PROVIDER`), the admin may override.
- `job`: queue, state, progress, `heartbeat_at`, log.
- `audit_event`, `review_item`.
- `metric`: `run_id`, `topic_id` (nullable), `name`, `value`.
- `embedding`: `paper_id`, `model`, `input`, `vector`. Every embedding from any method is kept. Untyped `vector` column with one partial HNSW index per model (`(vector::vector(1024)) … WHERE model = …`, see the [pgvector README](https://github.com/pgvector/pgvector#can-i-store-vectors-with-different-dimensions-in-the-same-column)); HNSW indexes up to 2,000 dimensions for `vector` and 4,000 for `halfvec`.
- `document_chunk`: passages of a `paper_section`, only if strategy S3 stays (D53).
- `facet`, `openalex_trend` (`openalex_topic_id`, `year`, `scope` world/brazil, `count`, `share`).
- `related_work` (`run_id`, `paper_id`, `related_paper_id`, `rank`, `similarity`), `paper_projection` (`run_id`, `paper_id`, `x`, `y`), `literature_item` (OpenAlex articles chosen for topics and works, with the reason).
- `oai_record`: `identifier`, `datestamp`, `set_spec`, `xml`, `sha256`, `deleted`; the hash tells whether a record changed.
- `cache`: API and LLM responses keyed by input hash.

The local × OpenAlex cross-tabulation is computed by query, not stored.

## Storage

- **Schema `work`:** everything the worker and the admin write.
- **Schema `pub`:** the only thing the dashboard reads. `pub` tables carry `snapshot_id`, and `pub.active_snapshot(program_id, snapshot_id)` says which version is live per program. Publishing copies a run from `work` into `pub` under a new `snapshot_id`; rolling back only changes `active_snapshot`, the only source of what is live (`Snapshot.status` records the history: draft, published once, archived).
- **Models and migrations:** columns are written once in [mixins](https://docs.sqlalchemy.org/en/20/orm/declarative_mixins.html); `work` and `pub` get their own classes from them, and `pub` classes add `snapshot_id` with a composite key `(snapshot_id, id)` (D78). Only the tables the dashboard reads exist in `pub`; users, sessions, jobs, cache, audit and review stay in `work`. The first migration creates the `vector` and `unaccent` extensions.
- **`media/`:** PDFs and figures. **`cache/`:** disposable files. **CSV:** report export only; the questionnaire CSV is never stored (D74).

## Tests

- **API and worker:** [pytest](https://docs.pytest.org/) against a real PostgreSQL with pgvector (test Compose `db`), with small hand-written fixtures in `tests/`, kept in git (D80). GPU jobs have a fake implementation returning fixed results, so tests run on CPU.
- **Web:** [Vitest](https://vitest.dev/) for components and functions; [Playwright](https://playwright.dev/) for screenshots, console errors and horizontal overflow (E2-10).
- **Extraction:** one test per group of the case catalogue in `guides/pdf_extraction/`.
- **CI:** `make ci` runs everything locally; the GitHub workflow mirrors it on the `tests/` fixtures (Paper 2 data stays local).

## Environment (checked 2026-11-30)

| Item | State |
|---|---|
| Machine | Intel Core i7-13700, NVIDIA RTX A4000 16 GB (driver 597.16, CUDA 13.2) |
| System | WSL2, Ubuntu 26.04, 15 GB RAM; 843 GB free in WSL |
| Docker | Engine 29.10.1 inside WSL (not Docker Desktop), Compose v5.8.1 |
| GPU in containers | [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) 1.20.2 with a [CDI spec](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html); `docker run --rm --gpus all ubuntu nvidia-smi` shows the A4000 |
| Ollama | 0.33.3 on `0.0.0.0:11434` ([FAQ](https://docs.ollama.com/faq)). Without `num_ctx` the default context below 24 GiB VRAM is 4K ([Context length](https://docs.ollama.com/context-length)), so every call passes `num_ctx` (default 16,384 from `.env`; strategy S4 uses 32,768). From containers: `host.docker.internal:11434` (`extra_hosts: host-gateway`). Models: `qwen3:14b`, `gemma4:e4b` |
| Cached models | [BGE-M3](https://huggingface.co/BAAI/bge-m3), [SPECTER2](https://huggingface.co/allenai/specter2); OpenAlex classifier v2 in `astas-topicmodel/external` (read-only) |
| Seed data | `data/seed/` (out of git): 282 PDFs with `pdf_sha256.txt`, `pdf_downloads.csv`, the 244 Markdown files of Paper 2 |
| Node | Node 26, npm 11 |

**Deployment:** locally, all services with the worker on the GPU and Ollama on the host. The public server is out of scope (D73).
