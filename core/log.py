"""One JSON line per relevant action on stdout: `action`, `metric`, `seconds` (NFR12)."""
import json
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

SECRET_WORDS = ("password", "token", "secret", "api_key", "cookie")


def redact(fields: dict[str, Any]) -> dict[str, Any]:
    return {name: "***" if any(word in name.lower() for word in SECRET_WORDS) else value
            for name, value in fields.items()}


def log_event(action: str, metric: dict[str, Any] | None = None, seconds: float | None = None,
              sink: Callable[[str], None] | None = None, **fields: Any) -> str:
    record = {
        "time": datetime.now(UTC).isoformat(timespec="milliseconds"),
        "action": action,
        "metric": redact(metric or {}),
        "seconds": None if seconds is None else round(seconds, 3),
        **redact(fields),
    }
    line = json.dumps(record, ensure_ascii=False, default=str)
    sys.stdout.write(line + "\n")
    sys.stdout.flush()
    if sink:
        sink(line)
    return line


@contextmanager
def timed(action: str, sink: Callable[[str], None] | None = None, **fields: Any) -> Iterator[dict[str, Any]]:
    """Logs the action with its duration; the caller fills the yielded dict with metrics."""
    metric: dict[str, Any] = {}
    start = time.perf_counter()
    try:
        yield metric
    except Exception as error:
        log_event(action, metric, time.perf_counter() - start, sink, status="error",
                  error=f"{type(error).__name__}: {error}", **fields)
        raise
    log_event(action, metric, time.perf_counter() - start, sink, status="ok", **fields)
