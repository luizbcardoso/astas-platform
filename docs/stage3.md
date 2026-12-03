# Stage 3. Data

Harvest, cleaning, deduplication and load of the TEDE records, with Paper 1 (`astas-minimal`, harvest of 2026-11-13) as the reference. Every number that differs from Paper 1 is explained here.

## E3-01. Rules of `astas-minimal` and what changes

Source read: `astas-minimal/01_extract.ipynb`, `02_transform.ipynb`, `03_load.ipynb` and their method notes (`docs/01_extract.md`, `02_transform.md`, `02_deduplication.md`, `03_load.md`). The repository is read-only; its rules are ported, not imported.

| Step | Paper 1 rule | Paper 1 number | Port |
|---|---|---|---|
| Harvest | OAI-PMH `ListRecords`, prefix `xoai` (DSpace's native tree, language qualifier on every field, bitstreams with MD5); resumption tokens; total checked against `completeListSize`; header `status="deleted"` kept | 1116 records, 0 deleted | Same, as a worker job. The raw XML of each record goes to `work.oai_record` with its SHA-256, so a re-harvest reports new, changed, unchanged and deleted records; incremental runs use `from=` the last datestamp (FR-A03) |
| Web check | Collection browse page "Mostrando resultados 1 a 20 de N" against the OAI count | equal except 451 (item 1391, removed but still served) | Same (E3-04) |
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

## E3-02. Programs and training areas, with sources

`config/programs.yaml` now carries, per program, the official e-mail (which confirms the acronym), a short description in Portuguese and English, the founding date with what it means, and the sources ([D09](decisions.md)). The UFN program pages render their text by script and return an empty shell to a plain request, so the facts come from UFN documents and news pages that the search engine indexes; each is linked in the file.

| Program | Acronym (e-mail) | Founded | Source |
|---|---|---|---|
| PPGNano | ppgnano@ufn.edu.br | 2006 (master's); doctorate 2012 | [20-year workshop news](https://site.ufn.edu.br/pagina/workshop-em-nanociencias-celebra-20-anos-do-ppg-da-ufn-e-reune-pesquisadores-de-cinco-paises), [Institutional Pedagogical Project](https://editora.ufn.edu.br/index.php/1/catalog/download/31/34/158?inline=1) |
| PPGECIMAT | ppgecimat@ufn.edu.br | March 2004 (professional master's) | [PPI](https://editora.ufn.edu.br/index.php/1/catalog/download/31/34/158?inline=1), [RBPG 2004](https://rbpg.capes.gov.br/rbpg/article/download/26/23/56), [VIDYA v. 34](https://periodicos.ufn.edu.br/index.php/VIDYA/issue/view/9) |
| PPGCSV | ppgcsv@ufn.edu.br | 2016-03-01 (CAPES 2015-12-11) | [UFN timeline](https://www.ufn.edu.br/site/institucional/linha-do-tempo) |
| PPGSMI | ppgsmi@ufn.edu.br | 2015-03-26 (CAPES recommendation) | [UFN English page](https://www.ufn.edu.br/site/franciscan-university/education-overview/professional-master-degree-in-mother-and-child-health) |
| PPGEHL | ppgehl@ufn.edu.br | 2016-03-01 (CAPES 2015-12-11) | [UFN timeline](https://www.ufn.edu.br/site/institucional/linha-do-tempo) |

**Conflicts found:** the PPI's Portuguese text says the Nanosciences master's started in 2013, its English text and the 20-year news say 2006 (2006 kept: the program turns 20 in 2026); a UFN blog post says PPGCSV has CAPES recommendation "since 2017", the timeline gives 2015-12-11 (the timeline kept). English names: PPGNano and PPGSMI use UFN's own English names; the other three are our translations, since no official English name was found.

**Training areas:** `config/training_areas.yaml` was checked against the text of [Edital nº 26/2026](https://www.ufn.edu.br//Arquivos/vue/Edital/34bc79cd-3a3f-40a8-a0e6-51a3ee90054a.pdf), item 1.2 (extracted with pypdf 6.1.3): the master's list (17 areas) and the doctorate list (13 areas) match. The edital writes "Ciências da Computação" in the master's list and "Ciência da Computação" in the doctorate list; the file keeps one spelling.

**What failed:** reading the UFN CMS API behind the program pages was refused by the agent's permission guard, so it was not used.

## E3-03. Harvest

`core/data/oai.py` and the worker job `harvest` (`python -m worker enqueue harvest [--params '{"mode":"full"}']`). The job first copies `config/programs.yaml` into `work.program` (admin choices kept; PPGNano starts with "process" on), calls `Identify`, then lists records with resumption tokens (1 s between pages, 4 retries with back-off on network errors and 5xx). Each record's XML is stored in `work.oai_record` with its SHA-256; the job's counts are saved in the new `job.result` column for the admin. HTTP goes through [httpx](https://www.python-httpx.org/) 0.28.1, now a runtime dependency (0.29.0 is younger than 14 days).

`Identify` (2026-12-02): UFN Universidade Franciscana, granularity `YYYY-MM-DDThh:mm:ssZ`, `deletedRecord` persistent, earliest datestamp 2020-07-11.

| Run | Mode | Pages | Received | `completeListSize` | New | Changed | Unchanged | Deleted | Seconds |
|---|---|---|---|---|---|---|---|---|---|
| job 2 | full | 12 | 1116 | 1116 | 1116 | 0 | 0 | 0 | 13.6 |
| job 5 | incremental | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 0.1 |
| job 6 | full | 12 | 1116 | 1116 | 0 | 0 | 1116 | 0 | 13.9 |

**Evidence:** 1116 records = `completeListSize` = Paper 1. The incremental run right after finds nothing new; `from=` is inclusive, so the record with the latest datestamp comes back once, as unchanged. Per collection: 280 → 267, 355 → 339, 449 → 135, 450 → 212, 451 → 163, the same as Paper 1's harvest (unique works plus absorbed duplicates in `03_load.md`).

**What failed:** the first incremental run (job 3) reported the returning record as *changed*. The hash covered the whitespace after `</record>`, which depends on where the record sits in the page; the tail is now dropped before hashing (job 4 re-hashed all 1116, hence "changed 1116"), and a test keeps it so.

Tests: 7 in `tests/test_oai.py`, on hand-written xoai pages served by an `httpx.MockTransport` (`tests/fixtures/xoai.py`, D80): tokens, counts, changes, persistent and unlisted deletions, `from=`, `noRecordsMatch`, OAI errors and reading a stored record.

## E3-04. Each collection against the TEDE web page

`core/data/webcheck.py`, job `web_check`: the OAI-PMH count of each collection against the web browse page ("Mostrando resultados 1 a 20 de N", same host as the OAI endpoint); where they differ, the handles served by OAI-PMH but missing from the title listing. 3.2 s.

| Collection | OAI-PMH | Web (2026-12-02) | Paper 1 (2026-11-13) |
|---|---|---|---|
| 280 Nanociências | 267 | 267 | 267 = 267 |
| 355 | 339 | 339 | equal |
| 449 | 135 | 135 | equal |
| 450 | 212 | 212 | equal |
| 451 | 163 | **162** | 163 / 162, same item |

**Difference explained, the same as Paper 1:** item `UFN-BDTD/1391` (collection 451, dissertation "Inclusão social de surdos no município de Santa Maria (RS), na perspectiva de uma cidade educadora", OAI datestamp 2026-02-25) is served by OAI-PMH with full metadata, is absent from the web listing and its item page answers HTTP 404. Paper 1 found the same (`astas-minimal/docs/01_extract.md`): a removed item whose OAI entry was never purged (no deleted header), and the duplicate of item 1417 (pair 1391/1417 in `02_deduplication.md`). It is kept by the harvest, because OAI-PMH is the source of record (FR-A03), and the deduplication folds it into 1417 (E3-07). It does not touch PPGNano.

Test: `tests/test_webcheck.py` (hand-written OAI and browse pages).

## E3-05. Cleaning

`core/data/clean.py` ports Paper 1's §2–§8 as plain functions (field access by qualifier, text and fold, names, abstract language, keywords, dates, access, funding, files, one record); `core/data/pipeline.py` runs them over the harvested records; the worker job `clean` ("Limpar de novo") stores the counts. Every record-level correction is an audit entry (rule, handle, field, before/after or scores); the entries are written to `work.audit_event` by the load (E3-09).

Run of 2026-12-02 on the harvest of the same day (1116 records), against Paper 1 (`astas-minimal/docs/02_transform.md`):

| Check | Platform | Paper 1 |
|---|---|---|
| Records built (active) | 1116 (267 in 280) | 1116 (267) |
| Abstract language disagreements | 25, same handles (18 English in `abstract.por`, 3 English in `resumo.por`, 2 Spanish and 1 Portuguese in `abstract.eng`, 1 mixed) | 25 |
| Portuguese keywords | 4756 | 4756 |
| Keywords of ≤ 2 characters | `CO` 2, `β` 2 | `CO` (real) and `β` (split in the source, item 287) |
| Access | 991 open, 125 embargoed | 991 / 125 |
| Funders | CAPES 320, CAPES/COFEN 9, CAPES/Abdias Nascimento 3, Fundacred 3, UFN 3, FAPERGS 2, CNPq 1, INCT 1, PROSUC 1; dropped: `cdl`, a keyword list, `Don José` | same |
| Records without defence date in 280 | 12: 282, 283, 284, 286, 287, 292, 303, 314, 325, 336, 347, 353 | the same 12 |

Coverage before deduplication, all collections (n = 1116) and collection 280 (n = 267); identical to Paper 1 field by field:

| Field | All | 280 | Field | All | 280 |
|---|---|---|---|---|---|
| title | 1116 | 267 | co_supervisors | 362 | 166 |
| title_en | 2 | 1 | referees | 966 | 206 |
| document_type | 1115 | 267 | abstract_pt | 1113 | 266 |
| issue_date | 1103 | 255 | abstract_en | 1103 | 267 |
| authors | 1116 | 267 | keywords_pt | 1116 | 267 |
| supervisors | 1116 | 267 | keywords_en | 1082 | 258 |
| research_line | 1116 | 267 | program | 1116 | 267 |

**Evidence:** Paper 1 counts reproduced, no difference to explain. Tests: `tests/test_clean.py` (16 cases: the 8 name examples of Paper 1, keyword splitting with `L. monocytogenes`, language routing and its audit entry, mixed text, dates, funders, the `+` URL fix, one full record).

## E3-06. Researchers

`core/data/people.py` ports §9 and §9b: the three unification levels (spelling; particles and middle-name order; omitted middle names only when exactly one longer form fits), near misses (same last name and similarity ≥ 0.9, or a first-name prefix), and the typo check against the thesis text (the distinguishing word within 3 words of another word of the name) and the item page. The evidence comes from `core/data/tede.py`, which keeps every TEXT bitstream and item page it reads in `work.cache`, keyed by URL and MD5.

| Metric | Platform | Paper 1 |
|---|---|---|
| Distinct spellings | 2070 | 2070 |
| Groups by level: spelling / particles and order / omitted middle | 78 / 15 / 24 | 78 / 15 / 24 |
| People after unification | 1933 | 1933 |
| Short forms that fit several people (left as they are) | 1 (`Helmoz Appelt`) | 1 |
| Near-miss pairs reviewed / merged | 50 / 18 | 50 / 18 |
| Records checked; TEDE page shows the metadata spelling | 62; 62/62 | 62; 62/62 |
| PDF evidence: typo / as given / both / not found / no text | 21 / 11 / 6 / 22 / 2 | 21 / 11 / 6 / 22 / 2 |
| **People** | **1915** | **1915** |

The first run read 107 pages and bitstreams from the TEDE (24.9 s for the whole job); the rerun read none and took 1.9 s with the same result. The ambiguous short form and the 32 kept pairs become review items in the load (E3-09). Tests: `tests/test_people.py` (levels and the uniqueness guard, `Diego da Silva Alves` ≠ `Diego Alves Silva`, a merged typo and a kept `Alexandra`/`Alexandre`, the evidence window, author written as supervisor).

**Evidence:** 1915 people, as in Paper 1.

## E3-07. Deduplication

`core/data/dedup.py` ports §10–§11: pairs only within a collection; duplicate if the folded titles are ≥ 0.90 similar and the dates compatible, or if the two records share a PDF (MD5) and the titles are ≥ 0.80 similar; union-find clusters; the most complete record kept (non-empty fields, then files, then the latest modification), its empty fields filled from the twin, conflicts kept and audited; an author written as the supervisor, or contradicted by the thesis text, is taken from the twin. The absorbed handles are stored in `paper.merged_handles`.

| Metric | Platform | Paper 1 |
|---|---|---|
| Pairs compared (within collection) | 137,416 | 137,416 |
| Duplicate pairs (280) | 31 (23) | 31 (23) |
| Decided by title / by same PDF | 29 / 2 | 29 / 2 |
| Rejected by the date guard; same PDF with unrelated titles (wrong attachment) | 1 (532/894); 2 (362/385, 368/375) | same |
| Clusters | 31, all of size 2 | 31, all of size 2 |
| Title similarity of the duplicates | 0.875–1.000 (lowest: 599/692, same PDF) | same pair below 0.90 |
| Unique works (280) | **1085 (244)** | **1085 (244)** |
| Per collection (harvested → unique) | 280: 267 → 244; 355: 339 → 334; 449: 135 → 135; 450: 212 → 210; 451: 163 → 162 | same |
| Backfilled fields | 23 (2 referees, 2 co-supervisors, 19 funding) | 2 + 2, and funding for 19 records |
| Conflicts kept | 2 (728 married name, 429/794 date) | 2 |
| Author from the twin / from the PDF | 1 (475) / 2 (477 `Alexandra`, 524 `Baldissera`) | 1 / 2 |

The 23 kept records of collection 280 are the same as Paper 1's table, pair by pair (285→481, 287→497, 493→293, 294→477, 300→512, 303→468, 309→523, 310→511, 311→494, 322→524, 325→466, 336→470, 339→475, 341→484, 500→348, 350→483, 351→509, 352→495, 558→703, 564→728, 565→729, 576→702, 816→828). The backlog's "similarity 0.80–0.97" reads as the band between the two thresholds; the observed duplicates sit at 0.875 and above.

Not ported: Paper 1's independent check with abstract and text similarity (§10b), which validated the rule once (no false positive or negative) and adds nothing to a rerun. Tests: `tests/test_dedup.py` (title rule, collection blocking, wrong attachment, date guard, backfill, author from the twin, date from the twin).

**Evidence:** 31 pairs (23 in PPGNano), 1085 works (244), as in Paper 1.

## E3-08. Year from the cover and program × collection

`core/data/years.py`: Paper 1's cover rule (the first `Santa Maria … YYYY`, at most 40 non-digits between them, in the first 3000 characters of the TEXT bitstream, read with `Range: bytes=0-8000` and cached), validated on the dated works of collection 280 before it is used; then applied to the works still without a date after the merge (`year_source = cover`). New in the platform: each record's `dc.publisher.program` is compared, folded, with the names of its collection in `config/programs.yaml` (current and former); a record naming another program goes to review (FR-A04).

| Check, collection 280 | Platform | Paper 1 |
|---|---|---|
| Works without a date before the merge | 12 | 12 |
| Resolved by the merge (the undated copy was absorbed) | 4: 287, 303, 325, 336 | 4 (and 389 in 355) |
| Rule validation on 236 dated works: match / mismatch / no match / restricted / no TEXT | 202 / **0** / 3 / 8 / 23 | 201 / 0 / 3 / 9 / 23 |
| Year from the cover | 6: 282, 283, 284, 286 (2011), 347, 353 (2010 for the others) | 6, same handles |
| Not recovered (no TEXT bundle) | 2: 292, 314 | 2, same |
| Works with a date | **242 of 244** (236 metadata, 6 cover) | 242 of 244 |

**Difference explained:** one more match and one fewer restricted text. The embargo of item 1314 (collection 280, `embargo_until` 2026-11-19) ended between Paper 1's harvest (2026-11-13) and this run, so its TEXT bitstream is now readable and its cover year agrees with the metadata. The rule still returns no wrong year.

**Program × collection:** 1 of 1085 works. Item 763 is in collection 450 (Mestrado Profissional em Saúde Materno Infantil) but its record names "Mestrado em Ciências da Saúde e da Vida" (collection 449). The collection decides the program (D09), so it stays in 450 and becomes a review item for the admin.

The run read 219 new TEXT heads and pages (76.8 s for the whole job); the next run reads none. Tests: `tests/test_years.py`.

**Evidence:** 10 of 12 undated PPGNano works dated (4 by the twin, 6 by the cover), as in Paper 1.

## E3-09. Load and files

`core/data/load.py` writes the unique records into `work`: `paper` (kept by handle, so ids survive a rerun; a work that is no longer unique is removed), `researcher` (one row per canonical name, the variants in `aliases`), `authorship` (author, advisor, co-advisor, with position; the committee stays text on the paper, as in `02_architecture.md`), `paper_file` (one row per ORIGINAL PDF bitstream), `review_item` (open items replaced on each run; resolved or dismissed ones keep their decision) and `audit_event` (one row per record-level correction, with the job id). Access is stored as `open`/`embargoed`. A migration lets `paper.degree` be empty: item 850 (collection 355) has no document type, and nothing is imputed. `core/data/files.py` syncs the PDFs by MD5 (D58) into `media/<collection>/<item>/<file id>.pdf`, only for programs with "process" on (PPGNano, decided by Luiz on 2026-12-02); a download is moved into place only after its MD5 matches, and an item that answers with the login page is recorded as embargoed. The cleaning job runs the sync at its end (FR-A05); `sync_files` runs it alone. The workers mount `./media` and run as the host user, so the files are not owned by root.

Job 46 (2026-12-03, 182 s, all steps from the harvested XML):

| Program (collection) | Works | With year | Paper 1 |
|---|---|---|---|
| PPGNano (280) | **244** | 242 | 244 |
| PPGECIMAT (355) | 334 | 334 (1 without document type) | 334 |
| PPGCSV (449) | 135 | 135 | 135 |
| PPGSMI (450) | 210 | 210 | 210 |
| PPGEHL (451) | 162 | 162 | 162 |
| **Total** | **1085** | | **1085** |

| Loaded | Count |
|---|---|
| Researchers in authorship roles (author, advisor, co-advisor) | 1209 of the 1915 people; the other 706 appear only on committees, which are text |
| Authorships | 2530 |
| PDF bitstreams (ORIGINAL) | 1466, as in Paper 1 |
| Audit events | 82 |
| Review items | 41: 32 name near misses kept, 1 ambiguous short name, 2 identical PDFs with unrelated titles, 1 date conflict (532/894), 2 merge conflicts, 1 program mismatch (763), 2 works without year (292, 314) |

PDF sync, PPGNano: 291 ORIGINAL PDFs; 282 downloaded (961 MB) and 9 embargoed (the TEDE answers with its login page). A second run (`sync_files`) kept all 282 by MD5 in 5.2 s and downloaded nothing. The 282 files match the 282 PDFs of Paper 2's seed (`02_architecture.md`).

Tests: `tests/test_load.py` (load, stable ids on rerun, removal, review decisions kept, audit, review kinds, PDF download, keep by MD5, MD5 mismatch that never replaces a file, embargo).

**What failed:** two sessions ended while the job was being started (the disk filled up and Docker's cache under `/var` was pruned); the database volume and the harvest survived, and the work resumed from the same commit.

**Evidence:** 1085 works, 244 in PPGNano, with their PDFs in `media/` synced by MD5.

## E3-10. Admin screens: Programas, Coleta, Limpeza e revisão

API `api/routes/admin.py` (every route needs a session; every change also needs `PUBLIC_ORIGIN` and is written to the audit, NFR12): programs (list from `config/programs.yaml` with counts, switches "processar" and "publicar", questionnaire link limited to `https://`, OAI-PMH `Identify` test), jobs (start `harvest` incremental or full, `web_check`, `clean`, `sync_files`; one active job per kind; progress, log, cancel), harvest and cleaning status (read from the last jobs' results), and the review queue (filter by status and kind; resolve, dismiss with a note, reopen). Web: `/admin/entrar` (setup with the one-time code on the first visit, then e-mail and password), `/admin/programas`, `/admin/coleta`, `/admin/limpeza`, in the FUSE App Shell with the theme switch and the language Select (D98). PT and EN strings in the locale files, error codes translated.

**Evidence:**
- `tests/test_admin.py` (6 tests): screens need a session; programs listed and changed with audit; a `javascript:` link refused; changes need the origin; one job per kind, cancel, unknown kinds refused; status read from the last jobs; review decisions kept and audited.
- `tests/test_pipeline.py`: the four jobs end to end on a simulated TEDE (5 hand-written records): harvest, web check, clean with one duplicate, one cover year and one program mismatch, load, PDF download; the rerun reads nothing from the network and keeps the files.
- `web/e2e/admin.spec.ts`, at 360 and 1280 px on a mocked admin API: a protected page sends to sign-in; first-visit setup with a wrong then a right password; Coleta starts a job and shows it finished; Programas switch saved; OAI test; Limpeza e revisão dismisses an item with a note; axe finds no violation and nothing overflows on any of the four screens.
- `make ci`: all 11 targets pass (102 Python tests at 93% coverage, 33 unit, 29 e2e).

The real admin account is not created by the agent: Luiz creates it on the first visit to `/admin/entrar` with the one-time code (`ADMIN_SETUP_TOKEN` in `.env`, or the code printed in the API log).

**What failed:** vue-tsc lost the `v-for` variable from the program card onward; while cutting the template to isolate it, a script matched the inner `</template>` and left a duplicated tail, which was the real fault in the second attempt. The card became its own component (`ProgramCard.vue`). The coverage floor (90%) caught the untested job wiring at 87%; the end-to-end pipeline test raised it to 93%.

## Stage 3 closing

| Gate | Result |
|---|---|
| 1085 works, 244 in PPGNano, or the difference explained | **1085 works, 244 in PPGNano**, from 1116 harvested records (267 in PPGNano), the same as Paper 1 |

Every Paper 1 number was reproduced: 1116 records = `completeListSize`; the same field coverage; 25 abstract-language corrections; 2070 spellings → 1933 → 1915 people; 50 near-miss pairs, 18 merged; 31 duplicate pairs (23 in PPGNano) with the same kept records; 10 of 12 undated PPGNano works dated, 242 of 244 with a year. The differences found are explained above: item 1391 is served by OAI-PMH but removed from the web (as in Paper 1); one more cover-year match because item 1314's embargo ended on 2026-11-19; item 763 names another program than its collection (new check).

**What worked:** porting the notebooks as plain functions kept every rule testable without the network; caching the TEDE evidence by URL and MD5 made reruns reproducible and fast (182 s first run with downloads, under 2 s for the cleaning steps afterwards); stable paper ids and review decisions survive reruns.

**What failed or stays open:** two sessions ended during E3-09 (full disk, Docker cache pruned under `/var`); the database volume survived and no step had to be redone. The 41 open review items are for Luiz to go through in Limpeza e revisão. The questionnaire link now has a screen, but it still lives only in `work.program` (open question from stage 2). Paper 1's independent abstract/text check of the duplicates was not ported.
