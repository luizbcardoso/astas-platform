# 03 Method

Methods, LLM configuration and context start from the literature, but every choice is made by experiment on this platform. Nothing here is a result before it is tested.

## Local topics

Three inputs, compared with the same methods and metrics (`notes/llm_topic_modeling.md`):

| Input | Content |
|---|---|
| A. English metadata | title, abstract and keywords in English (Paper 2 baseline) |
| B. Portuguese full text | resumo, introduction and conclusion from the PDF (D70); results only if their extraction proves reliable |
| C. LLM profile (EN) | structured text by aspect (problem, nanosystem, methods, application, findings) generated from A and B, with a literal evidence excerpt per field |

- **Methods:** NMF ([scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.NMF.html); baseline reproducing Paper 2), [BERTopic](https://maartengr.github.io/BERTopic/), combined vectors, instruction embeddings, k-LLMmeans, QualIT, TopicGPT. Costly methods (ClusterLLM, SciTopic) only if GPU time allows.
- **Selection:** internal criteria only: Paper 2's selection rule v2 plus independent checks (full text, bootstrap, same works). OpenAlex, trend and questionnaire do **not** select the model; they are external validation (D41).
- **LLM context and configuration (D53):** decided on the calibration sample. Five context strategies (S1 short sections at 16K; S2 one call per section then merge; S3 passage retrieval per field; S4 1/5 of the work at 32K in Qwen3; S5 long context through the API as ceiling) and three Qwen3 settings (C1 thinking off, T=0; C2 thinking on, T=0; C3 thinking on from T=0.5). Ollama needs an explicit `num_ctx` ([FAQ](https://docs.ollama.com/faq)). Output is schema-validated JSON ([structured outputs](https://docs.ollama.com/capabilities/structured-outputs) with Pydantic).
- **LLM calibration (D43):** before generating the 244 profiles, 20 works go through the local model and the external API. The local model stays primary if JSON is valid in ≥ 99% of cases, the evidence is found in the text in ≥ 95% of fields, and agreement with the API reaches kappa ≥ 0.70 (Paper 2's two models reached about 0.75). Otherwise the API becomes primary. Provider and model are recorded per output.
- **PDF extraction (D70, D71):** text straight from the PDF on the CPU, layered PyMuPDF → pypdf → OCR only for failing pages; sections from the PDF outline, the printed table of contents and heading patterns; the final version of each work chosen first. Tested on the 244 works: introduction in 244, conclusion in 243 (the missing one is a partial version), 0.65 s per work. Resumo + abstract + introduction + conclusion: median 14.6k characters, max 34k, so S1 fits in 16K. OCR is ready as layer 3 with [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) ([GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) as alternative), chosen by [OmniDocBench](https://github.com/opendatalab/OmniDocBench); no context page in PPGNano needs it. Docling is available for tables only. Details in `guides/pdf_extraction/`.

## English abstract for the classifiers

The OpenAlex topic and SDG classifiers read the English title and abstract. Source, in order:
1. the TEDE metadata abstract;
2. the abstract in the PDF itself (`abstract` section, D70);
3. if neither exists, an AI translation of the Portuguese resumo, flagged as AI in `Paper.provenance` and badged on the dashboard.

Analyses are repeated without the works of item 3, to show the effect.

## Bridge to OpenAlex

One generates, the other compares. The local model finds topics only in the program's texts; the [OpenAlex classifier](https://github.com/ourresearch/openalex-topic-classification) places each work in the [world taxonomy](https://docs.openalex.org/api-entities/topics). They meet only afterwards.

```mermaid
flowchart LR
    T[Program texts] --> M[Topic model] --> L[Topics T01..Tn]
    T --> C[OpenAlex classifier] --> H[Domain > Field > Subfield > Topic]
    L --> X[Cross-tab per work]
    H --> X
    X --> R[World and Brazil trend, absence, related literature]
```

- **Cross-tab:** for each local topic, the distribution of its works at each hierarchy level, and AMI per level.
- **Footprint:** the OpenAlex topics with at least 2 works of the local topic.
- **Periods:** in PPGNano, 2008–2014, 2015–2020, 2021–2026 (Paper 2); in other programs, three equal periods from the first year.
- **Trend:** the yearly share of the footprint in all publications (world and Brazil), against the local evolution.
- **Absence:** periods with few world records while the program was active. An indication, never proof (`notes/openalex_absence.md`).

## SDGs (FR-A17)

Classified together with OpenAlex by the [open OpenAlex classifier](https://github.com/ourresearch/openalex-sdgs), run locally. Tested like the other algorithms: installation (published scores reproduced), consistency (3 runs, mean), coverage, diversity (normalized entropy) and agreement (a local LLM judges 30 works with OpenAlex's rubric). Two questionnaire statements give the qualitative side. OpenAlex's published numbers (F1 0.70 against an LLM gold standard on general works) are the reference. Details in `notes/sdg.md`.

## GPU use

The A4000 has 16 GB. GPU jobs run one at a time; before each, the worker unloads the Ollama model (`keep_alive: 0`, [FAQ](https://docs.ollama.com/faq)).

| Job | Model | Memory |
|---|---|---|
| PDF extraction | CPU (PyMuPDF, pypdf); OCR on GPU only if needed | 0.65 s per work |
| OpenAlex topic classifier v2 | Qwen3-8B plus the 4,516-topic head in 8 bits ([bitsandbytes](https://huggingface.co/docs/bitsandbytes/main/en/index)); title, abstract (4,000 chars) and venue cut at 384 tokens | 8.3 GB; 488 works in 81 s in Paper 2 (bf16 would need ~25 GB) |
| SDGs | Qwen3-Embedding-0.6B plus the 17-goal head | ~1 GB |
| Embeddings | BGE-M3, SPECTER2 and others | to measure |
| LLM | Qwen3-14B on Ollama | ~9.3 GB plus context |

The topic classifier and Qwen3-14B together exceed 16 GB, so they never run at the same time.

## Related literature (FR-A09)

1. **Candidates:** footprint articles in OpenAlex plus a text search with the topic terms, all cached. [OpenAlex API](https://help.openalex.org/how-to-use-the-api/rate-limits-and-authentication) cost (checked 2026-11-30): US$ 0.10/day budget without a key, US$ 1 with the free key; singleton 0, list US$ 0.0001, search US$ 0.001; up to 30 requests/s with a key.
2. **Score:** `a·cosine(BGE-M3) + b·BM25 + c·OpenAlex-topic overlap`, weights tuned on a small validation set ([BM25](https://doi.org/10.1561/1500000019); [dense retrieval](https://doi.org/10.18653/v1/2020.emnlp-main.550)).
3. **Output:** top N per topic and per work, with the reason.
4. **Evaluation:** precision@10 against two baselines (text only, semantic only) ([Järvelin and Kekäläinen, 2002](https://doi.org/10.1145/582415.582418)).

## Quantitative verification (FR-A11)

All metrics are computed for the whole run and per topic.

| Metric | Measures |
|---|---|
| NPMI (modeled text and an external reference) and C_V | Topic word coherence |
| Diversity | Word overlap across topics |
| Coverage | Share of works with a topic |
| Silhouette (SPECTER2) | Group separation |
| Stability (ARI across seeds and bootstrap) | Repeatability |
| Lift on full text | Agreement with full text |
| AMI with supervisors and with OpenAlex | Agreement with other partitions of the same works |
| Score from 2 LLMs (Krippendorff's alpha) | Readability, one criterion among several |
| Label reassignment (accuracy, kappa) | Label quality |
| Precision@10 | Related literature |

**Measured during execution, with the criteria above:** PDF extractor confirmation, LLM calibration, default model and K, related-literature weights, absence threshold.

## Qualitative verification (questionnaire)

The question texts, flow and admin page are in `questionnaire.md` (single source). Method only here.

- **Goal:** validate the topics: does the research area a person knows appear well represented? SDGs get two statements. Usability and work comparison are out (D64, D75, D76).
- **Short on purpose:** about 5 minutes; long forms reduce participation and answer quality ([Galesic and Bosnjak, 2009](https://doi.org/10.1093/poq/nfp031)). Respondents range from new students without a defined area to alumni, faculty and coordination; everything is optional; each person rates the area they know or the whole.
- **Format:** Google Forms, no e-mail or name; each statement is a separate multiple-choice question (D67) with 5 points plus "Não sei avaliar / não vi", kept apart from the neutral point so that lack of opinion or exposure is not mixed with a neutral opinion ([Krosnick et al., 2002](https://doi.org/10.1086/341394)); one optional text field at the end; the official CSV is read through a codebook (D66).
- **Analysis (FR-A16):** items treated as ordinal: median, IQR and share of agree + strongly agree, never the mean ([Jamieson, 2004](https://doi.org/10.1111/j.1365-2929.2004.02012.x); [Sullivan and Artino, 2013](https://doi.org/10.4300/JGME-5-4-18)), always with n; "não sei / não vi" counted apart; diverging stacked bars ([Heiberger and Robbins, 2014](https://doi.org/10.18637/jss.v057.i05)); descriptive cuts by role and by large training area; the human median per topic next to that topic's metrics from the frozen version, with Spearman only when ≥ 5 topics have ≥ 3 ratings, treated as exploratory; the comment field coded by hand (Bardin, 2016; [Braun and Clarke, 2006](https://doi.org/10.1191/1478088706qp063oa)).
- **Privacy:** no cell or cut with fewer than 3 answers; coordination merged with faculty; training areas grouped into 5; comments reviewed before printing.
- **Limits:** duplicates cannot be detected without login; all statements are positive (possible acquiescence bias), mitigated by concrete wording; respondents have seen what they rate.
- **Status:** awaiting the ethics committee (CEP) approval; until then only Luiz and the supervisor test it.
