# Note: topic modeling with LLM-prepared text

Working hypothesis for stage 5 and a candidate for its own paper (2026-11-30). Everything here is a literature starting point; methods, LLM configuration and context building are decided by experiment, with numbers in `docs/experiments/`.

## Hypothesis

A short LLM-written text focused on the research theme, built from metadata and PDF (keywords, abstract, introduction, results, conclusion), yields better topics than metadata alone or the PDF alone, especially in a multidisciplinary program like PPGNano. Tested against two baselines:

| Input | Content | Note |
|---|---|---|
| **A. English metadata** | title, abstract, keywords | Paper 2 baseline |
| **B. Portuguese full text** | sections from the PDF | Portuguese only; a fair limitation |
| **C. LLM profile (EN)** | structured text generated from A and B | the hypothesis |

## What the literature says (search of 2026-11-30)

- **For:** [El Ghalayini et al. (ACDSA 2025)](https://doi.org/10.1109/ACDSA65407.2025.11166276) summarized long documents with an LLM before BERTopic and got better topics than with raw paragraphs. [QualIT](https://arxiv.org/abs/2409.15626) (Amazon, 2024) extracts LLM key phrases before clustering and beats BERTopic on coherence and diversity at ~5× the time (2–3 h vs ~30 min on 20 Newsgroups, Claude 2.1). [Viswanathan et al. (2023)](https://arxiv.org/abs/2307.00524) generate goal-oriented key phrases and join their vector to the document's; the instruction alone helps.
- **Against generic summaries:** [Petukhova, Matos-Carvalho and Fachada (2025)](https://doi.org/10.1016/j.ijcce.2024.11.004) show that summarizing before clustering **does not improve consistently**, because separating details are lost.
- **What works:** steering clustering with **instruction embeddings and LLM preprocessing** aimed at a perspective ([Pang-Naylor et al., EMNLP 2025 Industry](https://doi.org/10.18653/v1/2025.emnlp-industry.48)); **aspect rewriting** with instruction embeddings and fine-tuning ([Fischer and Biemann, "Perspectives", 2026](https://arxiv.org/abs/2602.15540); Gemma 3 27B to rewrite, [multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) for vectors).
- **Hence:** input C is not a generic summary but a **research-theme profile with fixed fields**.

## Input C design

1. **Context:** how the LLM's input is built is decided by experiment (below).
2. **Structured output:** schema-validated JSON ([Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) with [Pydantic](https://docs.pydantic.dev/latest/); the docs advise temperature 0 and repeating the schema in the prompt) with `research_problem`, `nanosystem`, `methods[]`, `application`, `main_findings`, `keywords_en[]`, and `evidence` (one literal excerpt per field), following Paper 2's facets. The modeling text is assembled from these fields.
3. **Hallucination control:** every `evidence` must appear in the source text (exact or fuzzy match), otherwise the field is dropped; keywords marked present or absent in the author's text; two local models generate profiles and agreement is measured; a human reads a sample; seeds and prompts versioned, outputs cached. Qwen3 ships with thinking on; Qwen advises against greedy decoding in thinking mode ([model card](https://huggingface.co/Qwen/Qwen3-14B)), so temperature 0 only with thinking off; this is part of calibration (D43).
4. **Language:** the profile is in English, like input A and the OpenAlex classifier.
5. **Tools:** direct calls to [Ollama](https://docs.ollama.com/); vectors in [pgvector](https://github.com/pgvector/pgvector). LangChain and ChromaDB work but add layers without gain here; 2026 comparisons put pgvector as the production option (vectors plus SQL, PostgreSQL backups) and Chroma as the prototype option ([DEV Community](https://dev.to/peytongreen_dev/vector-databases-for-python-developers-pgvector-chroma-and-qdrant-compared-2026-5570), [aifoss.dev](http://aifoss.dev/blog/pgvector-vs-chroma-vs-qdrant-local-rag-2026/), [PE Collective](https://pecollective.com/tools/chroma-vs-pgvector/), the last less categorical).

## Long context: what to test

**The problem:** 1/5 of a thesis easily exceeds 10k words, about 15–25k tokens in Portuguese (checked with the Qwen3 tokenizer in E4-04). It fits [Qwen3-14B](https://huggingface.co/Qwen/Qwen3-14B)'s native 32,768 tokens, at the edge, and fitting is not using well: models use the middle of long contexts worse ([Liu et al., TACL 2024](https://aclanthology.org/2024.tacl-1.9/)), and effective context is usually far smaller than advertised ([RULER](https://arxiv.org/abs/2404.06654); in [NoLiMa](https://arxiv.org/abs/2502.05167) many 128K models drop before 2K tokens when the question does not repeat the text's words). The extraction test (`guides/pdf_extraction/`) found resumo + abstract + introduction + conclusion at a median of 14.6k characters (max 34k), so S1 is likely enough.

**Strategies, all with the same output (JSON profile with evidence):**

| ID | Strategy | Cost | Risk |
|---|---|---|---|
| S1 | Short sections only (resumo, introduction, conclusion) in a 16K prompt | low | missing methods and results only in the body |
| S2 | One call per section extracting fields with evidence, then a merge call (map-reduce) | medium | the merge may lose or duplicate details |
| S3 | Retrieval per field: text chunked into `document_chunk` (pgvector); the passages closest to each field description go into the prompt | medium | the right passage not retrieved |
| S4 | 1/5 of the work in a 32K prompt on Qwen3 (~5.2 GB cache + 9.3 GB model, at the 16 GB limit) | high on GPU | memory and lost-in-the-middle |
| S5 | 1/5 or more through a long-context API (GLM), as the ceiling | API cost | data leaves the machine, though public on TEDE |

**Comparison on the 20-work calibration sample (D43):** evidence found in the text, fields filled, agreement with S5, time and memory. If S3 does not beat S2, retrieval is dropped and the reason recorded.

**GLM API:** GLM-5.3-Flash costs US$ 0.15 per million input tokens and US$ 0.50 output; GLM-4.7-Flash is free ([Z.ai pricing](https://docs.z.ai/guides/overview/pricing), checked 2026-11-30). Context size is not on the official pricing page (third parties give 200K for GLM-4.7-Flash, [OpenRouter](https://openrouter.ai/z-ai/glm-4.7-flash) shows 131K, and 1M for GLM-5.3-Flash); check the Z.ai docs before use. 244 works × ~30k tokens ≈ 7.3M input tokens ≈ US$ 1.10 on GLM-5.3-Flash, within the US$ 15 cap.

## LLM configuration: what to test

Qwen3's thinking mode is toggled by Ollama's `think` field ([Thinking](https://docs.ollama.com/capabilities/thinking)); reasoning comes in `message.thinking`. Qwen recommends temperature 0.6, TopP 0.95, TopK 20 with thinking (no greedy decoding) and 0.7, 0.8, 20 without ([model card](https://huggingface.co/Qwen/Qwen3-14B)); Ollama's [structured outputs](https://docs.ollama.com/capabilities/structured-outputs) suggests 0. The test decides:

| ID | Thinking | Temperature |
|---|---|---|
| C1 | off | 0 |
| C2 | on | 0 |
| C3 | on | 0.5, rising by 0.1 while it improves |

Each setting runs on the 20-work sample with the D43 criteria (valid JSON, evidence, agreement); above temperature 0 each work runs 3 times to measure stability; time per work is recorded, since thinking multiplies generated tokens.

## Methods to test with each input

NMF (baseline); BERTopic with k-means and HDBSCAN; combined abstract and full-text vectors; instruction embeddings (e.g. multilingual-e5-large-instruct); [k-LLMmeans](https://arxiv.org/abs/2502.09667) (summaries as centroids, ICLR 2026); QualIT; TopicGPT (Paper 2 baseline). If GPU time allows: [ClusterLLM](https://arxiv.org/abs/2305.14871) and [SciTopic](https://arxiv.org/abs/2508.20514), which fine-tune the embedding with LLM-judged triplets.

## Where the LLM enters BERTopic

| Point | How | Reference |
|---|---|---|
| **Before** (text) | Aspect rewriting = input C | Controllable Clustering (EMNLP 2025), Perspectives (2026) |
| **Before** (vector) | Instruction embedding ("represent the research theme of this text"), no rewriting | Perspectives: instruction helped in 8 of 9 tasks, rewriting in 6 of 9 |
| **During** | LLM-written centroids (k-LLMmeans) | ICLR 2026 |
| **After** | Topic labels and key phrases validated by similarity to the text | Paper 2 and QualIT |

BERTopic accepts LLMs in the representation step ([docs](https://maartengr.github.io/BERTopic/getting_started/representation/llm.html); 0.17.4 on PyPI, 2026-11-30). With Ollama, the documented path is `bertopic.representation.OpenAI` pointing at `http://localhost:11434/v1`; alternatively fit BERTopic and name topics with Ollama, saving with `update_topic_labels`. Precomputed vectors go in through `embeddings` ([Embeddings](https://maartengr.github.io/BERTopic/getting_started/embeddings/embeddings.html)). Practical guides ([Grootendorst, Llama 2](https://www.maartengrootendorst.com/blog/llama2-topic/); [local LLM labeling with Ollama](https://medium.com/data-science-collective/bertopic-with-local-llm-labeling-llama-cpp-ollama-a-practical-guide-45314e80d723); [Towards Data Science](https://towardsdatascience.com/advanced-topic-modeling-with-llms/)) all use the LLM after clustering, to name; rewriting before clustering appears only in the papers above.

## Limitations of each work and what to test here

| Work | Did | Limitations | Test in ASTAS |
|---|---|---|---|
| Petukhova et al. 2025 | LLM embeddings and summaries before clustering | Generic summaries did not help consistently; older summarizers | A free summary as negative control against the aspect profile |
| El Ghalayini et al. 2025 | LLM summaries before BERTopic on long documents | Short conference paper; only paragraphs as baseline; one model | Compare against segmented full text (B) and metadata (A) |
| Controllable Clustering 2025 | Instruction embedding and LLM preprocessing | Few datasets and LLMs; gain on one aspect costs another; instruction works only with LLM-derived embeddings | Whether the profile improves theme and hurts another axis (e.g. agreement with supervisors) |
| Perspectives 2026 | Aspect rewriting, instruction, SetFit fine-tuning | One LLM and one embedding; few, sensitive examples; rewriting won 6 of 9, instruction 8 of 9 | Two local LLMs, two prompt versions; instruction alone as a cheap variant |
| QualIT 2024 | LLM key phrases with a coherence filter, two-level k-means | Only 20 Newsgroups, English, Claude 2.1; 2–3 h vs 30 min; at 40–50 topics BERTopic slightly ahead | Key phrases with the same filter; time on the A4000 |
| k-LLMmeans 2026 | Group summaries as centroids | Does not beat costlier methods; depends on embedding and summary quality | Clustering variant with the three inputs |
| TopicGPT (Paper 2) | LLM writes the topics | Last in Paper 2: broad, unstable, order-dependent | Baseline only |
| ClusterLLM, SciTopic | Embedding fine-tuning with LLM triplets | Many queries and training | Only if cheap variants fall short |

## Corrections to the initial hypothesis

- Generic summaries do not work consistently → aspect profile with fixed fields.
- ChromaDB and LangChain unnecessary; retrieval itself is tested as a strategy and stays only if it helps.
- BERTopic as the LLM's helper → the usual pattern is the opposite (LLM prepares or names, BERTopic clusters).
- Choosing the model by OpenAlex agreement is circular → OpenAlex is external validation (D41).

## Ethics and method

Input C topics come from the LLM's **interpretation** of the author's text. Hence A and B stay as baselines; profile fidelity is measured by evidence and cross-model agreement; results show how much the structure changes between A, B and C (AMI) and whether the change improves metrics and human ratings. A publishable contribution: the effect of AI-mediated text on describing scientific production, with fidelity control.

## Risks

Loss of detail when summarizing (mitigation: aspect profile, no free summary); LLMs flatten vocabulary and may over-merge topics (measure diversity, compare with A and B); cost of ~244 calls per model and prompt version, feasible on the local GPU.

## Sources (checked 2026-11-30: title, authors, cited numbers)

El Ghalayini et al. (2025), ACDSA, doi:10.1109/ACDSA65407.2025.11166276 · Petukhova, Matos-Carvalho, Fachada (2025), *IJCCE* 6:100–108, doi:10.1016/j.ijcce.2024.11.004 · Pang-Naylor et al. (2025), EMNLP Industry, p. 686–702, doi:10.18653/v1/2025.emnlp-industry.48 · Fischer and Biemann (2026), https://arxiv.org/abs/2602.15540 · Viswanathan et al. (2023), https://arxiv.org/abs/2307.00524 · QualIT, https://arxiv.org/abs/2409.15626 · Diaz-Rodriguez (2026), k-LLMmeans, https://arxiv.org/abs/2502.09667 · ClusterLLM, https://arxiv.org/abs/2305.14871 · GoalEx, https://arxiv.org/abs/2305.13749 · SciTopic, https://arxiv.org/abs/2508.20514 · Khandelwal (2024), https://arxiv.org/abs/2410.09063
