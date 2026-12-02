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
