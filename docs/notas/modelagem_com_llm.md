# Nota: modelagem de tópicos com texto preparado por LLM

Data: 2026-11-30. Hipótese de trabalho para a etapa 5 e candidata a artigo próprio.

Tudo aqui é ponto de partida tirado da literatura. Métodos, configuração do LLM e forma de montar o contexto são decididos por experimento nesta plataforma, com os números registrados em `docs/experimentos/`. O que a literatura indica pode não se repetir neste acervo.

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
  - [El Ghalayini et al. (ACDSA 2025)](https://doi.org/10.1109/ACDSA65407.2025.11166276) resumiram documentos longos com LLM antes do BERTopic e obtiveram tópicos melhores do que com os parágrafos originais.
  - [QualIT](https://arxiv.org/abs/2409.15626) (Amazon, 2024) extrai frases-chave por LLM antes de agrupar e supera o BERTopic em coerência e diversidade, mas custa cerca de 5× mais tempo (2 a 3 h contra cerca de 30 min do BERTopic no 20 Newsgroups, com o Claude 2.1).
  - [Viswanathan et al. (2023)](https://arxiv.org/abs/2307.00524) geram frases-chave por LLM orientadas à necessidade do agrupamento e juntam o vetor delas ao do documento. Só a instrução, sem exemplos, já ajuda.
- **Contra o resumo genérico:** [Petukhova, Matos-Carvalho e Fachada (2025)](https://doi.org/10.1016/j.ijcce.2024.11.004) mostram que resumir antes de agrupar **não melhora de forma consistente**, porque detalhes que separam os grupos se perdem.
- **O caminho que funciona:**
  - controlar o agrupamento com **instrução no embedding e pré-processamento por LLM** voltados a uma perspectiva ([Pang-Naylor et al., "Controllable Clustering with LLM-driven Embeddings", EMNLP 2025 Industry](https://doi.org/10.18653/v1/2025.emnlp-industry.48));
  - reescrever **por aspecto**, com embeddings com instrução e ajuste fino ([Fischer e Biemann, "Perspectives", 2026](https://arxiv.org/abs/2602.15540)). Eles usaram o Gemma 3 27B para reescrever e o [multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) para os vetores.
- **Por isso:** a entrada C não pode ser um resumo genérico. Precisa ser um **perfil orientado ao tema de pesquisa**, com campos fixos.

## Desenho da entrada C

1. **Contexto:** como montar o texto que o LLM lê é decidido por experimento (seção "Contexto longo" abaixo).
2. **Saída estruturada:** JSON validado por esquema ([saída estruturada do Ollama](https://docs.ollama.com/capabilities/structured-outputs) com [Pydantic](https://docs.pydantic.dev/latest/); a documentação recomenda temperatura 0 e repetir o esquema no prompt), com os campos:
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
   - temperatura 0, sementes e prompts versionados, e as saídas guardadas em cache;
   - o Qwen3 vem com o modo de raciocínio ligado; para saída estruturada ele é desligado (`enable_thinking=False` ou `/no_think`, ver o [cartão do modelo](https://huggingface.co/Qwen/Qwen3-14B)). A Qwen desaconselha decodificação gulosa no modo de raciocínio, então a temperatura 0 só vale com o raciocínio desligado, e isso entra na calibração (D43).
4. **Tradução:** o perfil já sai em inglês, o mesmo idioma da entrada A e do classificador do OpenAlex.
5. **Ferramentas:** as chamadas vão direto ao [Ollama](https://docs.ollama.com/), e os vetores ficam no [pgvector](https://github.com/pgvector/pgvector), que já está no projeto.
   - LangChain e ChromaDB funcionam, mas acrescentam camadas sem ganho aqui.
   - As comparações de 2026 apontam o pgvector como opção de produção, por juntar vetores e SQL e usar o backup do PostgreSQL, e o Chroma como opção de protótipo. Exemplos: [DEV Community](https://dev.to/peytongreen_dev/vector-databases-for-python-developers-pgvector-chroma-and-qdrant-compared-2026-5570), [aifoss.dev](http://aifoss.dev/blog/pgvector-vs-chroma-vs-qdrant-local-rag-2026/) e [PE Collective](https://pecollective.com/tools/chroma-vs-pgvector/), que tem uma visão menos categórica.

## Contexto longo: o que testar

**O problema:**
- Uma dissertação ou tese tem dezenas a centenas de páginas, então 1/5 dela passa facilmente de 10 mil palavras.
- Em português, isso dá algo como 15 a 25 mil tokens. A estimativa é conferida com o tokenizador do Qwen3 na etapa 4.
- Isso cabe nos 32.768 tokens nativos do [Qwen3-14B](https://huggingface.co/Qwen/Qwen3-14B), mas no limite.
- Caber não quer dizer ser bem usado:
  - os modelos usam pior a informação no meio de um contexto longo ([Liu et al., "Lost in the Middle", TACL 2024](https://aclanthology.org/2024.tacl-1.9/));
  - o contexto efetivo costuma ser bem menor que o anunciado: [RULER](https://arxiv.org/abs/2404.06654) mede o tamanho em que a acurácia se mantém, e no [NoLiMa](https://arxiv.org/abs/2502.05167) muitos modelos anunciados com 128K caem antes de 2K tokens quando a pergunta não repete as palavras do texto.

**Estratégias, todas com a mesma saída (perfil JSON com evidência):**

| ID | Estratégia | Custo | Risco |
|---|---|---|---|
| S1 | Só as seções curtas (resumo, introdução e conclusão) num prompt de 16K | baixo | perder métodos e resultados que só estão no corpo |
| S2 | Uma chamada por seção, cada uma extraindo os campos com evidência, e depois uma chamada que junta (map-reduce) | médio | a fusão pode perder detalhes ou duplicar |
| S3 | Recuperação por campo: o texto vai em trechos para o `document_chunk` (pgvector); para cada campo, os trechos mais próximos da descrição do campo entram no prompt | médio | trecho certo não recuperado |
| S4 | 1/5 do trabalho inteiro num prompt de 32K no Qwen3 (cache de cerca de 5,2 GB mais 9,3 GB do modelo, no limite dos 16 GB) | alto na GPU | memória e perda no meio |
| S5 | 1/5 ou mais num prompt pela API com contexto longo (GLM), como referência de teto | custo de API | dados saem da máquina, mas são públicos no TEDE |

**Como comparar (amostra de 20 trabalhos, a mesma da calibração D43):**
- evidência conferida no texto;
- campos preenchidos;
- concordância dos campos com o S5;
- tempo e memória.

Se a S3 não ganhar da S2, a recuperação sai e fica registrado o porquê.

**GLM na API:**
- O GLM-5.3-Flash custa US$ 0,15 por milhão de tokens de entrada e US$ 0,50 de saída, e o GLM-4.7-Flash é gratuito ([preços da Z.ai](https://docs.z.ai/guides/overview/pricing), conferidos em 2026-11-30).
- O tamanho do contexto não está na página oficial de preços. Fontes de terceiros dão 200K para o GLM-4.7-Flash ([TypingMind](https://custom.typingmind.com/tools/estimate-llm-usage-costs/zai/glm-4-7-flash), [OpenRouter](https://openrouter.ai/z-ai/glm-4.7-flash), que mostra 131K) e 1M para o GLM-5.3-Flash no OpenRouter. O valor é conferido na documentação da Z.ai antes de usar.
- Com 244 trabalhos e cerca de 30 mil tokens cada, a entrada soma uns 7,3 milhões de tokens, perto de US$ 1,10 no GLM-5.3-Flash. Cabe no limite de US$ 15.

## Configuração do LLM: o que testar

O Qwen3 tem modo de raciocínio, que pode ser ligado ou desligado pelo campo `think` do Ollama ([Thinking](https://docs.ollama.com/capabilities/thinking)). O raciocínio vem em `message.thinking`, separado da resposta.

A Qwen recomenda ([cartão do modelo](https://huggingface.co/Qwen/Qwen3-14B)):
- **com raciocínio:** temperatura 0,6, TopP 0,95 e TopK 20, sem decodificação gulosa;
- **sem raciocínio:** temperatura 0,7, TopP 0,8 e TopK 20.

A [documentação de saída estruturada do Ollama](https://docs.ollama.com/capabilities/structured-outputs) sugere temperatura 0. As duas recomendações se contradizem, então o teste decide:

| ID | Raciocínio | Temperatura |
|---|---|---|
| C1 | desligado | 0 |
| C2 | ligado | 0 |
| C3 | ligado | 0,5, subindo de 0,1 em 0,1 enquanto melhorar |

**Como medir:**
- cada configuração roda na amostra de 20 trabalhos, com os mesmos critérios da calibração D43: JSON válido, evidência conferida e concordância;
- com temperatura acima de 0, cada trabalho roda 3 vezes, para medir também a estabilidade;
- o tempo por trabalho entra na tabela, porque o raciocínio multiplica os tokens gerados.

## Métodos a testar com cada entrada

- NMF (linha de base);
- BERTopic com k-means e com HDBSCAN;
- vetores combinados de resumo e texto completo;
- embeddings com instrução orientada ao tema, por exemplo o [multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct), o mesmo do Perspectives;
- [k-LLMmeans](https://arxiv.org/abs/2502.09667) (resumos como centroides; aceito no ICLR 2026, com o título "Summaries as Centroids for Interpretable and Scalable Text Clustering");
- QualIT (frases-chave por LLM antes do agrupamento);
- TopicGPT (linha de base do Artigo 2).

Os mais caros entram se o tempo de GPU permitir: [ClusterLLM](https://arxiv.org/abs/2305.14871) e [SciTopic](https://arxiv.org/abs/2508.20514), que ajustam o modelo de embedding com tripletos gerados por LLM.

## Onde o LLM entra no BERTopic

O agrupamento continua com o BERTopic, e o LLM atua em três pontos, testados em separado para medir o efeito de cada um:

| Ponto | Como | Trabalho de referência |
|---|---|---|
| **Antes** (texto) | Reescrita por aspecto, que é a entrada C | Controllable Clustering (EMNLP 2025), Perspectives (2026) |
| **Antes** (vetor) | Embedding com instrução ("represente o tema de pesquisa deste texto"), sem reescrever | Perspectives: a instrução ajudou em 8 de 9 tarefas, a reescrita em 6 de 9 |
| **Durante** | Centroides escritos pelo LLM (k-LLMmeans) | k-LLMmeans (ICLR 2026) |
| **Depois** | Rótulos dos tópicos e frases-chave validadas por similaridade com o texto | Artigo 2 (rótulos) e QualIT |

O BERTopic aceita LLMs na etapa de representação dos tópicos ([documentação](https://maartengr.github.io/BERTopic/getting_started/representation/llm.html); versão 0.17.4 no PyPI em 2026-11-30). Com o Ollama, o caminho documentado é o `bertopic.representation.OpenAI` apontando para `http://localhost:11434/v1`. A outra forma é ajustar o BERTopic e depois nomear os tópicos com o Ollama, gravando com `update_topic_labels`. Os vetores já calculados entram pelo argumento `embeddings` ([Embeddings](https://maartengr.github.io/BERTopic/getting_started/embeddings/embeddings.html)).

**Guias práticos:**
- [Topic Modeling with Llama 2](https://www.maartengrootendorst.com/blog/llama2-topic/), do autor do BERTopic;
- [BERTopic with Local LLM Labeling (Llama.cpp + Ollama)](https://medium.com/data-science-collective/bertopic-with-local-llm-labeling-llama-cpp-ollama-a-practical-guide-45314e80d723);
- [Advanced Topic Modeling with LLMs](https://towardsdatascience.com/advanced-topic-modeling-with-llms/), na Towards Data Science.

Nenhum desses guias reescreve o documento antes de agrupar: todos usam o LLM depois, para nomear. A reescrita antes do agrupamento só aparece nos artigos acima.

## Limitações de cada trabalho e o que testar aqui

| Trabalho | O que fez | Limitações (declaradas ou observadas) | O que testar no ASTAS |
|---|---|---|---|
| Petukhova et al. 2025 | Comparou embeddings de LLM e resumo antes de agrupar | O resumo genérico não melhorou de forma consistente; resumidores antigos | Incluir um resumo livre como controle negativo contra o perfil por aspecto |
| El Ghalayini et al. 2025 (ACDSA) | Resumos por LLM antes do BERTopic em documentos longos | Conferência curta; a linha de base foi só parágrafos; um modelo | Comparar contra o texto completo segmentado (entrada B) e contra os metadados (entrada A) |
| Controllable Clustering (EMNLP 2025) | Instrução no embedding e pré-processamento por LLM (incluir ou excluir aspectos) | Poucos conjuntos e poucos LLMs; ganho num aspecto custa perda em outro; a instrução só funciona em embeddings derivados de LLM | Medir se o perfil por aspecto melhora o tema e piora outro eixo (por exemplo, a concordância com os orientadores) |
| Perspectives (Fischer e Biemann, 2026) | Reescrita por aspecto (resumo ou frases-chave), instrução e ajuste fino com SetFit; Gemma 3 27B e multilingual-e5-large-instruct | Um LLM e um embedding; prompts pouco explorados; poucos exemplos e sensíveis à escolha; a reescrita ganhou em 6 de 9 conjuntos, e a instrução em 8 de 9 nas linhas de resumo (7 de 9 no texto original) | Dois LLMs locais e duas versões do prompt; instrução sozinha como variante barata |
| QualIT (Amazon, 2024) | Frases-chave por LLM, filtradas por coerência (corte de 10%), k-means em 2 níveis | Avaliado só no 20 Newsgroups, em inglês, com o Claude 2.1; 2 a 3 h contra 30 min do BERTopic; com 40 ou 50 tópicos o BERTopic fica um pouco à frente em coerência (61% contra 62%); os 70% do resumo são o pico com 20 tópicos | Frases-chave com o mesmo filtro de similaridade; tempo medido na A4000 |
| k-LLMmeans (ICLR 2026) | O LLM resume cada grupo e o resumo vira o centroide | Não supera os métodos mais caros; depende da qualidade do embedding e do resumo | Como variante de agrupamento com as três entradas |
| TopicGPT (Artigo 2) | O LLM escreve os tópicos | Ficou em último no Artigo 2: tópicos amplos e instáveis, dependentes da ordem de leitura | Só como linha de base |
| ClusterLLM e SciTopic | Ajuste fino do embedding com tripletos julgados por LLM | Custo de muitas consultas e de treino | Só se as variantes baratas não bastarem |

## Erros da hipótese inicial, já corrigidos

- **Resumo genérico:** não funciona de forma consistente (Petukhova et al., 2025). Virou um perfil por aspecto, com campos fixos.
- **ChromaDB e LangChain:** desnecessários, porque os vetores já ficam no pgvector e as chamadas vão direto ao Ollama. A **recuperação de trechos (RAG)** em si não foi descartada: entra como uma das estratégias de contexto testadas abaixo e só fica se ajudar.
- **BERTopic como auxiliar do LLM:** o mais comum é o contrário, com o LLM preparando ou nomeando e o BERTopic agrupando.
- **Escolher o modelo pela concordância com o OpenAlex:** circular. O OpenAlex fica como validação externa (D41).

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

## Fontes (conferidas em 2026-11-30: título, autores e números citados)

- El Ghalayini, Liu, Patel, Amanzai e Patel (2025), ACDSA (doi:10.1109/ACDSA65407.2025.11166276).
- Petukhova, Matos-Carvalho, Fachada (2025), *Int. J. Cognitive Computing in Engineering* 6:100–108 (doi:10.1016/j.ijcce.2024.11.004).
- Pang-Naylor et al. (2025), Controllable Clustering with LLM-driven Embeddings, EMNLP 2025 Industry, p. 686–702 (doi:10.18653/v1/2025.emnlp-industry.48).
- Fischer e Biemann (2026), Perspectives: interactive document clustering in the Discourse Analysis Tool Suite: https://arxiv.org/abs/2602.15540
- Viswanathan et al. (2023), Large Language Models Enable Few-Shot Clustering: https://arxiv.org/abs/2307.00524
- QualIT: https://arxiv.org/abs/2409.15626
- Diaz-Rodriguez (2026), Summaries as Centroids (k-LLMmeans), ICLR 2026: https://arxiv.org/abs/2502.09667
- ClusterLLM: https://arxiv.org/abs/2305.14871
- GoalEx: https://arxiv.org/abs/2305.13749
- SciTopic: https://arxiv.org/abs/2508.20514
- Investigating the Impact of Text Summarization on Topic Modeling: https://arxiv.org/abs/2410.09063
