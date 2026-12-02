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
