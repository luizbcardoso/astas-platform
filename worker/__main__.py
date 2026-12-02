"""Worker and CLI: `python -m worker run | enqueue KIND [--params JSON] | cancel ID | list | check | healthy`."""
import argparse
import json
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from sqlalchemy import text

from core.config import ConfigError, get_settings
from core.db.session import get_engine
from core.jobs import enqueue, request_cancel, run_once
from core.log import log_event
from worker.handlers import HANDLERS

ALIVE_FILE = Path("/tmp/worker-alive")  # noqa: S108
POLL_SECONDS = 2


def gpu_report() -> dict:
    report: dict = {"nvidia_smi": None, "torch_cuda": None}
    if shutil.which("nvidia-smi"):
        query = ["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"]
        report["nvidia_smi"] = subprocess.run(query, capture_output=True, text=True, check=False).stdout.strip()  # noqa: S603
    try:
        import torch
    except ImportError:
        return report
    report["torch"] = torch.__version__
    report["torch_cuda"] = torch.cuda.is_available()
    if report["torch_cuda"]:
        report["torch_device"] = torch.cuda.get_device_name(0)
    return report


def ollama_version(url: str) -> str:
    with urllib.request.urlopen(f"{url}/api/version", timeout=5) as response:  # noqa: S310
        return str(json.load(response)["version"])


def check(_: argparse.Namespace) -> int:
    report = gpu_report()
    try:
        report["ollama"] = ollama_version(get_settings().ollama_url)
    except OSError as error:
        report["ollama"] = f"unreachable: {error}"
    print(json.dumps(report))
    return 0


def run(_: argparse.Namespace) -> int:
    name = socket.gethostname()
    log_event("worker.started", worker=name, kinds=sorted(HANDLERS))
    while True:
        ALIVE_FILE.touch()
        if run_once(get_engine(), name, HANDLERS) is None:
            time.sleep(POLL_SECONDS)


def healthy(_: argparse.Namespace) -> int:
    return 0 if ALIVE_FILE.exists() and time.time() - ALIVE_FILE.stat().st_mtime < 30 else 1


def enqueue_command(arguments: argparse.Namespace) -> int:
    if arguments.kind not in HANDLERS:
        sys.exit(f"Unknown job kind {arguments.kind!r}; known: {', '.join(sorted(HANDLERS))}")
    print(enqueue(get_engine(), arguments.kind, json.loads(arguments.params)))
    return 0


def cancel_command(arguments: argparse.Namespace) -> int:
    status = request_cancel(get_engine(), arguments.id)
    print(status or "not queued or running")
    return 0 if status else 1


def list_command(arguments: argparse.Namespace) -> int:
    with get_engine().connect() as connection:
        rows = connection.execute(text(
            "SELECT id, kind, status, round(progress::numeric, 2), attempts, created_at, finished_at "
            "FROM work.job ORDER BY id DESC LIMIT :n"), {"n": arguments.limit}).all()
    for row in rows:
        print("\t".join("" if value is None else str(value) for value in row))
    return 0


def parser() -> argparse.ArgumentParser:
    main = argparse.ArgumentParser(prog="python -m worker")
    commands = main.add_subparsers(dest="command", required=True)
    commands.add_parser("run").set_defaults(handler=run)
    commands.add_parser("check").set_defaults(handler=check)
    commands.add_parser("healthy").set_defaults(handler=healthy)
    add = commands.add_parser("enqueue")
    add.add_argument("kind")
    add.add_argument("--params", default="{}")
    add.set_defaults(handler=enqueue_command)
    stop = commands.add_parser("cancel")
    stop.add_argument("id", type=int)
    stop.set_defaults(handler=cancel_command)
    listing = commands.add_parser("list")
    listing.add_argument("--limit", type=int, default=20)
    listing.set_defaults(handler=list_command)
    return main


def main(argv: list[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    if arguments.command != "healthy":
        try:
            get_settings()
        except ConfigError as error:
            sys.exit(str(error))
    code: int = arguments.handler(arguments)
    return code


if __name__ == "__main__":
    sys.exit(main())
