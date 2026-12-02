# Note: SDGs (FR-A17, FR-D11)

SDGs are classified together with OpenAlex (stage 7), after the topics. The model comes ready; ASTAS runs it, validates it with the same tests as the other algorithms plus two questionnaire statements, and shows the tags discreetly. Works are grouped by SDG only within the program, never compared with outside works (D65).

## The model

- **Classifier:** OpenAlex's own since 4 October 2026 ([`openalex-sdgs`](https://github.com/ourresearch/openalex-sdgs); [help page](https://help.openalex.org/data/sdgs/)); code MIT, data and weights CC0.
- **How it works:** a [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) vector over `Title: … Abstract: …` (up to 2,000 characters) goes through a 17-goal head; each goal gets a 0–1 score. ASTAS leaves `Venue` empty.
- **Cut-offs:** analyses use OpenAlex's 0.4; the dashboard shows only ≥ 0.5 (D75), because between 0.4 and 0.5 the published hit rate is 34%.
- **Where it runs:** locally, ~1 GB of GPU, or on CPU.
- **Goals:** only the 17 the model predicts; Brazil's SDG 18 (Igualdade Étnico-Racial) is not predicted.

### Where "right 7 times in 10" comes from

The [blog announcement](https://blog.openalex.org/openalexs-sdg-tags-are-now-right-7-times-in-10-up-from-3/) and the [benchmarks](https://github.com/ourresearch/openalex-sdgs/blob/main/benchmarks/README.md):
- **LLM committee:** 2,000 random OpenAlex works, gold labels from two LLMs (Claude Opus 5.5 and GPT-6.1 Sol) using `harness/rubric.py`; F1 0.70 (0.67–0.73) against 0.29 for the old classifier.
- **Researchers ([Aurora survey](https://doi.org/10.5281/zenodo.3813230)):** 244 researchers judging; F1 75.5 against 63.6.
- **Weak spots:** SDGs 9, 10, 12, 14 and 17 below 0.50; tags scored 0.4–0.5 right 34% of the time.
- **Domain:** neither evaluation is in nanosciences, so ASTAS measures on its own corpus; the published numbers are the reference in the dissertation.

## Names (`config/sdgs.yaml`, checked 2026-12-01)

| # | Portuguese ([Ipea](https://www.ipea.gov.br/ods/)) | English ([OpenAlex](https://api.openalex.org/sdgs)) |
|---|---|---|
| 1 | Erradicação da Pobreza | No poverty |
| 2 | Fome Zero e Agricultura Sustentável | Zero hunger |
| 3 | Saúde e Bem-estar | Good health and well-being |
| 4 | Educação de Qualidade | Quality education |
| 5 | Igualdade de Gênero | Gender equality |
| 6 | Água Potável e Saneamento | Clean water and sanitation |
| 7 | Energia Acessível e Limpa | Affordable and clean energy |
| 8 | Trabalho Decente e Crescimento Econômico | Decent work and economic growth |
| 9 | Indústria, Inovação e Infraestrutura | Industry, innovation and infrastructure |
| 10 | Redução das Desigualdades | Reduced inequalities |
| 11 | Cidades e Comunidades Sustentáveis | Sustainable cities and communities |
| 12 | Consumo e Produção Sustentáveis | Responsible consumption and production |
| 13 | Ação Contra a Mudança Global do Clima | Climate action |
| 14 | Vida na Água | Life below water |
| 15 | Vida Terrestre | Life on land |
| 16 | Paz, Justiça e Instituições Eficazes | Peace, justice, and strong institutions |
| 17 | Parcerias e Meios de Implementação | Partnerships for the goals |

Short names for the tags ("ODS 13 · Clima") and the official colours are in the same file.

## Quantitative validation (same tests as the other algorithms)

| Test | How | Metric |
|---|---|---|
| Installation | `python -m classifier.head --check` recomputes the published scores | equal to published |
| Consistency | 3 full runs in separate processes; final score = mean | share of works with the same SDG set in all runs; mean [Jaccard](https://doi.org/10.1111/j.1469-8137.1912.tb05611.x); largest score difference |
| Coverage | Works with English title and abstract and ≥ 1 SDG | % with text, % with SDGs, SDGs per work |
| Diversity | SDG distribution in the program and per topic | goals present; normalized [Shannon](https://doi.org/10.1002/j.1538-7305.1948.tb01338.x) entropy ([Pielou](https://doi.org/10.1016/0022-5193(66)90013-0)) |
| Agreement | 30 works judged by a local LLM with OpenAlex's rubric, as for facets | precision, recall, F1 against the judge; kappa |

Score variations across GPU runs are expected ([PyTorch reproducibility](https://docs.pytorch.org/docs/stable/notes/randomness.html)), hence the mean. **Qualitative:** two statements in the questionnaire (`questionnaire.md`).

## On the dashboard (FR-D11)

| Where | What |
|---|---|
| Work | Tags right after the title ("ODS 13 · Clima"), official colour as a dot, full name as visually hidden text, and "Marcados automaticamente por IA; pode haver erros" below; only scores ≥ 0.5 |
| Topic | SDG distribution of its works ([Bar List](https://fuseui.overclk.tech/charts/bar-list.md)) |
| Início | "ODS do programa" card |
| Trabalhos | SDG filter |
| Como foi feito | How tagging works, that it is automatic, and the validation numbers |

- **No official icons or wheel**, only coloured text tags. The [UN guidelines](https://www.un.org/sustainabledevelopment/wp-content/uploads/2023/09/E_SDG_Guidelines_Sep20238.pdf) (read 2026-12-01) cover the logo, wheel and icons; informational use would not need permission anyway.
- **Colours** (guidelines p. 43 onwards): 1 `#E5243B`, 2 `#DDA63A`, 3 `#4C9F38`, 4 `#C5192D`, 5 `#FF3A21`, 6 `#26BDE2`, 7 `#FCC30B`, 8 `#A21942`, 9 `#FD6925`, 10 `#DD1367`, 11 `#FD9D24`, 12 `#BF8B2E`, 13 `#3F7E44`, 14 `#0A97D9`, 15 `#56C02B`, 16 `#00689D`, 17 `#19486A`. Light ones (e.g. 7) fail contrast with white text, so the colour is a dot or border and the text keeps the normal colour; the number is always written.

## ASTAS and the SDGs ("Como foi feito" and the paper)

The author's justification, not an automatic classification.

| SDG and target | Why |
|---|---|
| **9.5** Enhance scientific research | Gives the program a map of its own production for self-assessment and planning |
| **16.10** Public access to information | Makes the production already on TEDE navigable and public, without login |
| **4** Quality education | Helps newcomers and applicants understand the program's lines before choosing a theme and supervisor |
