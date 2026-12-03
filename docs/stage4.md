# Stage 4. Corpus

Version choice, text extraction, tokens, English abstracts and embeddings for the 244 PPGNano works, ported from `docs/guides/pdf_extraction/` (README, `versions.md`, porting notes; `prototype.py` as reference only). The guide's numbers, measured on 2026-12-01 with PyMuPDF 2.2 and pypdf 7.2.0, are the reference; every difference is explained here. Code in `core/corpus/`; jobs `extract`, `tokens` and `embed`; screen Textos.

## E4-01. Version choice (D71)

The six rules of the guide as a pure function (`core/corpus/versions.py`, `tests/test_versions.py` with the PPGNano file names). The name signal now also reads `_vi`/`_via`, `SemAssinaturas`, `final` and `completa` as `full`, as in the prototype (stage 3 only marked partial names). Rule 4 compares the introduction and conclusion found, so the choice runs after every readable file of a work is extracted (D100).

| Reason | Works | Guide |
|---|---|---|
| Only non-partial file | 231 | 231 |
| Two non-partial files, most complete kept (1217: `_SemAssinaturas.pdf`) | 1 | 1 |
| Partial only, full version embargoed | 9 | 9 |
| Partial only, no full version on TEDE | 3 | 3 |
| Sent to review by the 15% rule | 0 | 0 |

The 12 `partial_only` works (`paper.text_status`) are 657, 1254, 1393, 1394, 1447, 1448, 1456, 1458, 1465, 1468, 1498 and 1500: the list of `versions.md`. The reason is stored on the chosen `paper_file` (`choice_reason`), with `needs_review` for the 15% rule.

## E4-02. Layered extraction and sections (D70, D100)

Ported in steps, one commit each: page text in layers with the repairs (`pages.py`, `text.py`), the cutting core and the PDF outline, the printed table of contents, heading patterns and the front pages, the size check, the job, and the check against DSpace's own text. Tests per catalogue group: `tests/test_pages.py`, `tests/test_sections.py`, `tests/test_corpus_run.py` (PDFs drawn by PyMuPDF inside the tests; no thesis in git).

Porting notes applied: pypdf's logger quieted and only its errors caught, per page, logged as JSON; `with pymupdf.open(...)`; named constants; `NUMBERING` needs an uppercase word when glued ("2D materials" is a title), `PAGE_NUMBER` digits only; one `body()` helper instead of `cut_sections`/`join_body`; the 15% rule only among non-partial files; `partial_only`, `omitted`, `out_of_range` and the per-page reader stored (`paper_section`, `paper_file.page_sources`); TEDE's `.pdf.txt` read as a check.

**Final run (job 52, 3 min 38 s for 282 PDFs, median 0.49 s per work, including the DSpace texts from the cache):**

| Item | Platform | Guide |
|---|---|---|
| Introduction | **244 of 244** (toc 215, outline 17, pattern 12) | 244 (215, 17, 12) |
| Conclusion present | **243 of 244** (240 found, 3 `omitted`: 1447, 1456, 1468) | 243; the missing one is a partial version |
| Conclusion missing | 1498 (partial version) | the same |
| Resumo / abstract | 242 / 236 | 242 / 236 |
| Pages read by pypdf (chosen files) | 71, in 3 works | 71, in 3 works |
| `ocr_needed` pages (chosen files) | 92, in 45 works | 92, in 45 works |
| `ocr_needed` pages inside resumo, abstract, introduction or conclusion | 0 | 0 |
| Out of the size range (introduction 1.5k–40k, conclusion 300–20k) | 0 | — |

**What failed on the way (all fixed, each its own commit):**
- Job 48 stopped at work 75: one PDF is AES-encrypted and pypdf needs `cryptography` (now 50.0.2); a pypdf dependency error is also caught per page. The prototype swallowed every exception there.
- Job 49 stopped at 99%: a page held NUL bytes, which PostgreSQL text and jsonb cannot store. Control characters are removed from page text and from TEDE answers.
- Job 50 found the live database without the new `tokens` column: the API applies migrations only on restart; applied with `alembic upgrade head` in the worker.
- Job 51 found introduction 243 and conclusion 241: the porting note "blank the text of `ocr_needed` and `blank` pages" also erased titles alone on their page (the chapter cover of 323, the conclusion headings of the partial versions 1447 and 1456). A short clean line now stays; only garbled text is dropped (D100). Job 52 matches the guide.

**DSpace check.** 178 chosen files have a TEXT bitstream; ours/DSpace character ratio (whitespace ignored) has median 1.00. One file is under 0.8: 1202 (0.75), the work whose 60 pages PyMuPDF cannot read and pypdf recovers; the guide already lists it. 66 works have no `.pdf.txt` on TEDE.

**Known limits (from the guide, unchanged):** `objectives` is its own section in 178 works and sits inside the introduction elsewhere; `results` sometimes catches an article's "Resultados e discussão".

## E4-03. 30 works checked by eye

`make sections-sample` writes `data/e4_03_sample.html` (outside git, it holds thesis text): 30 works, up to 2 per catalogue group, rarest group first, the normal group filling the rest, seed 4303. Each section shows its pages, method, status and its first and last 300 characters, with a link to the PDF page; OK/Erro and a note per section are kept in the browser and exported as CSV.

| Group | In the sample | In the corpus |
|---|---|---|
| Partial only (embargo) | 6 | 12 |
| Two non-partial versions | 1 | 1 |
| Pages read by pypdf | 2 | 3 |
| Image-only pages | 5 | 45 |
| Sections from the outline | 4 | 17 |
| Sections from heading patterns | 3 | 12 |
| Thesis by articles | 6 | 30 |
| Work in English | 1 | 1 |
| Section blank, out of range or missing | 2 | 4 |
| Normal: printed table of contents | 14 | 151 |

Works: 295, 323, 342, 345, 468, 484, 491, 495, 502, 520, 522, 537, 548, 555, 557, 559, 569, 579, 657, 791, 913, 1105, 1173, 1202, 1217, 1254, 1447, 1458, 1465, 1468 (232 sections). **Waiting for Luiz's check and approval.**

## E4-04. Tokens per section

Qwen3-14B's `tokenizer.json` at revision 40c06982, through `tokenizers` 0.23.3 (job 53, 8 s). Stored in `paper_section.tokens`.

| Text | Median | p95 | Max |
|---|---|---|---|
| Resumo | 759 | 1,169 | 1,689 |
| Abstract | 544 | 844 | 1,291 |
| Introduction | 2,028 | 4,390 | 7,114 |
| Conclusion | 726 | 1,842 | 6,972 |
| **Context (resumo + abstract + introduction + conclusion)** | **4,213** | **7,084** | **10,379** |

3.45 characters per token (the guide assumed 3.5–4, so a little more tokens than estimated). **S1 fits:** no work passes 12,288 text tokens (16K minus 4K kept for prompt and answer; the real reserve is set in E5-04a), none passes 16K.

## E4-05. Whole corpus; OCR and Docling

The extraction ran on all 244 works (E4-02). Introduction and conclusion in ≥ 242 of 244: **244 and 243**. No `ocr_needed` page falls inside resumo, abstract, introduction or conclusion, so OCR (PaddleOCR-VL-1.6) is not installed and Docling is not needed; both stay as documented options for other programs.

## E4-06. English abstract

Order: TEDE metadata, then the PDF's `abstract` section (keyword line removed, ≥ 200 characters, detected as English), then nothing until the AI translation of stage 5 (after E5-04a). The source is in `paper.provenance["abstract_en"]`; a rerun of the cleaning keeps an abstract read from the PDF while the metadata has none.

| Source | Works |
|---|---|
| Metadata | **244** |
| PDF | 0 |
| None (AI translation in stage 5) | 0 |

All 244 PPGNano works already have an English abstract in the metadata, so no AI translation is needed for this program; the PDF fallback is tested and ready for other programs.

## E4-07. Embeddings

BGE-M3 (revision 5617a9f6) on the GPU worker, half precision; one partial HNSW index per model (D42, D101). Input A: English title, abstract and keywords. Input B: resumo, introduction and conclusion from the PDF, cut into 8192-token windows whose vectors are averaged.

**Run (job 55, 1 min 18 s on the RTX A4000, after a 2.3 GB model download into `models/`):** input A for **244** works (all have an English abstract), input B for **244**. No input-B text passed 8192 BGE-M3 tokens, so the window averaging was not needed on PPGNano (it stays for longer texts).

**Nearest-neighbour test.** Probe 919 (master's, 2020: polyphenols from winemaking residue in liposomes, keyword "grape seed"); the known related work is 1319 (doctorate, 2024, same author: nanoparticles with grape seed and guarana extract).

| Input | Rank of 1319 | Cosine distance | Nearest five |
|---|---|---|---|
| B (Portuguese resumo, introduction, conclusion) | **1** | 0.218 | 1319, 1258 (resveratrol nanocapsules in juice), 1004, 657, 1073 |
| A (English title, abstract, keywords) | 13 | 0.385 | 1258, 1073 (liposomes), 1468, 554, 527 |

Both inputs find related works (liposomes, plant-extract nanocarriers); the full text ties the two works of the same line of research more closely than the metadata. One probe is a smoke test, not an evaluation: the inputs are compared properly in stage 5.

**What failed:** job 54 stopped with "Permission denied": the host user has no home inside the image and Hugging Face writes its cache there. The workers now get `HOME=/tmp` and `HF_HOME=/app/models/huggingface` (the compose file repeats `POSTGRES_HOST`, because a service's own `environment` replaces the anchor's). The job also reports progress and checks for cancellation per work now.

## E4-08. Admin screen Textos

`/admin/textos`: buttons for the three jobs with progress, log and cancel; sections per context kind (found, blank, out of range, missing); text status; context tokens and the S1 fit; English abstract sources; embeddings and the probe's neighbours; and the works to look at, with their issues. The three new review kinds (version doubt, section missing in a full version, section out of range) appear in Limpeza e revisão. End-to-end test at 360 and 1280 px with axe (`web/e2e/admin.spec.ts`).

## Stage 4 closing

| Gate | Result |
|---|---|
| Sections for all works | **244 of 244** with introduction; conclusion present in 243 (the missing one is the partial version 1498, as in the guide); resumo 242, abstract 236 |
| English abstracts from metadata or PDF, with sources recorded | **244 from the metadata**, source in `paper.provenance`; no AI translation needed for PPGNano |
| E4-03 sample approved (L) | **open:** `data/e4_03_sample.html` waits for Luiz |

Every number of the guide was reproduced (versions, 244/243, 215/17/12 per method, 71 pypdf pages, 92 `ocr_needed` pages in 45 works, none in a context section). Tokens confirm S1 (max context 10,379 tokens). Embeddings: 244 A and 244 B vectors in pgvector with an HNSW index.

**What worked:** porting in small, tested steps; drawing PDFs inside the tests kept every catalogue group testable without thesis files in git; the DSpace `.pdf.txt` check confirmed the extraction size (median ratio 1.00) and singled out the one hard file (1202).

**What failed or stays open:** four runs failed before the final one (encrypted PDF, NUL bytes, unapplied migration, titles erased on near-empty pages) and one embedding run (cache permissions); each is fixed in its own commit and recorded above. The E4-03 sample needs Luiz's check. PyMuPDF's AGPL licence needs Luiz's confirmation before the code is published (D99). Docker's build cache has grown to 83 GB (72 GB reclaimable) with the GPU image rebuilds.
