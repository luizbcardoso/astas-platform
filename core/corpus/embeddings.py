"""E4-07: BGE-M3 embeddings in pgvector for the texts available now (`03_method.md`, inputs A and B).

A: English title, abstract and keywords (Paper 2 baseline); works without an English abstract wait for the AI
translations of stage 5. B: Portuguese resumo, introduction and conclusion from the PDF (D70). BGE-M3 reads up to
8192 tokens, so a longer text is cut into windows of that size and their normalised vectors are averaged.
"""
import math
from collections.abc import Callable, Sequence
from typing import Any, Protocol

from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from core.db.models import Embedding, Paper, PaperSection, Program

MODEL = "bge-m3"
REPOSITORY = "BAAI/bge-m3"
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"  # 2024-07-03
DIMENSIONS = 1024
MAX_TOKENS = 8192
B_KINDS = ("resumo", "introduction", "conclusion")


class Encoder(Protocol):
    def windows(self, text: str) -> list[str]: ...

    def encode(self, texts: Sequence[str]) -> list[list[float]]: ...


class BgeM3:
    """Sentence Transformers on the GPU, half precision; imported only in the GPU worker."""

    def __init__(self, cache: str = "models/huggingface") -> None:
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(REPOSITORY, revision=REVISION, cache_folder=cache, device="cuda",
                                         model_kwargs={"torch_dtype": "float16"})
        self.model.max_seq_length = MAX_TOKENS

    def windows(self, text: str) -> list[str]:
        tokenizer = self.model.tokenizer
        ids = tokenizer(text, add_special_tokens=False)["input_ids"]
        size = MAX_TOKENS - 2  # room for the start and end tokens
        return [tokenizer.decode(ids[start:start + size]) for start in range(0, max(len(ids), 1), size)]

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        vectors = self.model.encode(list(texts), batch_size=1, normalize_embeddings=True, convert_to_numpy=True)
        return [vector.tolist() for vector in vectors]


def mean_normalised(vectors: list[list[float]]) -> list[float]:
    mean = [sum(values) / len(vectors) for values in zip(*vectors, strict=True)]
    norm = math.sqrt(sum(value * value for value in mean)) or 1.0
    return [value / norm for value in mean]


def input_a(paper: Paper) -> str | None:
    if not paper.abstract_en:
        return None
    parts = [paper.title_en, paper.abstract_en, "; ".join(paper.keywords_en or [])]
    return "\n\n".join(part for part in parts if part)


def input_b(found: dict[str, PaperSection]) -> str | None:
    parts = [found[kind].text for kind in B_KINDS if kind in found and found[kind].status != "omitted"]
    return "\n\n".join(part for part in parts if part) or None


def embed(encoder: Encoder, content: str) -> tuple[list[float], int]:
    windows = encoder.windows(content)
    return mean_normalised(encoder.encode(windows)), len(windows)


def run(session: Session, encoder: Encoder, on_paper: Callable[[int, int], None] | None = None) -> dict[str, Any]:
    papers = session.scalars(select(Paper).join(Program, Program.id == Paper.program_id)
                             .where(Program.process_enabled).order_by(Paper.id)).all()
    found: dict[int, dict[str, PaperSection]] = {}
    for section in session.scalars(select(PaperSection).where(PaperSection.paper_id.in_([p.id for p in papers]))):
        found.setdefault(section.paper_id, {})[section.kind] = section
    session.execute(delete(Embedding).where(Embedding.model == MODEL,
                                            Embedding.paper_id.in_([p.id for p in papers])))
    counts = {"A": 0, "B": 0}
    skipped: dict[str, list[str]] = {"A": [], "B": []}
    windowed = 0
    for index, paper in enumerate(papers, start=1):
        if on_paper:
            on_paper(index, len(papers))
        for name, content in (("A", input_a(paper)), ("B", input_b(found.get(paper.id, {})))):
            if content is None:
                skipped[name].append(paper.handle)
                continue
            vector, windows = embed(encoder, content)
            windowed += windows > 1
            session.add(Embedding(paper_id=paper.id, model=MODEL, input=name, vector=vector))
            counts[name] += 1
    session.flush()
    return {"model": MODEL, "revision": REVISION, "embedded": counts, "skipped": skipped,
            "texts_over_8192_tokens": windowed}


NEIGHBOURS = (
    "SELECT p.handle, round((e.vector::vector(1024) <=> q.vector::vector(1024))::numeric, 4) "
    "FROM work.embedding e JOIN work.paper p ON p.id = e.paper_id, "
    "(SELECT e2.vector FROM work.embedding e2 JOIN work.paper p2 ON p2.id = e2.paper_id "
    " WHERE p2.handle = :handle AND e2.model = :model AND e2.input = :input) q "
    "WHERE e.model = :model AND e.input = :input AND p.handle <> :handle "
    "ORDER BY e.vector::vector(1024) <=> q.vector::vector(1024) LIMIT :k")


def neighbours(session: Session, handle: str, input_name: str, k: int = 5) -> list[tuple[str, float]]:
    """The k works nearest to `handle` by cosine distance, through the model's HNSW index."""
    rows = session.execute(text(NEIGHBOURS), {"handle": handle, "model": MODEL, "input": input_name, "k": k}).all()
    return [(row[0], float(row[1])) for row in rows]
