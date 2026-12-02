# Stage 2. Infrastructure

Closing record of stage 2: versions, numbers, what worked and what failed. Tasks and evidence are in `05_backlog.md`.

## Pinned versions (checked 2026-12-02)

Rule used: the newest release published at least 14 days before pinning, so a broken release has time to be noticed and yanked. Where the newest was younger, the previous one was taken.

| Item | Pinned | Newest on the date | Source |
|---|---|---|---|
| Python image | `python:3.12.16-slim-trixie` | same | [Docker Hub](https://hub.docker.com/_/python) |
| uv | 0.13.8 (`ghcr.io/astral-sh/uv:0.13.8`) | 0.13.12 (2026-12-01) | [releases](https://github.com/astral-sh/uv/releases) |
| PostgreSQL + pgvector | `pgvector/pgvector:0.8.7-pg18-trixie` (PostgreSQL 18.7, `vector` 0.8.7, `unaccent` 1.1) | pg19 tag also exists | [Docker Hub](https://hub.docker.com/r/pgvector/pgvector), [pgvector](https://github.com/pgvector/pgvector) |
| nginx | `nginx:1.30.8-alpine` (stable branch) | 1.31.10 mainline | [Docker Hub](https://hub.docker.com/_/nginx) |
| FastAPI | 0.165.0 | same | [PyPI](https://pypi.org/project/fastapi/) |
| uvicorn | 0.54.0 | 0.55.0 (2026-11-28) | [PyPI](https://pypi.org/project/uvicorn/) |
| SQLAlchemy | 2.1.9 | same | [PyPI](https://pypi.org/project/SQLAlchemy/) |
| Alembic | 1.20.1 | same | [PyPI](https://pypi.org/project/alembic/) |
| psycopg (binary) | 3.3.9 | same | [PyPI](https://pypi.org/project/psycopg/) |
| pgvector (Python) | 0.5.1 | same | [PyPI](https://pypi.org/project/pgvector/) |
| Pydantic | 2.14.3 | 2.14.4 (2026-11-19) | [PyPI](https://pypi.org/project/pydantic/) |
| pydantic-settings | 2.16.3 | same | [PyPI](https://pypi.org/project/pydantic-settings/) |
| argon2-cffi | 25.1.0 | same | [PyPI](https://pypi.org/project/argon2-cffi/) |
| PyYAML | 6.0.3 | 6.0.4 (2026-11-20) | [PyPI](https://pypi.org/project/PyYAML/) |
| PyTorch (`gpu` group) | 2.14.1+cu130 | 2.15.0 on PyPI, **no cu130 wheel** | [cu130 index](https://download.pytorch.org/whl/cu130/torch/) |
| pytest | 9.2.0 | same | [PyPI](https://pypi.org/project/pytest/) |
| httpx (tests) | 0.28.1 | 0.29.0 (2026-11-26) | [PyPI](https://pypi.org/project/httpx/) |
| Ruff | 0.17.5 | 0.17.6 (2026-11-19) | [PyPI](https://pypi.org/project/ruff/) |

`uv.lock` resolves 65 packages, limited to Linux x86_64 (`tool.uv.environments`). PyTorch comes only from the CUDA 13.0 index, marked `explicit` so no other package is taken from it ([uv indexes](https://docs.astral.sh/uv/concepts/indexes/)).

## E2-02. Compose

**Services:** `db`, `api`, `web`, and the worker as `worker-gpu` (profile `gpu`) or `worker-cpu` (profile `cpu`); `test` (profile `test`) runs pytest. All have healthchecks; API and worker reach the host's Ollama through `host.docker.internal` (`extra_hosts: host-gateway`). The database volume is mounted at `/var/lib/postgresql`, as the image asks from PostgreSQL 18 on ([image docs](https://hub.docker.com/_/postgres)). The API port is published on `127.0.0.1` only; the public entry is nginx.

**Evidence (2026-12-02):**

```text
$ docker compose --profile gpu up -d --build --wait      # 3 min 59 s, first build
api          Up (healthy)
db           Up (healthy)
web          Up (healthy)
worker-gpu   Up (healthy)

$ docker compose exec worker-gpu python -m worker check
{"nvidia_smi": "NVIDIA RTX A4000, 597.16, 16376 MiB", "torch_cuda": true, "torch": "2.14.1+cu130",
 "torch_device": "NVIDIA RTX A4000", "ollama": "0.33.3"}

$ docker compose --profile cpu exec worker-cpu python -m worker check
{"nvidia_smi": null, "torch_cuda": null, "ollama": "0.33.3"}
```

| Image | Size |
|---|---|
| `astas-worker-gpu` | 9.1 GB (PyTorch with CUDA libraries) |
| `astas-worker-cpu`, `astas-api` | 333 MB |
| `astas-web` | 102 MB |

**What worked:** `python:3.12-slim` with the `+cu130` wheels sees the GPU with no `nvidia/cuda` base (D79), as in the Docling test; `nvidia-smi` is injected by the NVIDIA Container Toolkit through the Compose GPU reservation ([GPU support](https://docs.docker.com/compose/how-tos/gpu-support/)).

**What failed or needs care:**
- PyTorch 2.15.0 has no CUDA 13.0 wheel; 2.14.1 was kept.
- `uv lock` in the official container wrote `uv.lock` as root; the `make lock` target now runs as the host user.
- PyTorch warns that NumPy is missing; harmless until a stage adds NumPy.
- `web` serves a placeholder page until E2-09 builds the Vue app.

## E2-03. Configuration

`core/config.py` reads `.env` with [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/); an empty variable counts as missing (`env_ignore_empty`), secrets are `SecretStr` (never printed), and a provider chosen in `LLM_PROVIDER` requires its own keys. API and worker stop at startup with a readable message. New variable: `PUBLIC_ORIGIN` (used by the Origin check, E2-07).

**Evidence:** 6 tests pass (`tests/test_config.py`); with an empty password and a wrong route:

```text
$ docker compose run --rm --no-deps -e POSTGRES_PASSWORD= -e OPENALEX_ROUTE=cloud api python -c "import api.main"
Invalid configuration in .env (see .env.example):
- POSTGRES_PASSWORD is missing or empty
- OPENALEX_ROUTE: Input should be 'gpu' or 'api' (received 'cloud')
```

## E2-04. Migrations

One Alembic revision (`79b32042084d`) creates the `vector` and `unaccent` extensions, the `work` schema (30 tables) and the `pub` schema (18 tables); the API applies `alembic upgrade head` at startup. Entities are column mixins (`core/db/models.py`) built into `work` classes (foreign keys, serial ids) and `pub` classes (`snapshot_id` in the primary key and in every unique key, no foreign keys), as D78 decided. `pub` holds only what the dashboard reads: program, paper, researcher, authorship, topic, paper_topic, openalex_topic, paper_openalex_topic, sdg, paper_sdg, facet, openalex_trend, related_work, paper_projection, literature_item, metric, plus `snapshot` and `active_snapshot`. `document_chunk` is not created: it exists only if strategy S3 stays (D53). Enumerated text fields are `CHECK` constraints instead of PostgreSQL enums, which are awkward to change in migrations ([Alembic autogenerate limits](https://alembic.sqlalchemy.org/en/latest/autogenerate.html#what-does-autogenerate-detect-and-what-does-it-not-detect)).

**Evidence:** 6 tests in `tests/test_migrations.py`, in a throwaway database: upgrade creates both schemas and extensions; autogenerate finds **no difference** between models and migration; downgrade to base leaves no table, schema or extension, and upgrade runs again; `pub` keys include the snapshot (same program in two snapshots is accepted, a duplicate inside one snapshot is refused); a `CHECK` refuses `degree = 'phd'`; one `embedding.vector` column stores 1,024 and 768 dimensions side by side.

**What failed:** inserting a program and its paper in one flush broke the foreign key, since the models have no `relationship()` to order inserts; tests flush in between (the loaders in stage 3 will do the same or add relationships). The admin table is `app_user`, because `user` is reserved in PostgreSQL.

## E2-05. Logger

`core/log.py`: `log_event(action, metric, seconds, **fields)` writes one JSON line on stdout with `time` (UTC), `action`, `metric` and `seconds`; `timed(action)` measures a block, logs `status` ok or error and re-raises. Field names containing password, token, secret, api_key or cookie are written as `***`. A `sink` callback lets a job copy the same line into its own log (E2-06).

**Evidence:** 5 tests in `tests/test_log.py` (fields, timing, error, redaction, Portuguese text and sink); 17 tests in total pass.

```json
{"time": "2026-12-02T04:22:35.957+00:00", "action": "harvest.page", "metric": {"records": 100}, "seconds": 1.235, "program": "ppgnano"}
```

## E2-06. Job queue

`core/jobs.py` and `python -m worker`. A claim is one `UPDATE … WHERE id = (SELECT … FOR UPDATE SKIP LOCKED LIMIT 1)` ([SELECT, locking clause](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE)). FR-A13's "one job at a time overall" is enforced by the database with a partial unique index on `status` where `status = 'running'` ([partial unique index](https://www.postgresql.org/docs/current/indexes-partial.html)); a second worker that tries gets nothing. A thread updates `heartbeat_at` every 10 s while the handler runs; `requeue_stalled` returns jobs silent for 60 s to the queue and fails them after 3 attempts. Cancellation sets `cancel_requested`; a queued job is cancelled at once, a running one at its next `check_cancel()`. Every job line goes to stdout and to `job.log` (E2-05 sink). CLI: `run`, `enqueue KIND --params JSON`, `cancel ID`, `list`. Second migration `4a2f141c9b5b` adds the two job indexes.

**Evidence:** 10 tests in `tests/test_jobs.py`: a sample job goes queued → done with progress 1 and its log; a row locked by another transaction is skipped, not shared; 4 concurrent workers run 12 jobs, each exactly once; a second claim is refused while one job runs; a stalled job returns to the queue twice and fails on the third stall; the heartbeat refreshes a job whose heartbeat was 1 h old; cancellation stops a running job between items (progress between 0 and 1) and cancels a queued one at once; a raising handler and an unknown kind are recorded as failed; the CLI enqueues into the same queue. In the real `worker-gpu` container:

```text
$ docker compose exec worker-gpu python -m worker enqueue sample --params '{"items": 4, "seconds": 0.5}'
1
$ docker compose exec worker-gpu python -m worker list --limit 1
1  sample  queued  0.00  0  2026-12-02 04:27:32
1  sample  done    1.00  1  2026-12-02 04:27:32  2026-12-02 04:27:36
worker-gpu-1 | {"action": "job.finished", "metric": {"items": 4}, "seconds": 2.068, "job_id": 1, "kind": "sample", "status": "done", "error": null}
```

**Open:** whether "one job at a time" should cover CPU jobs too (D57 speaks of GPU jobs; FR-A13 says overall). The code follows FR-A13; relaxing it means replacing one index.

## E2-07. Admin access

`api/auth.py`, `api/deps.py`, `api/routes/admin_auth.py`. Routes under `/api/admin`: `GET/POST setup`, `POST login`, and with a session `GET me`, `POST logout`, `POST password`, `POST email`. Errors are codes (`setup_code_invalid`, `invalid_credentials`, `account_locked` with `retry_after`, …) that the web app will translate (NFR10).

- **Setup code:** `ADMIN_SETUP_TOKEN`, or, if empty, a code generated at startup, stored as SHA-256 in `setting` with `INSERT … ON CONFLICT DO NOTHING` (one code per installation, D81) and printed once in the API log; deleted when the account is created. If that log is lost, setting `ADMIN_SETUP_TOKEN` replaces it.
- **Password:** 12 to 128 characters ([NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html) asks to accept at least 64); Argon2id with argon2-cffi's default RFC 9106 low-memory profile (64 MiB, t=3, p=4), above the OWASP minimum ([argon2-cffi API](https://argon2-cffi.readthedocs.io/en/stable/api.html)); rehash on login if parameters change. An unknown e-mail runs the same hash check, so it answers like a wrong password.
- **Session:** `secrets.token_urlsafe(32)` in `__Host-astas_session` (`Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/`, no `Domain`, 7 days); only the SHA-256 is stored. A new token at every login (the previous one is deleted) and, on password change, every session of the user ends and a new one is issued ([OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html#renew-the-session-id-after-any-privilege-level-change)).
- **CSRF:** state-changing routes require `Origin` equal to `PUBLIC_ORIGIN` ([OWASP CSRF](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)); `SameSite=Strict` is the second layer.
- **Audit:** `audit_event` rows and JSON lines for setup, refused setup, login, lock, password and e-mail change.

**Evidence:** 15 tests in `tests/test_auth.py`: setup only with the right code and only without users (then 410); short password refused; generated code stored as hash and deleted after setup; cookie attributes and Argon2id hash; wrong password and unknown e-mail give the same answer; lock at the 10th error (423, then still locked with the right password, open again after 15 min); new token at every login; expired session refused; 401 without session on every protected route; logout; foreign or missing `Origin` refused; password change (wrong current, short new, old session gone, new password works); e-mail change (normalized, then used to log in); 7-day expiry. 42 tests in total. Through nginx:

```text
GET  /api/admin/setup                       200 {"required": true}
GET  /api/admin/me                          401
POST /api/admin/login (Origin evil.example) 403 {"detail": "origin_not_allowed"}
POST /api/admin/login (wrong credentials)   401 {"detail": "invalid_credentials"}
```

nginx logged these four admin requests and none of the public ones (`/api/health`, `/dashboard/ppgnano`).

**To watch:**
- `__Host-` cookies need a secure context ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)); browsers treat `http://localhost` as one, but opening the admin through a LAN IP over plain HTTP will not keep the session. To confirm with Playwright in E2-10.
- Starlette warns that its test client with `httpx` is deprecated in favour of `httpx2`; tests still pass, to revisit when FastAPI's docs switch.
- A `ResourceWarning` about unclosed psycopg connections came from the migration engine; fixed in E2-08 with `NullPool`, as Alembic's own [`env.py` template](https://github.com/sqlalchemy/alembic/blob/main/alembic/templates/generic/env.py) does.
- With a single admin, an attacker can lock Luiz out for 15 min (accepted, `02_architecture.md`).

## E2-08. Public routes

`api/routes/public.py`: `GET /api/public/programs` lists the programs with a live snapshot; `GET /api/public/programs/{slug}` returns one, or `404 {"detail": "program_not_found"}` for an unknown slug or a program with nothing published. Both read only `pub`, joining `pub.active_snapshot` (the only source of what is live, D78), and never send a cookie. They answer with [`Cache-Control: no-cache`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control) and an [`ETag`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/ETag) built from the live snapshots ([RFC 9111](https://www.rfc-editor.org/rfc/rfc9111)): a cache may keep the response but revalidates it every time, so a publish or rollback is seen at once and an unchanged response costs a `304`. The first version used `max-age=60`, which would have kept a rolled-back version for up to a minute (code review). Slugs are fixed (D09), but `pub` makes them unique only per snapshot; if two live programs ever share one, the most recently activated is served and `public.slug_conflict` is logged, instead of a 500. Each call logs an anonymous line (`public.programs` with the count, `public.program` with `found` 0 or 1, and the seconds), without IP, user agent or the requested slug (NFR08). nginx redirects `/` to `/dashboard` with a relative `Location` (`absolute_redirect off`, [nginx core module](https://nginx.org/en/docs/http/ngx_http_core_module.html#absolute_redirect)); the first try sent `http://localhost/dashboard`, dropping the port 8080. Topic and work routes, with their 404s, come with the E2-13 prototype, which is the first to need them.

**Evidence:** 7 tests in `tests/test_public.py` with hand-written `pub` fixtures (3 snapshots, 2 programs, 1 live): the list shows only the live program, without cookie, with `no-cache`; program by slug; 404 for an unknown slug and for an unpublished program; both routes answer `304` to their own ETag, and after a rollback the old ETag gets `200` with version 1; two live programs with one slug give `200`, one list entry and a conflict log; public logs hold only `time`, `action`, `metric` and `seconds`, never the IP, user agent or requested slug; an admin cookie changes neither body, ETag nor cookies on both routes. 49 tests in total, lint clean. Through nginx, a request with the received ETag gets `304`. Through nginx on the empty database:

```text
GET /                           302  Location: /dashboard
GET /api/public/programs        200  []
GET /api/public/programs/ppgnano 404 {"detail": "program_not_found"}
```

nginx wrote no access-log line for these public requests.

## E2-09. FUSE, theme, palette, i18n and base layout

**FUSE:** `npx @overclock/fuse-ui@0.8.0 init` (tokens, `cn()`, `@` alias), then `add` for the components of D82; `npx @overclock/fuse-ui@0.8.0 diff` reports "Everything is up to date", so no copied file was edited. ASTAS tokens live in `web/src/assets/css/theme.css`, the file the [theming guide](https://fuseui.overclk.tech/getting-started/theming.md) reserves for the project. Dark mode is FUSE's `.dark` class with `useColorMode` and the inline script against a flash of the wrong theme ([dark mode guide](https://fuseui.overclk.tech/getting-started/dark-mode.md)).

**i18n:** [vue-i18n](https://vue-i18n.intlify.dev/) with `web/src/locales/pt-BR.json` (default) and `en.json`; `?lang=` wins, then the stored choice, then Portuguese; `?lang` is carried across internal links; `<html lang>` follows; Portuguese program names inside English pages get `lang="pt-BR"`. FUSE's own component strings (close buttons, landmark names) come from its `pt-BR` and `en` locales through a reactive `createFuseLocale`.

**Layout:** skip link to `main` (focusable), `document.title` as "page · program · ASTAS", focus moved to the page's `h1` after every in-app navigation ([WCAG 2.4.3](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html)). Below 768 px: top bar (ASTAS logo, program name centred when it fits, "Avaliar", "Mais" Sheet with method link and the language and theme switches, D91) and a fixed bottom bar of four Buttons, with content padding equal to the bar plus `env(safe-area-inset-bottom)`; 768–1279 px: FUSE Navbar; from 1280 px: FUSE Sidebar. Footer in one row (D86, decided by Luiz on the prototype): "Desenvolvido por" with the Overclock logo on one side, the UFN logo on the other, small and grey, on one row down to 240 px (D88). Logos use the on-light and on-dark files (D48). Pages are placeholders until E2-13; unknown routes and unpublished programs show the FUSE Error Page.

**Palette** (`config/palette.yaml`, D83), measured from the CSS the app ships (`web/scripts/palette.ts`; 33 assertions in `web/tests/palette.test.ts`):

**Light theme**

| Text pair | Ratio |
|---|---|
| foreground on background | 13.11 |
| muted-foreground on background | 6.47 |
| muted-foreground on muted | 5.93 |
| card-foreground on card | 13.11 |
| primary-text on background | 6.45 |
| primary-text on card | 6.45 |
| primary-foreground on primary | 6.45 |

| Area | Colour | vs background | vs card |
|---|---|---|---|
| physical_sciences | `#5000cf` | 9.37 | 9.37 |
| life_sciences | `#175200` | 9.36 | 9.36 |
| health_sciences | `#67001a` | 13.19 | 13.19 |
| social_sciences | `#bd8a00` | 3.09 | 3.09 |
| multidisciplinary | `#667a85` | 4.48 | 4.48 |

| Vision | Closest pair | ΔE2000 |
|---|---|---|
| normal | physical_sciences / multidisciplinary | 22.31 |
| protanopia | life_sciences / social_sciences | 26.13 |
| deuteranopia | life_sciences / health_sciences | 19.54 |
| tritanopia | life_sciences / multidisciplinary | 21.80 |

**Dark theme**

| Text pair | Ratio |
|---|---|
| foreground on background | 15.74 |
| muted-foreground on background | 7.47 |
| muted-foreground on muted | 5.70 |
| card-foreground on card | 12.01 |
| primary-text on background | 7.45 |
| primary-text on card | 5.69 |
| primary-foreground on primary | 7.41 |

| Area | Colour | vs background | vs card |
|---|---|---|---|
| physical_sciences | `#aa74ff` | 5.44 | 4.15 |
| life_sciences | `#5aa13e` | 5.40 | 4.12 |
| health_sciences | `#ff4e7b` | 5.42 | 4.14 |
| social_sciences | `#eac300` | 10.07 | 7.68 |
| multidisciplinary | `#a0adb4` | 7.47 | 5.70 |

| Vision | Closest pair | ΔE2000 |
|---|---|---|
| normal | physical_sciences / multidisciplinary | 15.70 |
| protanopia | life_sciences / social_sciences | 16.15 |
| deuteranopia | health_sciences / multidisciplinary | 16.83 |
| tritanopia | life_sciences / multidisciplinary | 16.75 |

Thresholds: 4.5:1 for text ([WCAG 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)), 3:1 for area colours ([WCAG 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)), ΔE2000 ≥ 10 between any two area colours under each simulated vision (our choice, [CIEDE2000](https://doi.org/10.1002/col.20070); simulation by [Machado et al., 2009](https://doi.org/10.1109/TVCG.2009.113) in [culori](https://culorijs.org/api/)). The tightest value is the gold of social sciences in the light theme, 3.09:1. SDG colours are not in this check: their number and name are always written, so the dot is decorative (`notes/sdg.md`).

**Images:** `web` is now a Node 26.13.1 build stage plus nginx serving `dist` (103 MB); a root `.dockerignore` keeps `.env`, `data/`, `node_modules` and the git history out of every build context.

**What failed:**
- The first area palette (blue, green, purple, orange) had ΔE 2.89 between blue and purple under deuteranopia; replaced by the search result (D83).
- TypeScript 7.0.2 is the newest, but typescript-eslint 8.73 accepts `<6.1.0`; 6.0.3 kept (D84). TypeScript 6 also deprecates `baseUrl`, removed from `tsconfig.app.json`.
- `@axe-core/playwright` declares `playwright-core` only as a peer and npm installed 1.65.2 next to the 1.65.1 of `@playwright/test`, which broke the `Page` type in the image build; `playwright-core` is now a pinned dev dependency.
- FUSE Buttons are at most 40 px tall; on phones the 44 px target comes from `min-h-11` through `class` (D82).
- The FUSE Error Page `h1` has no `tabindex`, so focus could not move to it; the router adds `tabindex="-1"` at runtime.
- The questionnaire link (`survey_url`) lives only in `work.program` (FR-A02), but the dashboard reads only `pub`: **open question**, see the end of this file. The invite is built and tested with a mocked link.

## E2-12. Local CI and GitHub workflow

`make ci` runs, in order (`.github/workflows/ci.yml` runs the same `make ci` on `ubuntu-24.04`, with actions pinned by commit SHA as GitHub's [security guide](https://docs.github.com/en/actions/reference/security/secure-use) recommends):

| Target | Tool (version) | Result on 2026-12-02 |
|---|---|---|
| `lint` | [Ruff](https://docs.astral.sh/ruff/) 0.17.5 | all checks passed |
| `typecheck` | [mypy](https://mypy.readthedocs.io/en/stable/) 2.4.1 with the Pydantic plugin | no issues in 19 files |
| `test` | pytest 9.2.0 with [pytest-cov](https://pytest-cov.readthedocs.io/) 7.1.0 (branch coverage, floor 90%) | 49 passed, 94% |
| `audit-python` | [pip-audit](https://github.com/pypa/pip-audit) 2.10.1 on the hashed requirements exported from `uv.lock` | no known vulnerabilities; torch `2.14.1+cu130` skipped (local version, not on PyPI) |
| `web-lint` | [ESLint](https://eslint.vuejs.org/) 10.15.0 with eslint-plugin-vue 10.12.1 and [typescript-eslint](https://typescript-eslint.io/) 8.73.0; vue-tsc 3.3.14 | clean; 26 own files (copied FUSE code ignored, D82) |
| `web-test` | Vitest 5.1.1 | 33 palette assertions |
| `e2e` | Playwright 1.65.1 + axe-core (E2-10) | 25 passed |
| `audit-web` | [npm audit](https://docs.npmjs.com/cli/v11/commands/npm-audit), level moderate | 0 vulnerabilities |
| `diagrams` | mermaid-cli (E2-11) | 3 diagrams |
| `secrets` | [gitleaks](https://github.com/gitleaks/gitleaks) 8.30.1 over the git history | 55 commits, no leaks |
| `dockerfiles` | [hadolint](https://github.com/hadolint/hadolint) 2.15.1 | no warnings on both Dockerfiles |

Whole run: 50 s with warm caches. The workflow was checked with [actionlint](https://github.com/rhysd/actionlint) 1.7.7 (no findings) but has not run on GitHub: nothing is pushed.

**Pre-commit hook** (`.githooks/pre-commit`, enabled with `make hooks`, which sets `core.hooksPath`; [githooks](https://git-scm.com/docs/githooks)): Ruff on the staged Python files and `gitleaks git --pre-commit --staged`, both from their official images, so the host needs no Python. Tested: a staged file with an unused import was refused by Ruff; a staged file with a fake API key was refused by gitleaks ("leaks found: 1").

**What failed on the way:**
- mypy first reported 340 errors, almost all from `mapped_column(**NOW)`-style keyword dictionaries it cannot type; the defaults are now explicit `server_default=` arguments. Three `Any` returns were typed, and `torch` (only in the GPU image) is declared as untyped.
- pip-audit warned against `--no-deps`; it now reads the hashed export instead.
- A gitleaks scan of the working directory (not of git) finds the real keys in `.env`, which is git-ignored by design; CI scans the history and the hook scans what is staged.

## Prototype review (2026-12-02)

Luiz reviewed the screenshots and asked for two changes: a one-row grey footer (D86) and, on Início, the name first with the program mark as a watermark (D87). **What failed:** the first watermark used a scoped style `:global(.dark) .watermark`, which Vue compiles to `.dark` alone, so the whole page went to 10% opacity in the dark theme; axe did not flag it. The styles moved to Tailwind classes (`grayscale`, `opacity-[.12]`, `dark:opacity-10`). One run in five also failed once, very likely axe measuring text mid-entrance; the screenshot tests now wait until `document.getAnimations()` has nothing running. After both fixes: 25 tests pass, 125 of 125 over 5 repeats.

On the second review Luiz dropped the watermark (D88): too faint to read as the program's identity. The mark now sits at the left of the name in its own colours, white at 90% in dark; the footer keeps only the UFN logo, since the program logo is already on Início and in the header, and stays on one row at every width (sizes follow the screen with `clamp()`). A new e2e check asserts the two footer items share a row in all 16 home screenshots; 25 tests pass.

## Open questions

- **Questionnaire link on the dashboard (FR-D09).** `survey_url` is set in the admin and stored only in `work.program`, while the dashboard reads only `pub` (D73, D78). Options: copy it into `pub.program` at publish time (a new link needs a republish), or a small public read of that one column. To decide before E10-05.
- **One job at a time (FR-A13 vs D57).** The queue enforces "one job overall"; to confirm whether CPU jobs may run next to a GPU job.

## E2-10. Screenshot and accessibility tests

[Playwright](https://playwright.dev/docs/intro) 1.65.1 in its official image (`make e2e`), against the production build served by `vite preview`; the public API is mocked in the browser with hand-written answers (`web/e2e/fixtures.ts`, D80). Every test fails on a console error or uncaught exception. [axe-core](https://github.com/dequelabs/axe-core-npm/tree/develop/packages/playwright) runs with the WCAG 2.0, 2.1 and 2.2 A/AA tags.

| Test | What it checks |
|---|---|
| Home × 240, 360, 768, 1280 px × light, dark × PT, EN (16) | `<html lang>` and theme class, no horizontal overflow, no axe violation, screenshot |
| Programs list, unknown program, unknown route at 360 px | axe, overflow, screenshot |
| Phone targets | every visible link and button ≥ 44 × 44 px at 360 px ([WCAG 2.5.5](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)) |
| Keyboard at 360 and 1280 px | Tab through the page: every stop shows a focus ring (outline or ring shadow); the first stop is the skip link, which moves focus to `main` |
| Route change | focus on the new `h1`, `document.title` updated, `?lang=en` kept |
| Language and theme | both switches apply and survive navigation |
| Phone navigation | bottom bar sets `aria-current`; "Mais" opens a Sheet with method, language and theme and closes with Esc; content padding covers the bar |
| Hover | no element on the page is hidden until hovered (every `:hover` rule's elements are visible without it), at 360 and 1280 px |
| Reduced motion | with `prefers-reduced-motion: reduce`, every running animation lasts ≤ 0.01 ms (FUSE `motion.css`) and nothing in `main` is `display: none` |

**Evidence:** 25 tests pass; the suite repeated 5 times in a row passed 125 of 125. Keyboard order captured by the tests:

- 360 px: skip link → ASTAS mark → "Avaliar" → "Mais" → Início → Tópicos → Trabalhos → Mundo.
- 1280 px: skip link → ASTAS logo → sidebar scroll area → Início → Tópicos → Trabalhos → Mundo → Como foi feito → English → Usar tema escuro → "Avaliar os tópicos (5 min)".

The sidebar's scroll area is a focus stop because Reka's ScrollArea makes a scrollable region keyboard-reachable (the axe-core rule `scrollable-region-focusable`); it is library behaviour.

**What failed on the way:** the first runs had test mistakes, not app faults: the theme init script overwrote the stored choice on every navigation; a link name matched "Topics" inside "Rate the topics"; the hover check counted FUSE rules that only raise opacity from 70% to 100%; the expected 404 of an unknown program was taken as a console error. One run out of three had the skip-link test press Tab before the page had loaded; it now waits, and `main` got `tabindex="-1"` so the skip link really moves focus. The `__Host-` cookie on `http://localhost` (E2-07) is not tested here: the admin screens come later.

## E2-11. Mermaid diagrams

`make diagrams` (`scripts/check_mermaid.sh`) renders every `mermaid` block of `README.md` and `docs/` with [mermaid-cli](https://github.com/mermaid-js/mermaid-cli) in the `minlag/mermaid-cli:12.0.1` image (the CLI reports 12.0.0; npm already has 12.2.0, the image tag lags). `mmdc` takes Markdown as input and fails on a parse error.

**Evidence:** 3 diagrams (README flow, `02_architecture.md` class diagram, `03_method.md` OpenAlex bridge) render without errors in 5 s; a deliberately broken diagram (`A -->` with no target) exits 1 with "Parse error on line 4".

On the third review Luiz found the phone header wrapping to two lines at 240 px, the program name shown twice (desktop top bar and `h1`), a gap under the footer on phones and a mark on Início that did not look professional; the screenshot gallery also showed each phone screen twice (top and end of a page that fits one screen). Changes (D89): the program logo moved to the top left of every layout ([NN/g](https://www.nngroup.com/articles/logo-placement-brand-recall/): 39% recall for left-placed logos against 21% for right), ASTAS became a small signature, Início lost its logo, the bottom bar got a fixed height that the content padding matches, and phone screenshots are now one full page each. New e2e check: the phone header is one row (≤ 61 px) at 240 and 360 px. 25 tests pass.

Luiz rejected D89 on the fourth review (D90): the program logo in the header did not make sense, and the acronym and icon-only switching under 360 px was code for little gain. ASTAS returned to the top and the earlier phone header came back (it may wrap at 240 px; the one-row check now runs at 360 px only). On Início the program mark sits on the right of the name in its own colours at 70% opacity and is shown only when a container query finds at least 42 rem, so phones do not show it. The bottom-bar fix and the single name on desktop stay. 25 tests pass.

Fifth review (D91): language and theme became FUSE segmented Toggle Groups (`npx @overclock/fuse-ui@0.8.0 add toggle`; `diff` still reports "Everything is up to date"), the phone header shows the ASTAS logo with its name and no acronym, and the top bars centre the program name only where it fits on one line (pure CSS: it fits at 1280 px; at 240, 360 and 768 px it is not shown). 25 tests pass.
