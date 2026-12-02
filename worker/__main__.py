import json
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from core.config import ConfigError, get_settings

ALIVE_FILE = Path("/tmp/worker-alive")  # noqa: S108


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
        return json.load(response)["version"]


def check() -> int:
    report = gpu_report()
    try:
        report["ollama"] = ollama_version(get_settings().ollama_url)
    except OSError as error:
        report["ollama"] = f"unreachable: {error}"
    print(json.dumps(report))
    return 0


def run() -> int:
    while True:
        ALIVE_FILE.touch()
        time.sleep(5)


def healthy() -> int:
    return 0 if ALIVE_FILE.exists() and time.time() - ALIVE_FILE.stat().st_mtime < 30 else 1


COMMANDS = {"check": check, "run": run, "healthy": healthy}

if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "run"
    if command != "healthy":
        try:
            get_settings()
        except ConfigError as error:
            sys.exit(str(error))
    sys.exit(COMMANDS[command]())
