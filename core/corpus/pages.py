"""E4-02, D70: the text of each page, cheapest reader first (`docs/guides/pdf_extraction/README.md`).

1. PyMuPDF for every page.
2. pypdf for the pages PyMuPDF returns short or garbled (another parser recovers broken clipping).
3. A page still without text but with ink is `ocr_needed`; without ink it is `blank`. Both keep only a short clean
   line (a chapter title on its own page), never garbled text; OCR runs later, only for context pages (E4-05).
"""
import logging
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

import pymupdf
import pypdf
from pypdf.errors import DependencyError, PyPdfError

from core.corpus.text import latex_accents, repair
from core.log import log_event

MIN_CHARS = 30
MAX_BAD_RATIO = 0.02
INK_DPI = 30
INK_RATIO = 0.01
DARK = 128
BAD_CHARS = re.compile(r"[�\x00-\x08\x0b\x0c\x0e-\x1f]")

logging.getLogger("pypdf").setLevel(logging.ERROR)  # its warnings on broken streams flood the job log


@dataclass
class Pages:
    texts: list[str]
    sources: list[str]
    outline: list[list] = field(default_factory=list)

    @property
    def chars(self) -> int:
        return sum(len(text) for text in self.texts)

    @property
    def visible_chars(self) -> int:
        return sum(len("".join(text.split())) for text in self.texts)

    def source_summary(self) -> dict[str, object]:
        """Counts per reader and, for the pages not read by PyMuPDF, the reader of each (1-based page)."""
        other = {str(index + 1): source for index, source in enumerate(self.sources) if source != "pymupdf"}
        return {"counts": dict(Counter(self.sources)), "pages": other}


def needs_help(text: str) -> bool:
    chars = len(text.strip())
    return chars < MIN_CHARS or len(BAD_CHARS.findall(text)) / chars > MAX_BAD_RATIO


def has_ink(page: pymupdf.Page) -> bool:
    pixmap = page.get_pixmap(dpi=INK_DPI, colorspace=pymupdf.csGRAY)
    samples = pixmap.samples
    return sum(1 for value in samples if value < DARK) / max(len(samples), 1) > INK_RATIO


def layer(text: str, alternative: Callable[[], str], ink: Callable[[], bool]) -> tuple[str, str]:
    """(text, source) of one page through the three layers; the later readers run only when needed."""
    if not needs_help(text):
        return text, "pymupdf"
    second = alternative()
    if not needs_help(second):
        return second, "pypdf"
    kept = text if not BAD_CHARS.search(text) else ""  # a short clean line (a chapter title) stays; garbage does not
    return kept, "ocr_needed" if ink() else "blank"


def pypdf_page(reader: pypdf.PdfReader | None, index: int, path: Path) -> str:
    if reader is None:
        return ""
    try:
        return reader.pages[index].extract_text() or ""
    except (PyPdfError, DependencyError) as error:
        log_event("extract.pypdf_page_failed", file=path.name, page=index + 1, error=str(error))
        return ""


def second_reader(path: Path) -> pypdf.PdfReader | None:
    try:
        return pypdf.PdfReader(path)
    except (PyPdfError, DependencyError) as error:
        log_event("extract.pypdf_open_failed", file=path.name, error=str(error))
        return None


def read(path: Path) -> Pages:
    with pymupdf.open(path) as document:
        first = [page.get_text() for page in document]
        reader = second_reader(path) if any(needs_help(text) for text in first) else None
        texts, sources = [], []
        for index, text in enumerate(first):
            result, source = layer(text, partial(pypdf_page, reader, index, path), partial(has_ink, document[index]))
            texts.append(result)
            sources.append(source)
        outline = document.get_toc()
    loose = latex_accents(texts)
    return Pages([repair(text, loose) for text in texts], sources, outline)
