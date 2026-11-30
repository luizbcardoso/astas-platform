# Nota: modelagem de tópicos com texto preparado por LLM

Data: 2026-11-30. Hipótese de trabalho para a etapa 5 e candidata a artigo próprio.

## Hipótese

Um texto escrito por LLM, curto e voltado ao tema de pesquisa, montado a partir dos metadados e do PDF (palavras-chave, resumo, introdução, resultados e conclusão), produz tópicos melhores do que os metadados sozinhos ou o PDF sozinho. Isso pesa mais num programa multidisciplinar como o PPGNano.

A hipótese é testada contra duas linhas de base:

| Entrada | Conteúdo | Observação |
|---|---|---|
| **A. Metadados EN** | título, resumo e palavras-chave em inglês | linha de base do Artigo 2 |
| **B. Texto completo PT** | introdução, resultados e conclusão extraídos do PDF | só existe em português; o idioma é uma limitação justa |
| **C. Perfil por LLM (EN)** | texto estruturado gerado a partir de A e B | a hipótese |

## O que a literatura diz (busca de 2026-11-30)

- **A favor:**
  - El Ghalayini et al. (ACDSA 2025) resumiram documentos longos com LLM antes do BERTopic e obtiveram tópicos melhores do que com os parágrafos originais.
  - QualIT (Amazon, 2024) extrai frases-chave por LLM antes de agrupar e supera o BERTopic em coerência e diversidade, mas custa cerca de 5× mais tempo.
- **Contra o resumo genérico:** Petukhova, Matos-Carvalho e Fachada (2025) mostram que resumir antes de agrupar **não melhora de forma consistente**, porque detalhes que separam os grupos se perdem.
- **O caminho que funciona:**
  - reescrever o texto **orientado a um aspecto**, mantendo o que importa para o agrupamento e retirando o que confunde ("Controllable Clustering with LLM-driven Embeddings", EMNLP 2025 Industry);
  - reescrita orientada a aspecto, mais embeddings com instrução, mais ajuste fino ("Perspectives", 2026).
- **Por isso:** a entrada C não pode ser um resumo genérico. Precisa ser um **perfil orientado ao tema de pesquisa**, com campos fixos.

## Desenho da entrada C

1. **Contexto:** os metadados e as seções extraídas do PDF cabem inteiros no prompt de cada trabalho (introdução e conclusão têm mediana de cerca de 1.500 palavras). **Não é preciso RAG** para gerar o perfil. O corpo inteiro, quando for necessário, é resumido por seção e depois os resumos são juntados.
2. **Saída estruturada:** JSON validado por esquema (saída estruturada do Ollama + Pydantic), com os campos:
   - `research_problem`;
   - `nanosystem`;
   - `methods[]`;
   - `application`;
   - `main_findings`;
   - `keywords_en[]`;
   - `evidence` (um trecho literal do texto para cada campo).

   Os campos seguem as facetas do Artigo 2. O texto que vai para a modelagem é montado a partir desses campos.
3. **Controle de alucinação:**
   - cada `evidence` precisa aparecer no texto de origem (busca exata ou aproximada); campo sem evidência é descartado;
   - cada palavra-chave é marcada como presente ou ausente no texto do autor;
   - dois modelos locais geram o perfil, e a concordância é medida;
   - uma amostra é lida por uma pessoa;
   - temperatura 0, sementes e prompts versionados, e as saídas guardadas em cache.
4. **Tradução:** o perfil já sai em inglês, o mesmo idioma da entrada A e do classificador do OpenAlex.
5. **Ferramentas:** as chamadas vão direto ao Ollama, e os vetores ficam no pgvector, que já está no projeto.
   - LangChain e ChromaDB funcionam, mas acrescentam camadas sem ganho aqui.
   - As comparações de 2026 apontam o pgvector como opção de produção e o Chroma como opção de protótipo.

## Métodos a testar com cada entrada

- NMF (linha de base);
- BERTopic com k-means e com HDBSCAN;
- vetores combinados de resumo e texto completo;
- embeddings com instrução orientada ao tema, por exemplo um modelo de embedding com prefixo de instrução (a conferir);
- k-LLMmeans (resumos como centroides, ICLR 2026);
- QualIT (frases-chave por LLM antes do agrupamento);
- TopicGPT (linha de base do Artigo 2).

Os mais caros entram se o tempo de GPU permitir: ClusterLLM e SciTopic, que ajustam o modelo de embedding com tripletos gerados por LLM.

## A questão ética e de método

Os tópicos da entrada C nascem da **interpretação** do LLM sobre o texto do autor, e não das palavras do autor. É por isso que:
- A e B ficam como linhas de base;
- a fidelidade do perfil é medida pela evidência e pela concordância entre modelos;
- os resultados mostram quanto da estrutura muda entre A, B e C (AMI) e se a mudança melhora as métricas e a avaliação humana.

É uma contribuição publicável: o efeito de um texto mediado por IA na descrição da produção científica, com controle de fidelidade.

## Riscos

- Perda de detalhe ao resumir, como a literatura alerta. Mitigação: perfil por aspectos, sem resumo livre.
- Os LLMs tendem a padronizar o vocabulário, o que pode juntar demais os tópicos. Mitigação: medir a diversidade e comparar com A e B.
- Custo: cerca de 244 chamadas por modelo e por versão do prompt. No PPGNano isso é viável na GPU local.

## Fontes (todas a conferir antes de citar)

- El Ghalayini et al. (2025), ACDSA (doi:10.1109/ACDSA65407.2025.11166276).
- Petukhova, Matos-Carvalho, Fachada (2025), *Int. J. Cognitive Computing in Engineering* 6:100–108 (doi:10.1016/j.ijcce.2024.11.004).
- Controllable Clustering with LLM-driven Embeddings, EMNLP 2025 Industry: https://aclanthology.org/2025.emnlp-industry.48.pdf
- Perspectives: https://arxiv.org/abs/2602.15540
- QualIT: https://arxiv.org/abs/2409.15626
- k-LLMmeans: https://arxiv.org/abs/2502.09667
- ClusterLLM: https://arxiv.org/abs/2305.14871
- GoalEx: https://arxiv.org/abs/2305.13749
- SciTopic: https://arxiv.org/abs/2508.20514
- Investigating the Impact of Text Summarization on Topic Modeling: https://arxiv.org/abs/2410.09063
