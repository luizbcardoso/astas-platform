# Stage 3. Data

Harvest, cleaning, deduplication and load of the TEDE records, with Paper 1 (`astas-minimal`, harvest of 2026-11-13) as the reference. Every number that differs from Paper 1 is explained here.

## E3-01. Rules of `astas-minimal` and what changes

Source read: `astas-minimal/01_extract.ipynb`, `02_transform.ipynb`, `03_load.ipynb` and their method notes (`docs/01_extract.md`, `02_transform.md`, `02_deduplication.md`, `03_load.md`). The repository is read-only; its rules are ported, not imported.

| Step | Paper 1 rule | Paper 1 number | Port |
|---|---|---|---|
| Harvest | OAI-PMH `ListRecords`, prefix `xoai` (DSpace's native tree, language qualifier on every field, bitstreams with MD5); resumption tokens; total checked against `completeListSize`; header `status="deleted"` kept | 1116 records, 0 deleted | Same, as a worker job. The raw XML of each record goes to `work.oai_record` with its SHA-256, so a re-harvest reports new, changed, unchanged and deleted records; incremental runs use `from=` the last datestamp (FR-A03) |
| Web check | Collection browse page "Mostrando resultados 1 a 20 de N" against the OAI count | equal for all collections (267 in 280) | Same (E3-04) |
| Field access | Values under `none`, `pt_BR`, `por` qualifiers, exact keys only | — | Same |
| Text | NFC, whitespace collapsed; comparison key folded to ASCII lowercase alphanumerics | — | Same |
| Names | `Surname, Given` → `Given Surname`; lowercase tokens capitalised except particles; leading punctuation removed; repeated word sequences dropped | — | Same |
| Same person | Three levels: spelling; particles and middle-name order; omitted middle names only when exactly one longer form fits. Near misses (same last name, similarity ≥ 0.9 or first-name prefix) merged only when the PDF text prints the other spelling and never the given one | 2070 spellings → 1915 people | Same; ambiguous short forms and unresolved near misses go to the review queue (FR-A14) instead of a CSV |
| Abstracts | Language by function-word counts (pt, en, es, fr; mixed if the second language reaches 30% of the first); routed by detected language, not by tag | 25 disagreements, all checked by reading | Same |
| Keywords | Split on `;`, `,` and `. ` (not after a single letter), trailing periods removed, repeats dropped; language from the tag | — | Same |
| Dates | `dc.date.issued` parsed, 1990 ≤ year ≤ harvest year; deposit dates never used | 13 missing (12 in 280) | Same; `year_source` gains `duplicate` |
| Access, funding | `dc.rights` as given; embargo end from `dc.date.available`; funders mapped to one name, non-funders dropped and logged | — | Same; stored on the paper |
| Files | Only ORIGINAL and TEXT bundles; URL rebuilt with the file name percent-encoded (the `+` form gives 404 for 736 bitstreams) | 1466 ORIGINAL (5.48 GB), 1414 TEXT | Same; one `paper_file` row per bitstream |
| Author = supervisor | Author ≥ 0.9 similar to a supervisor is flagged; fixed from a duplicate twin when one exists | — | Same; flagged records without a twin go to review |
| Duplicates | Within a collection: title similarity ≥ 0.90 with compatible dates, or the same PDF (MD5) with similarity ≥ 0.80; union-find clusters; the most complete record kept, empty fields filled from the twin, conflicts logged | 31 pairs (23 in 280), all clusters of size 2; 1085 works (244 in 280) | Same; the absorbed handles are kept on the paper and every backfill and conflict is an audit event |
| Year from the cover | `Santa Maria … YYYY` (≤ 40 non-digits) in the first 3000 characters of the TEXT bitstream; validated on dated records first | 201/201 on dated records; in 280: 5 by merge, 6 from the cover, 2 left empty | Same (E3-08) |

**What changes, and why:**
- **Database instead of files.** Paper 1 wrote JSONL and CSV files and rebuilt a DuckDB file on each run; the platform keeps the raw XML, the clean records, the review queue and the audit trail in PostgreSQL (D78), so the admin can rerun a step and see what changed.
- **Network results are cached.** The typo check and the cover year read TEXT bitstreams and item pages over HTTP on every run. They are stored in `work.cache` keyed by URL and bitstream MD5, so a rerun gives the same answer without the network and a changed file is fetched again.
- **Program × collection.** Paper 1 trusted the collection. The platform compares `dc.publisher.program` with the collection's names in `config/programs.yaml` (current and former) and sends disagreements to review (FR-A04).
- **PDFs.** Paper 1 did not download the files. The platform syncs the ORIGINAL PDFs by MD5 into `media/` (D58), only for programs marked for processing (Luiz, 2026-12-02).
- **Not ported:** the BDTD comparison (`checks/bdtd_comparison.py`), the EDA and the comparison with the earlier `astas` rules; they belong to Paper 1.
