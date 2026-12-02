import sys

from fastapi import FastAPI

from core.config import ConfigError, get_settings

try:
    settings = get_settings()
except ConfigError as error:
    sys.exit(str(error))

app = FastAPI(title="ASTAS", docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
