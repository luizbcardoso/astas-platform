"""E4-02, D70: sections of a work from its own structure (`docs/guides/pdf_extraction/README.md`).

Sources, most reliable first: the PDF outline, the printed table of contents, heading patterns; resumo and abstract
from the pages before the table of contents. Pages are 0-based inside this module and 1-based in its output.
"""
import re
from dataclasses import dataclass
from typing import NamedTuple

from core.corpus.text import PAGE_NUMBER, compact, kind_of, level_of, normalize, split_lines, strip_numbering

MIN_OUTLINE_ENTRIES = 3
LEADER = re.compile(r"(\.{3,}|…{2,}|_{3,}|(\. ){3,})")
SPLIT_LABEL = re.compile(r"^\s*((CAP[IÍ]TULO|CHAPTER)\s+[0-9IVX]+|[0-9]{1,2}\.?)\s*$", re.IGNORECASE)
COVER_PAGE_CHARS = 150  # a page this short holding only a title is a chapter cover
HEADING_MAX_CHARS = 120
CLOSING_HEADING_MAX_CHARS = 60
CLOSING_KINDS = ("references", "appendix")
ENDING_KINDS = ("references", "conclusion", "methods", "results", "articles")
SECTION_KINDS = ("resumo", "abstract", "introduction", "objectives", "methods", "results", "articles", "conclusion",
                 "references")


class Heading(NamedTuple):
    title: str
    page: int
    line: int


@dataclass
class Section:
    kind: str
    title: str
    first_page: int
    last_page: int
    method: str
    text: str
    start_line: int = 0


def heading_matches(candidate: str, title: str) -> bool:
    if LEADER.search(candidate):
        return False
    target, clean = strip_numbering(normalize(title)), strip_numbering(normalize(candidate))
    if compact(candidate) == compact(title) or clean == target:
        return True
    return clean.startswith(target + " ") and len(candidate) < len(target) + 12


def find_heading(texts: list[str], title: str, first_page: int, expected: int | None = None) -> tuple[int, int] | None:
    """(page, line) where the heading ends, searching near `expected` first. A heading split over two lines
    ("CAPÍTULO 1" / "Introdução") ends on the second; a chapter cover page is used only if nothing else is found."""
    if len(strip_numbering(normalize(title))) < 4:
        return None
    pages = sorted(range(first_page, len(texts)), key=lambda page: abs(page - expected) if expected is not None else 0)
    cover = None
    for page in pages:
        lines = split_lines(texts[page])
        if len(texts[page].strip()) < COVER_PAGE_CHARS:
            if cover is None and any(compact(line) == compact(title) for line in lines):
                cover = (page, 0)
            continue
        for position, line in enumerate(lines):
            if len(line) > HEADING_MAX_CHARS:
                continue
            if heading_matches(line, title):
                return page, position
            if SPLIT_LABEL.match(line) and position + 1 < len(lines) \
                    and heading_matches(f"{line} {lines[position + 1]}", title):
                return page, position + 1
    return cover


def body(texts: list[str], start: tuple[int, int], end: tuple[int, int | None]) -> list[tuple[int, str]]:
    """(page, line) pairs after the heading at `start` and before `end`, without bare page numbers."""
    tagged: list[tuple[int, str]] = []
    for page in range(start[0], end[0] + 1):
        lines = split_lines(texts[page])
        begin = start[1] + 1 if page == start[0] else 0
        stop = end[1] if page == end[0] and end[1] is not None else len(lines)
        tagged.extend((page, line) for line in lines[begin:stop] if not PAGE_NUMBER.match(line))
    return tagged


def closed_early(tagged: list[tuple[int, str]], kind: str) -> list[tuple[int, str]]:
    """A references or appendix heading inside a section closes it, even when the structure missed it."""
    if kind in CLOSING_KINDS:
        return tagged
    for index in range(3, len(tagged)):
        line = tagged[index][1]
        if len(line) < CLOSING_HEADING_MAX_CHARS and kind_of(line) in CLOSING_KINDS:
            return tagged[:index]
    return tagged


def general_conclusion(located: list[Heading]) -> int | None:
    """The top-level conclusion wins: "5 CONCLUSÕES" over "5.10 Conclusões específicas"."""
    chosen = None
    for index, heading in enumerate(located):
        if kind_of(heading.title) == "conclusion" and (
                chosen is None or level_of(heading.title) <= level_of(located[chosen].title)):
            chosen = index
    return chosen


def cut(texts: list[str], located: list[Heading], method: str) -> dict[str, Section]:
    """Each kind's first heading runs to the next heading of the same or a higher level, or of an ending kind."""
    located = sorted(located, key=lambda heading: (heading.page, heading.line))
    conclusion = general_conclusion(located)
    sections: dict[str, Section] = {}
    for index, heading in enumerate(located):
        kind = kind_of(heading.title)
        if not kind or kind in sections or (kind == "conclusion" and index != conclusion):
            continue
        level = level_of(heading.title)
        end: tuple[int, int | None] = (len(texts) - 1, None)
        for following in located[index + 1:]:
            if following.page == heading.page and following.line <= heading.line:
                continue
            if level_of(following.title) <= level or kind_of(following.title) in ENDING_KINDS:
                end = (following.page, following.line)
                break
        tagged = closed_early(body(texts, (heading.page, heading.line), end), kind)
        sections[kind] = Section(kind, heading.title, heading.page + 1, (tagged[-1][0] if tagged else heading.page) + 1,
                                 method, "\n".join(line for _, line in tagged).strip(), heading.line)
    return sections


def from_outline(texts: list[str], outline: list[list]) -> dict[str, Section]:
    """PDF bookmarks give each title and its page; the heading line is searched from one page before."""
    located = []
    for _level, title, page in outline:
        if page <= 0:
            continue
        hit = find_heading(texts, title, max(page - 2, 0), page - 1)
        located.append(Heading(title, *hit) if hit else Heading(title, page - 1, 0))
    return cut(texts, located, "outline")


def extract(texts: list[str], outline: list[list]) -> dict[str, Section]:
    sections: dict[str, Section] = {}
    if len(outline) >= MIN_OUTLINE_ENTRIES:
        for kind, section in from_outline(texts, outline).items():
            sections.setdefault(kind, section)
    return {kind: section for kind, section in sections.items() if kind in SECTION_KINDS}
