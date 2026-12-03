"""E4-07: inputs A and B, windows over 8192 tokens averaged, vectors in pgvector and nearest neighbours.

A fake encoder stands for BGE-M3 (the model runs only in the GPU worker): each topic word is one axis.
"""
from collections.abc import Sequence

import pytest
from sqlalchemy import select

from core.corpus import embeddings
from core.data.programs import by_collection, sync_programs
from core.db.models import Embedding, Paper, PaperFile, PaperSection

AXES = ("prata", "ouro", "grafeno")


class Fake:
    def __init__(self, window_words: int = 1000) -> None:
        self.window_words = window_words

    def windows(self, text: str) -> list[str]:
        words = text.split()
        return [" ".join(words[i:i + self.window_words]) for i in range(0, len(words), self.window_words)]

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            vector = [float(text.count(axis)) + 0.01 for axis in AXES] + [0.0] * (embeddings.DIMENSIONS - 3)
            norm = sum(value * value for value in vector) ** 0.5
            vectors.append([value / norm for value in vector])
        return vectors


def test_mean_of_windows_is_normalised():
    assert embeddings.mean_normalised([[1.0, 0.0], [0.0, 1.0]]) == pytest.approx([2 ** -0.5, 2 ** -0.5])
    vector, windows = embeddings.embed(Fake(window_words=2), "prata prata ouro ouro")
    assert windows == 2 and abs(sum(v * v for v in vector) - 1) < 1e-9


def add(db, program, number, abstract_en, resumo, status="found"):
    paper = Paper(program_id=program.id, handle=f"UFN-BDTD/{number}", oai_identifier=f"oai:x:{number}", title="T",
                  title_en="Title", abstract_en=abstract_en, keywords_en=["nano"])
    db.add(paper)
    db.flush()
    pdf = PaperFile(paper_id=paper.id, original_name="x.pdf", access_status="on_disk", name_signal="neutral")
    db.add(pdf)
    db.flush()
    db.add(PaperSection(paper_id=paper.id, file_id=pdf.id, kind="resumo", status=status, text=resumo))
    return paper


def test_inputs_are_embedded_and_neighbours_found_through_the_index(db):
    sync_programs(db)
    program = by_collection(db)["280"]
    program.process_enabled = True
    add(db, program, 919, "silver prata prata", "prata prata nanopartículas")
    add(db, program, 1319, "silver prata", "prata e mais prata")
    add(db, program, 500, "gold ouro", "ouro ouro")
    add(db, program, 501, None, "grafeno", status="omitted")
    db.flush()
    seen = []
    report = embeddings.run(db, Fake(), lambda done, total: seen.append((done, total)))
    assert seen[-1] == (4, 4)
    assert report["embedded"] == {"A": 3, "B": 3}
    assert report["skipped"] == {"A": ["UFN-BDTD/501"], "B": ["UFN-BDTD/501"]}
    assert db.scalar(select(Embedding.input).where(Embedding.input == "A").limit(1)) == "A"
    nearest = embeddings.neighbours(db, "UFN-BDTD/919", "B", k=2)
    assert [handle for handle, _ in nearest] == ["UFN-BDTD/1319", "UFN-BDTD/500"]
    assert nearest[0][1] < 0.01
    assert embeddings.run(db, Fake())["embedded"] == {"A": 3, "B": 3}
    assert len(db.scalars(select(Embedding)).all()) == 6


def test_input_a_needs_the_english_abstract():
    paper = Paper(handle="x", title="T", title_en=None, abstract_en="Abstract.", keywords_en=["a", "b"])
    assert embeddings.input_a(paper) == "Abstract.\n\na; b"
    assert embeddings.input_a(Paper(handle="y", title="T", abstract_en=None)) is None
