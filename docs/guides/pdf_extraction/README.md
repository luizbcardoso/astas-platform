# Guide: PDF text extraction for the LLM context (E4-01 to E4-05)

Tested 2026-12-01 on the 244 PPGNano works (`data/seed/pdf`, 282 PDFs). Reference code: [`prototype.py`](prototype.py); chosen versions: [`versions.md`](versions.md). The agent ports this into the worker with tests; it does not import the prototype.

## Summary

- **Direct extraction with a fallback cascade:** text straight from the PDF, in Python, on the CPU. Only failing pages go to a second reader and, if still failing, to OCR.
- **Structure from the work itself:** sections come from the PDF outline and the printed table of contents, not from a layout model.

| Item | Result |
|---|---|
| Introduction found | **244 of 244** |
| Conclusion found | **243 of 244** (the missing one is a partial version) |
| Resumo / abstract | 242 / 236 |
| Time | 0.65 s per work on CPU, 2 min 39 s for all 244 (Docling on GPU: ~18 s per work) |
| Pages read by PyMuPDF | 23,341 |
| Pages recovered by pypdf | 71, in 3 works |
| Pages that would need OCR | 92, in 45 works, almost all annexes and covers |
| Introduction size (full versions) | median 6.5k characters, 2.1k–23k |
| Conclusion size (full versions) | median 2.5k characters, 0.6k–19k |
| Resumo + abstract + introduction + conclusion | median 14.6k characters, p95 23k, max 34k |

At ~3.5–4 characters per token in Portuguese (to measure with the Qwen3 tokenizer in E4-04), the largest context is ~9k tokens and the median ~4k: it fits strategy S1's 16K (D53) without retrieval. Docling is not the base: it misread headings and is ~30× slower (`../docling_docker.md`).

## Version choice (before extraction, D71)

TEDE may hold more than one PDF per work in xoai's `ORIGINAL` bundle (47 records in PPGNano; in 9 the full one is embargoed). Rule:
1. **Blocked:** a file that does not come back as PDF (TEDE returns its login page) is the embargoed version (`dc.rights = "Acesso Embargado"`); recorded, not used.
2. **Partial by name:** `parcial`, `incomplet` or `_vp`; `_vi`/`_via` is the full version.
3. **One non-partial file:** chosen.
4. **Several non-partial files:** keep the one with introduction and conclusion found and the most text (record 1217: `_TEDE.pdf` 41 pages vs `_SemAssinaturas.pdf` 59; the latter).
5. **Only partial:** use it and flag the work `partial_only` (12 works: 9 with the full version embargoed, 3 with only a partial on TEDE).
6. **Review:** if another non-partial file has 15% more text than the chosen one, the case goes to admin review.

Result: 231 works with one non-partial version, 1 with two, 12 partial only. Partial versions keep the headings and blank the pages, so a section may exist but be empty (1447, 1456, 1468): recorded as `omitted`, not as an error; the context then uses resumo, abstract and introduction. TEDE also stores DSpace's own extracted text (`TEXT` bundle, `.pdf.txt`), a free extra check.

## The algorithm

### 1. Text per page, in layers

| Layer | When | Tool |
|---|---|---|
| 1 | Always | [PyMuPDF](https://pymupdf.readthedocs.io/) `page.get_text()` |
| 2 | Under 30 characters or over 2% invalid characters (`�`, control) | [pypdf](https://pypdf.readthedocs.io/) `page.extract_text()` |
| 3 | Layer 2 failed and the page has ink (over 1% dark pixels at 30 dpi) | marked `ocr_needed` |
| — | No text and no ink | `blank` |

This is the pattern the [PyMuPDF FAQ](https://pymupdf.readthedocs.io/en/latest/faq/index.html) recommends (OCR only where text fails); it also warns that a length-only filter is not enough, hence the ink test.

**Text repairs on every page:** ligatures (`ﬁ` → `fi`) by NFKC; zero-width characters and soft hyphens removed; loose accents of old LaTeX files (`Introdu¸c˜ao` → `Introdução`) only when the document has over 20 of them, and **before** NFKC, which turns `´` into a space plus a combining accent.

### 2. Sections, most reliable source first

| Source | Works (introduction) | How |
|---|---|---|
| PDF outline | 17 | `doc.get_toc()` with ≥ 3 entries |
| Printed table of contents | 215 | Page with "SUMÁRIO", "ÍNDICE" or "CONTENTS" in the first 30; "title … page" lines; each title searched in the body |
| Heading patterns | 12 | Short numbered or uppercase lines matching a section kind |
| Before the table of contents | 242 (resumo) | "RESUMO" and "ABSTRACT" at the top of one of the first 25 pages |

**Rules that made the difference:**
- Printed page → PDF page by an offset: the median over found titles. Titles not found still close the previous section.
- Titles compared without accents and numbering and, if needed, letters only ("INTRODUÇ ÃO" = "INTRODUÇÃO").
- Headings split over two lines ("CAPÍTULO 1" / "Introdução", "1" / "INTRODUÇÃO"): the section starts after the second line.
- Chapter cover pages (only "Introdução" on the page) are used only if the real heading is not found.
- Among several conclusions, the top-level one wins ("5 CONCLUSÕES" over "5.10 Conclusões específicas").
- A section ends at the next heading of the same or higher level, at any chapter heading ("2 REVISÃO BIBLIOGRÁFICA"), or at a references or appendix heading inside the text.
- Bare page numbers are dropped from section text.

### 3. Output per work

Per section (resumo, abstract, introduction, objectives, methods, results, articles, conclusion, references): title found, first and last page, source (`outline`, `toc`, `pattern`, `front`) and text. Per work: pages per layer, version reason, time. **Automatic size check:** introduction 1.5k–40k characters, conclusion 300–20k; anything outside goes to review.

## Case catalogue (282 PDFs; numbers are example handles)

| Group | How many | Example | Treatment |
|---|---|---|---|
| Normal: dotted table of contents, numbered headings | most (215) | 283, 998 | Table of contents |
| PDF outline | 17 | 1470, 1491 | Outline |
| No dot leaders, or page glued to the title ("1.1 JUSTIFICATIVA23") | few | 945 | Tolerant parsing; chapter headings as limits |
| Page number on the next line | several | 321 | Lines joined |
| Varied numbering: "1-", "1.", "1)", "1–", "1INTRODUÇÃO", "Capítulo 1:" | several | 306, 308, 332, 945, 321 | Tolerant numbering pattern |
| Invisible characters in titles | 5 | 1470 | Removed |
| Ligatures | 9 | 292 | NFKC |
| Loose LaTeX accents | 4 | 292, 320, 353, 570 | Repaired before NFKC |
| Text PyMuPDF cannot read but that exists | 1 (62 pages) | 1202 | pypdf recovers it, no OCR |
| Chapter cover pages | several | 282, 321, 475 | Ignored when the real heading exists |
| Thesis by articles | 30 | 1105, 1394 | Kind `articles`; general introduction and conclusion still found |
| Work in English | some | 1165 | English titles in the section kinds |
| Partial only (embargo) | 12 | 1393, 1447, 1498 | `partial_only`; empty sections `omitted` |
| Two non-partial versions | 1 | 1217 | Most complete |
| Image-only pages | 92 pages, 45 works | 281, 327, 477 | Scanned annexes (reports, pasted articles) and covers; OCR only inside context sections |

## OCR: when and which

- **When:** no work is fully scanned (the lowest has 626 characters per page), and **none** of the 92 text-less pages falls in resumo, abstract, introduction or conclusion. OCR stays as layer 3, ready for other collections, for `ocr_needed` pages inside context sections only. In PPGNano it does not run today.
- **Which:** the field moves fast. On the [OmniDocBench leaderboard](https://github.com/opendatalab/OmniDocBench) of 26/11/2026 the top is held by small models:

| Model | Size | Score | Licence |
|---|---|---|---|
| Sangfor-OCR, Youtu-Parsing-Omni, OXR-1.0, TeleOCR | 1.2–5B | 97.1–96.9 | to check |
| [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) | 0.9B | 96.3 | Apache-2.0, multilingual |
| [MinerU2.5-Pro](https://huggingface.co/opendatalab/MinerU2.5-Pro-2604-1.2B) | 1.2B | 95.8 | Apache-2.0 |
| [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | 0.9B | 95.2 | MIT |
| [DeepSeek-OCR 2](https://huggingface.co/deepseek-ai/DeepSeek-OCR-2) ([paper](https://arxiv.org/abs/2601.20552)) | 3B | 90.3 | Apache-2.0 |
| Qwen3-VL-235B | 235B | 89.8 | — |
| Marker | — | 78.4 | — |

- **Recommendation:** **PaddleOCR-VL-1.6** (small, near the top, open licence, multilingual, mature ecosystem), **GLM-OCR** as alternative; the newest leaders still lack a checked licence. Runs on the GPU, one job at a time (D57). If enabled, check it on 10 pages with known text and a few `ocr_needed` pages by eye.

## Tips for the agent

- Choose the version **before** extracting; store the reason in `PaperFile`; show review cases in the admin.
- Extraction runs on CPU, in parallel per work; no GPU or Docling needed.
- Keep the source of each page and section, for the dissertation and for debugging.
- Use the size ranges as automatic tests; the 30-work sample (E4-03) is checked by eye (start and end of each section).
- Other programs are another collection: rerun the case catalogue before trusting the numbers.
- Known limits: "objectives" is found as its own section in 178 works (elsewhere it sits inside the introduction, which is fine); `results` sometimes catches an article's "Resultados e discussão" inside a thesis.

## Porting notes (engineering review)

`prototype.py` was written to measure, not for production. When porting:
- replace `redirect_stderr` (process-wide, bad with threads) with `logging.getLogger("pypdf").setLevel(...)` and catch only pypdf errors (`pypdf.errors.PdfReadError` and similar), logging the page;
- open PDFs with `with pymupdf.open(path) as document:`;
- blank the text of `ocr_needed` and `blank` pages so garbage never enters sections;
- store `partial_only` (work), `omitted` and `out_of_range` (section) and the per-page source in `paper_section` and `PaperFile.page_sources`;
- also read TEDE's `.pdf.txt` as a check;
- name the constants (30 characters, 2%, 1% ink, 30 dpi, 20 LaTeX accents in the first 30 pages, 15% review, page windows 25, 30 and 6);
- open text files with `encoding="utf-8"`;
- restrict `NUMBERING` to uppercase at line start ("2D materials" is not numbering) and `PAGE_NUMBER` to digits (a lone "I" or "V" may be text), with catalogue tests;
- remove the duplication between `cut_sections` and `join_body`;
- in the 15% rule, compare only with other non-partial files.

## How to repeat

```bash
uv run --with pymupdf==2.2 --with pypdf==7.2.0 python prototype.py <astas-platform>/data/seed <output folder>
```

Test versions: Python 3.12, PyMuPDF 2.2, pypdf 7.2.0, on an i7-13700 in WSL2. Output: `version_decisions.csv` and `extraction.json`.
