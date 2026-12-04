"""E4-04: tokens per section with the Qwen3 tokenizer, and whether the LLM context fits strategy S1 (D53).

The tokenizer file is read once from Hugging Face at a pinned revision and kept in `models/`. S1 sends resumo,
abstract, introduction and conclusion in one 16K call; part of the window is kept for the prompt and the answer.
"""
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session
from tokenizers import Tokenizer

from core.db.models import Paper, PaperSection, Program

REVISION = "40c069824f4251a91eefaf281ebe4c544efd3e18"  # Qwen/Qwen3-14B, 2025-07-26
URL = f"https://huggingface.co/Qwen/Qwen3-14B/resolve/{REVISION}/tokenizer.json"
MODELS = Path("models")
S1_WINDOW = 16_384
S1_RESERVE = 4_096  # prompt and JSON answer; the real figure is set in the calibration (E5-04a)
CONTEXT_KINDS = ("resumo", "abstract", "introduction", "conclusion")


def tokenizer(client: httpx.Client, models: Path = MODELS) -> Tokenizer:
    path = models / "qwen3" / REVISION / "tokenizer.json"
    if not path.exists():
        response = client.get(URL)
        response.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(".part")
        partial.write_bytes(response.content)
        partial.replace(path)
    return Tokenizer.from_file(str(path))


def count(model: Tokenizer, text: str | None) -> int:
    return len(model.encode(text, add_special_tokens=False).ids) if text else 0


def distribution(values: list[int]) -> dict[str, float | int] | None:
    if not values:
        return None
    ordered = sorted(values)
    return {"n": len(ordered), "min": ordered[0], "median": statistics.median(ordered),
            "p95": ordered[min(len(ordered) - 1, round(0.95 * (len(ordered) - 1)))], "max": ordered[-1]}


def run(session: Session, model: Tokenizer) -> dict[str, Any]:
    """Stores `tokens` on every section of the programs marked to process and reports the S1 fit."""
    rows = session.execute(select(PaperSection, Paper.handle).join(Paper, Paper.id == PaperSection.paper_id)
                           .join(Program, Program.id == Paper.program_id).where(Program.process_enabled)).all()
    per_kind: dict[str, list[int]] = defaultdict(list)
    context: dict[str, int] = defaultdict(int)
    chars: dict[str, int] = defaultdict(int)
    for section, handle in rows:
        section.tokens = count(model, section.text)
        per_kind[section.kind].append(section.tokens)
        if section.kind in CONTEXT_KINDS:
            context[handle] += section.tokens
            chars[handle] += section.char_count
    budget = S1_WINDOW - S1_RESERVE
    return {
        "tokens_per_kind": {kind: distribution(values) for kind, values in per_kind.items()},
        "context": distribution(list(context.values())),
        "chars_per_token": round(sum(chars.values()) / max(sum(context.values()), 1), 2),
        "s1": {"window": S1_WINDOW, "reserve": S1_RESERVE, "budget": budget,
               "over_budget": sorted(handle for handle, tokens in context.items() if tokens > budget),
               "over_window": sorted(handle for handle, tokens in context.items() if tokens > S1_WINDOW)},
    }
