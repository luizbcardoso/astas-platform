"""Reference prototype (E4-02 to E4-04): choose the right PDF of each record and cut the sections used as LLM context.

Tested on the 244 PPGNano records of data/seed (guide: docs/guides/pdf_extraction/README.md).
Usage: python prototype.py <seed_dir> <output_dir>

Text layers, cheapest first:
  1. PyMuPDF, page by page.
  2. pypdf for the pages PyMuPDF returns empty or garbled (a different parser recovers broken clipping).
  3. Pages that still have no text but have ink are marked "ocr_needed" for a VLM OCR model on the GPU.
Structure, most reliable first: PDF outline, printed table of contents (sumario), heading patterns.
"""
import csv
import io
import json
import re
import sys
import time
import unicodedata
from collections import defaultdict
from contextlib import redirect_stderr
from pathlib import Path

import pymupdf
import pypdf

PARTIAL_NAME = re.compile(r"parcial|incomplet|(^|[_\W])vp([_\W]|$)", re.I)
FULL_NAME = re.compile(r"complet|final|definitiv|integral|sem.?ass|(^|[_\W])vi(a)?([_\W]|$)", re.I)
BAD_CHARS = re.compile(r"[�\x00-\x08\x0b\x0c\x0e-\x1f]")
LETTERS = re.compile(r"[A-Za-zÀ-ÿ]")
LEADER = re.compile(r"(\.{3,}|…{2,}|_{3,}|(\. ){3,})")
SPLIT_LABEL = re.compile(r"^\s*((CAPITULO|CHAPTER)\s+[0-9IVX]+|[0-9]{1,2}\.?)\s*$", re.I)
PAGE_NUMBER = re.compile(r"^\s*([0-9]{1,3}|[ivxlc]{1,6})\s*$", re.I)
TOC_TITLE = re.compile(r"^\s*(SUMARIO|INDICE|CONTENTS|TABLE OF CONTENTS)\s*$")
TOC_ENTRY = re.compile(r"^(?P<title>.+?)\s*(\.{2,}|…+|_{2,}|(\. ){2,}|\s{2,}|\s)\s*(?P<page>[0-9]{1,3})\s*$")
TOC_ENTRY_GLUED = re.compile(r"^(?P<title>.*[A-Za-zÀ-ÿ)])(?P<page>[0-9]{1,3})\s*$")
NUMBERING = re.compile(r"^\s*((CAPITULO|CHAPTER)\s+[0-9IVX]+\s*[-–:.]?\s*|[0-9]+(\.[0-9]+)*\s*[.)\-–]?\s*(?=[A-Z])|[IVX]+\s*[-–.]\s+)", re.I)
CHAPTER_LINE = re.compile(r"^\s*[0-9]{1,2}\s*[.)\-–]?\s*[A-ZÀ-Ý][A-ZÀ-Ý ,:;()\-–/]{3,}$")
INVISIBLE = re.compile("[\u200b\u200c\u200d\ufeff\u00ad]")
SPACING_ACCENTS = {"˜": "\u0303", "´": "\u0301", "`": "\u0300", "ˆ": "\u0302", "¨": "\u0308"}
LATEX_ACCENT = re.compile(r"([˜´`ˆ¨])([A-Za-zı])")
LATEX_CEDILLA = re.compile(r"¸([cC])|([cC])¸")

KINDS = {
    "abstract": re.compile(r"^(ABSTRACT)$"),
    "resumo": re.compile(r"^(RESUMO)$"),
    "introduction": re.compile(r"^(INTRODUCAO|INTRODUCTION|INTRODUCAO GERAL|GENERAL INTRODUCTION)\b"),
    "objectives": re.compile(r"^(OBJETIVOS?|OBJECTIVES?|AIMS?)\b"),
    "methods": re.compile(r"^(METODOLOGIA|MATERIAIS? E METODOS|METODOS|METHODOLOGY|MATERIALS? AND METHODS|METHODS)\b"),
    "results": re.compile(r"^(RESULTADOS|RESULTS|DISCUSSAO|DISCUSSION)\b"),
    "articles": re.compile(r"^(ARTIGO|MANUSCRITO|ARTICLE|MANUSCRIPT|CAPITULO [0-9IVX]+ ?[-–:]? ?(ARTIGO|MANUSCRITO))\b"),
    "conclusion": re.compile(r"^(CONCLUSAO|CONCLUSOES|CONCLUSAO GERAL|CONSIDERACOES FINAIS|CONCLUSOES E PERSPECTIVAS|CONCLUSION|CONCLUSIONS|FINAL CONSIDERATIONS|CONCLUDING REMARKS)\b"),
    "references": re.compile(r"^(REFERENCIAS|REFERENCIAS BIBLIOGRAFICAS|BIBLIOGRAFIA|REFERENCES|BIBLIOGRAPHY)\b"),
    "appendix": re.compile(r"^(APENDICES?|ANEXOS?|APPENDIX|APPENDICES|ANNEX)\b"),
}
CHAPTER_KINDS = ("introduction", "methods", "results", "articles", "conclusion", "references")
ENDING_KINDS = ("references", "conclusion", "methods", "results", "articles")
SPLIT_TOLERANT_KINDS = ("introduction", "conclusion", "references", "resumo", "abstract")


# ---------- text ----------

def cedilla(match):
    return (match.group(1) or match.group(2)) + "\u0327"


def loose_accent(match):
    return match.group(2).replace("ı", "i") + SPACING_ACCENTS[match.group(1)]


def repair_text(text, latex_accents):
    """Loose accents of old LaTeX files (Introdu¸c˜ao -> Introdução), ligatures and invisible characters.

    The LaTeX repair must come before NFKC, because NFKC turns "´" into a space plus a combining accent.
    """
    if latex_accents:
        text = LATEX_CEDILLA.sub(cedilla, text)
        text = LATEX_ACCENT.sub(loose_accent, text)
        text = unicodedata.normalize("NFC", text)
    return INVISIBLE.sub("", unicodedata.normalize("NFKC", text))


def normalize(text):
    text = unicodedata.normalize("NFKD", INVISIBLE.sub("", text))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", text).strip().upper()


def strip_numbering(title):
    return NUMBERING.sub("", title).strip(" .:-–")


def compact(text):
    return re.sub(r"[^A-Z]", "", strip_numbering(normalize(text)))


def kind_of(title):
    clean = strip_numbering(normalize(title))
    for kind, pattern in KINDS.items():
        if pattern.search(clean):
            return kind
    for kind in SPLIT_TOLERANT_KINDS:
        if KINDS[kind].search(compact(title)):
            return kind
    return None


def level_of(title):
    match = re.match(r"^\s*([0-9]+(\.[0-9]+)*)", title)
    return match.group(1).count(".") + 1 if match else 1


def split_lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def page_needs_help(text):
    chars = len(text.strip())
    if chars < 30:
        return True
    return len(BAD_CHARS.findall(text)) / chars > 0.02


def has_ink(page):
    pixmap = page.get_pixmap(dpi=30, colorspace=pymupdf.csGRAY)
    dark = sum(1 for value in pixmap.samples if value < 128)
    return dark / max(len(pixmap.samples), 1) > 0.01


def read_pages(path):
    """Text of each page and how it was read: pymupdf, pypdf, ocr_needed or blank."""
    document = pymupdf.open(path)
    texts = [page.get_text() for page in document]
    sources = ["pymupdf"] * len(texts)
    weak = [index for index, text in enumerate(texts) if page_needs_help(text)]
    if weak:
        with redirect_stderr(io.StringIO()):
            reader = pypdf.PdfReader(path)
            for index in weak:
                try:
                    alternative = reader.pages[index].extract_text() or ""
                except Exception:
                    alternative = ""
                if not page_needs_help(alternative):
                    texts[index] = alternative
                    sources[index] = "pypdf"
                elif has_ink(document[index]):
                    sources[index] = "ocr_needed"
                else:
                    sources[index] = "blank"
    outline = document.get_toc()
    document.close()
    latex_accents = len(LATEX_ACCENT.findall("".join(texts[:30]))) > 20
    return [repair_text(text, latex_accents) for text in texts], sources, outline


# ---------- table of contents ----------

def parse_toc_page(lines):
    entries = []
    buffer = ""
    for line in lines:
        if PAGE_NUMBER.match(line) and buffer:
            candidate = buffer + " " + line
        elif buffer and not re.search(r"\d\s*$", buffer):
            candidate = buffer + " " + line
        else:
            candidate = line
        buffer = ""
        match = TOC_ENTRY.match(candidate) or TOC_ENTRY_GLUED.match(candidate)
        if match and LETTERS.search(match.group("title")):
            title = LEADER.sub("", match.group("title")).strip(" .…_")
            entries.append((title, int(match.group("page"))))
        elif not PAGE_NUMBER.match(line) and (LEADER.search(line) or NUMBERING.match(line)):
            buffer = line
    return entries


def toc_entries(texts):
    """Entries (title, printed page) of the printed table of contents, and the index of its last page."""
    start = None
    for index, text in enumerate(texts[:30]):
        if any(TOC_TITLE.match(normalize(line)) for line in split_lines(text)):
            start = index
            break
    if start is None:
        return [], None
    entries = []
    end = start
    for index in range(start, min(start + 6, len(texts))):
        lines = split_lines(texts[index])
        page_entries = parse_toc_page(lines)
        leader_lines = sum(1 for line in lines if LEADER.search(line))
        looks_like_toc = leader_lines >= 2 or (len(page_entries) >= 3 and len(page_entries) / max(len(lines), 1) >= 0.4)
        if index > start and not looks_like_toc:
            break
        entries.extend(page_entries)
        end = index
    return entries, end


def looks_like_toc_page(lines):
    bare_numbers = sum(1 for line in lines if PAGE_NUMBER.match(line))
    leaders = sum(1 for line in lines if LEADER.search(line))
    return leaders >= 2 or bare_numbers >= 5


# ---------- headings ----------

def heading_matches(candidate, title):
    if LEADER.search(candidate):
        return False
    target = strip_numbering(normalize(title))
    clean = strip_numbering(normalize(candidate))
    if compact(candidate) == compact(title) or clean == target:
        return True
    return clean.startswith(target + " ") and len(candidate) < len(target) + 12


def find_heading(texts, title, first_page, expected=None):
    """(page, line) where the heading ends. Chapter cover pages are used only if nothing better is found."""
    if len(strip_numbering(normalize(title))) < 4:
        return None
    pages = list(range(first_page, len(texts)))
    if expected is not None:
        pages.sort(key=abs_distance_from(expected))
    divider = None
    for page in pages:
        lines = split_lines(texts[page])
        if len(texts[page].strip()) < 150:
            if divider is None and any(compact(line) == compact(title) for line in lines):
                divider = (page, 0)
            continue
        for position, line in enumerate(lines):
            if len(line) > 120:
                continue
            if heading_matches(line, title):
                return page, position
            # a heading split in two lines ("CAPÍTULO 1" / "INTRODUÇÃO", "1" / "INTRODUÇÃO") ends on the second line
            if SPLIT_LABEL.match(line) and position + 1 < len(lines) and heading_matches(line + " " + lines[position + 1], title):
                return page, position + 1
    return divider


def abs_distance_from(expected):
    def distance(page):
        return abs(page - expected)
    return distance


def chapter_headings(texts, first_page):
    """Short, uppercase, top-level numbered lines ("2 REVISÃO BIBLIOGRÁFICA"): chapter boundaries of any kind."""
    found = []
    for page in range(first_page, len(texts)):
        lines = split_lines(texts[page])
        if looks_like_toc_page(lines):
            continue
        for position, line in enumerate(lines):
            if len(line) <= 80 and CHAPTER_LINE.match(line) and not LEADER.search(line):
                found.append((line, page, position))
    return found


# ---------- sections ----------

def cut_sections(texts, located, method):
    located = sorted(located, key=page_and_line)
    preferred_conclusion = None
    for index, (title, page, position) in enumerate(located):
        if kind_of(title) == "conclusion":
            # the general conclusion is the top-level one; "5.10 Conclusões específicas" loses
            if preferred_conclusion is None or level_of(title) <= level_of(located[preferred_conclusion][0]):
                preferred_conclusion = index
    sections = {}
    for index, (title, page, position) in enumerate(located):
        kind = kind_of(title)
        if not kind or kind in sections or (kind == "conclusion" and index != preferred_conclusion):
            continue
        level = level_of(title)
        end_page, end_position = len(texts) - 1, None
        for next_title, next_page, next_position in located[index + 1:]:
            if next_page == page and next_position <= position:
                continue
            if level_of(next_title) <= level or kind_of(next_title) in ENDING_KINDS:
                end_page, end_position = next_page, next_position
                break
        tagged = []
        for current in range(page, end_page + 1):
            lines = split_lines(texts[current])
            begin = position + 1 if current == page else 0
            stop = end_position if current == end_page and end_position is not None else len(lines)
            tagged.extend((current, line) for line in lines[begin:stop] if not PAGE_NUMBER.match(line))
        for index_line in range(3, len(tagged)):
            line = tagged[index_line][1]
            # a references or appendix heading inside the section closes it, even if the outline missed it
            if len(line) < 60 and kind_of(line) in ("references", "appendix") and kind not in ("references", "appendix"):
                tagged = tagged[:index_line]
                break
        last_page = tagged[-1][0] if tagged else page
        sections[kind] = {
            "title": title, "first_page": page + 1, "start_line": position, "last_page": last_page + 1,
            "method": method, "text": "\n".join(line for current, line in tagged).strip(),
        }
    return sections


def join_body(lines):
    """Section text without the bare page numbers of headers and footers."""
    return "\n".join(line for line in lines if not PAGE_NUMBER.match(line))


def page_and_line(item):
    return item[1], item[2]


def sections_from_outline(texts, outline):
    located = []
    for level, title, page in outline:
        if page <= 0:
            continue
        hit = find_heading(texts, title, max(page - 2, 0), page - 1)
        located.append((title, hit[0], hit[1]) if hit else (title, page - 1, 0))
    return cut_sections(texts, located, "outline")


def sections_from_toc(texts, entries, toc_end):
    located = []
    offsets = []
    missing = []
    for title, printed in entries:
        expected = printed + offsets[-1] if offsets else None
        hit = find_heading(texts, title, toc_end + 1, expected)
        if hit:
            offsets.append(hit[0] - printed)
            located.append((title, hit[0], hit[1]))
        else:
            missing.append((title, printed))
    if offsets:
        offset = sorted(offsets)[len(offsets) // 2]
        for title, printed in missing:
            page = printed + offset
            # entries not found in the body still close the previous section, at their expected page
            if toc_end < page < len(texts) and kind_of(title) not in ("resumo", "abstract", "introduction", "objectives", "conclusion"):
                located.append((title, page, 0))
    return cut_sections(texts, located, "toc")


def sections_from_patterns(texts, first_page):
    located = []
    seen = set()
    for page in range(first_page, len(texts)):
        lines = split_lines(texts[page])
        if looks_like_toc_page(lines):
            continue
        for position, line in enumerate(lines):
            if LEADER.search(line) or len(line) > 80:
                continue
            kind = kind_of(line)
            numbered = NUMBERING.match(normalize(line)) is not None
            alone = normalize(line) == strip_numbering(normalize(line)) and position < 6
            if kind and (numbered or alone or line.isupper()) and (kind not in seen or kind == "articles"):
                seen.add(kind)
                located.append((line, page, position))
    known = {(page, position) for title, page, position in located}
    boundaries = [item for item in chapter_headings(texts, first_page) if (item[1], item[2]) not in known]
    return cut_sections(texts, located + boundaries, "pattern")


def front_matter(texts):
    """Resumo and abstract come before the table of contents and are usually not listed in it."""
    found = {}
    for page, text in enumerate(texts[:25]):
        lines = split_lines(text)
        for position, line in enumerate(lines[:6]):
            kind = kind_of(line)
            if kind in ("resumo", "abstract") and kind not in found and compact(line) in ("RESUMO", "ABSTRACT"):
                found[kind] = {
                    "title": line, "first_page": page + 1, "start_line": position, "last_page": page + 1,
                    "method": "front", "text": "\n".join(lines[position + 1:]),
                }
    return found


def trim_by_neighbors(sections, texts, boundaries):
    """A chapter never runs past the next chapter heading, whatever method found it."""
    marks = {(value["first_page"] - 1, value["start_line"]) for kind, value in sections.items() if kind in CHAPTER_KINDS}
    marks |= {(page, position) for title, page, position in boundaries}
    marks = sorted(marks)
    for kind, value in sections.items():
        if kind not in CHAPTER_KINDS:
            continue
        start = (value["first_page"] - 1, value["start_line"])
        later = [mark for mark in marks if mark > start]
        if not later or later[0][0] > value["last_page"] - 1:
            continue
        end_page, end_line = later[0]
        chunks = []
        for page in range(start[0], end_page + 1):
            lines = split_lines(texts[page])
            begin = start[1] + 1 if page == start[0] else 0
            stop = end_line if page == end_page else len(lines)
            chunks.append(join_body(lines[begin:stop]))
        trimmed = "\n".join(chunks).strip()
        if len(trimmed) < len(value["text"]):
            value["text"] = trimmed
            value["last_page"] = end_page + 1
            value["trimmed"] = True


def extract(path):
    start = time.perf_counter()
    texts, sources, outline = read_pages(path)
    entries, toc_end = toc_entries(texts)
    sections = front_matter(texts)
    if len(outline) >= 3:
        for kind, value in sections_from_outline(texts, outline).items():
            sections.setdefault(kind, value)
    if entries:
        for kind, value in sections_from_toc(texts, entries, toc_end).items():
            sections.setdefault(kind, value)
    first_body = toc_end + 1 if toc_end is not None else 0
    for kind, value in sections_from_patterns(texts, first_body).items():
        sections.setdefault(kind, value)
    trim_by_neighbors(sections, texts, chapter_headings(texts, first_body))
    counts = defaultdict(int)
    for source in sources:
        counts[source] += 1
    return {
        "pages": len(texts),
        "chars": sum(len(text) for text in texts),
        "page_sources": dict(counts),
        "outline_entries": len(outline),
        "toc_entries": len(entries),
        "sections": sections,
        "seconds": round(time.perf_counter() - start, 2),
    }


# ---------- version ----------

def name_signal(file_name):
    if PARTIAL_NAME.search(file_name):
        return "partial"
    if FULL_NAME.search(file_name):
        return "full"
    return "neutral"


def completeness(candidate):
    found = ("introduction" in candidate["sections"]) + ("conclusion" in candidate["sections"])
    return found, candidate["chars"]


def choose_version(candidates):
    """The final version: never a partial one when a readable full one exists (decision table in the guide)."""
    readable = [candidate for candidate in candidates if candidate["status"] == "on disk"]
    restricted = [candidate for candidate in candidates if candidate["status"] != "on disk"]
    full = [candidate for candidate in readable if candidate["name_signal"] != "partial"]
    partial = [candidate for candidate in readable if candidate["name_signal"] == "partial"]
    if len(full) == 1:
        chosen, reason = full[0], "only non-partial file"
    elif full:
        chosen = max(full, key=completeness)
        reason = "several non-partial files: kept the one with introduction and conclusion found and the most text"
    elif partial:
        chosen = max(partial, key=completeness)
        reason = "only a partial version is readable" + (" (full version restricted: embargo)" if restricted else "")
    else:
        return None, "no readable PDF"
    others = [candidate for candidate in readable if candidate is not chosen]
    if others and max(candidate["chars"] for candidate in others) > chosen["chars"] * 1.15:
        reason += "; review: another file has more text"
    return chosen, reason


def main(seed_dir, output_dir):
    seed = Path(seed_dir)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    with open(seed / "pdf_downloads.csv") as downloads:
        for row in csv.DictReader(downloads):
            handle = row["handle"].split("/")[-1]
            local = seed / "pdf" / Path(row["path"]).name
            groups[handle].append({
                "file": local.name, "original_name": row["file_name"], "status": row["status"],
                "name_signal": name_signal(row["file_name"]), "path": local,
            })
    decisions = []
    results = {}
    for handle in sorted(groups, key=int):
        candidates = groups[handle]
        for candidate in candidates:
            if candidate["status"] == "on disk":
                candidate.update(extract(candidate["path"]))
        chosen, reason = choose_version(candidates)
        decisions.append({
            "handle": handle,
            "files": " | ".join(f"{c['original_name']} [{c['name_signal']}, {c['status']}, {c.get('pages', '-')} p]" for c in candidates),
            "chosen": chosen["original_name"] if chosen else "",
            "reason": reason,
        })
        if chosen:
            results[handle] = {key: value for key, value in chosen.items() if key != "path"}
            results[handle]["version_reason"] = reason
    with open(output / "version_decisions.csv", "w", newline="") as decision_file:
        writer = csv.DictWriter(decision_file, fieldnames=["handle", "files", "chosen", "reason"])
        writer.writeheader()
        writer.writerows(decisions)
    with open(output / "extraction.json", "w") as result_file:
        json.dump(results, result_file, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
