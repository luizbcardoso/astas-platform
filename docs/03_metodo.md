# 03 Método

## Tópicos locais

Os métodos, a configuração do LLM e o contexto partem da literatura, mas a escolha é feita por experimento nesta plataforma. Nada aqui é resultado antes de testado.

Três entradas, comparadas pelos mesmos métodos e métricas (detalhes em `notas/modelagem_com_llm.md`):

| Entrada | Conteúdo |
|---|---|
| A. Metadados EN | título, resumo e palavras-chave em inglês (linha de base do Artigo 2) |
| B. Texto completo PT | resumo, introdução e conclusão extraídos do PDF (D70); resultados só se a extração deles se mostrar confiável |
| C. Perfil por LLM (EN) | texto estruturado por aspectos (problema, nanossistema, métodos, aplicação, achados), gerado a partir de A e B, com uma evidência literal por campo |

- **Métodos:** NMF ([scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.NMF.html); linha de base, reproduzindo o Artigo 2), [BERTopic](https://maartengr.github.io/BERTopic/), vetores combinados, embeddings com instrução, k-LLMmeans, QualIT e TopicGPT. Os métodos caros (ClusterLLM, SciTopic) entram se houver tempo de GPU.
- **Escolha:** só critérios internos, isto é, a regra de escolha v2 do Artigo 2 mais as checagens independentes (texto completo, bootstrap, mesmos trabalhos). O OpenAlex, a tendência e o questionário **não** entram na escolha: são a validação externa, feita depois (D41).
- **Contexto e configuração do LLM (D53):** decididos por experimento na amostra de calibração, sem fixar antes. São 5 estratégias de contexto (só seções curtas; uma chamada por seção e depois a fusão; recuperação de trechos por campo; 1/5 do trabalho no Qwen3 com 32K; contexto longo pela API como teto) e 3 configurações do Qwen3 (sem raciocínio e temperatura 0; com raciocínio e temperatura 0; com raciocínio a partir de 0,5). O ponto de partida vem da literatura, e o detalhe está em `notas/modelagem_com_llm.md`. O Ollama precisa de `num_ctx` explícito ([FAQ](https://docs.ollama.com/faq)): sem isso, na A4000, o padrão é 4K ([Context length](https://docs.ollama.com/context-length)). A saída é JSON validado por esquema ([saída estruturada](https://docs.ollama.com/capabilities/structured-outputs) com Pydantic).
- **Calibração do LLM (D43):** antes de gerar os 244 perfis, uma amostra de 20 trabalhos é processada pelo modelo local e pela API externa. O local fica como principal se: o JSON for válido em pelo menos 99% dos casos, a evidência conferir no texto em pelo menos 95% dos campos e a concordância com a API tiver kappa de pelo menos 0,70 (no Artigo 2, os dois modelos chegaram a cerca de 0,75). Se não, o local vira alternativa e a API vira a principal. O provedor e o modelo de cada saída ficam registrados.
- **Extração de PDF (D70):** texto direto do PDF, em Python e na CPU, com a cascata PyMuPDF → pypdf → OCR só nas páginas que falham. As seções vêm dos marcadores do PDF, do sumário impresso e de padrões de título, e a versão final do trabalho é escolhida antes (D71). O guia, o código de referência e os números estão em `guias/extracao_pdf/`.
  - **Teste nos 244 trabalhos:** introdução em 244, conclusão em 243 (a que falta é de versão parcial), 0,65 s por trabalho.
  - **Contexto:** resumo, abstract, introdução e conclusão somam uma mediana de 14,6 mil caracteres, com máximo de 34 mil. Cabe nos 16K da estratégia S1.
  - **OCR:** fica preparado como camada 3, com o [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) (e o [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) como alternativa), escolhidos pelo [OmniDocBench](https://github.com/opendatalab/OmniDocBench). No PPGNano nenhuma página de contexto precisa dele.
  - **Docling:** testado na GPU (`guias/docling_docker.md`), fica disponível para tabelas e figuras. Não é a base, porque errou títulos e é cerca de 30 vezes mais lento.

## Ponte com o OpenAlex

Um gera, o outro compara. O modelo local encontra os tópicos só nos textos do programa. O [classificador do OpenAlex](https://github.com/ourresearch/openalex-topic-classification) coloca cada trabalho na [taxonomia mundial](https://docs.openalex.org/api-entities/topics). Os dois só se cruzam depois.

```mermaid
flowchart LR
    T[Textos do programa] --> M[Modelo de tópicos] --> L[Tópicos T01..Tn]
    T --> C[Classificador OpenAlex] --> H[Domain > Field > Subfield > Topic]
    L --> X[Cruzamento por trabalho]
    H --> X
    X --> R[Tendência mundo e Brasil, ausência, literatura relacionada]
```

- **Cruzamento:** para cada tópico local, a distribuição dos seus trabalhos em cada nível da hierarquia e a AMI por nível.
- **Pegada:** os tópicos do OpenAlex com pelo menos 2 trabalhos do tópico local.
- **Períodos:** no PPGNano, 2008–2014, 2015–2020 e 2021–2026 (os do Artigo 2); nos outros programas, três períodos de mesma duração a partir do primeiro ano.
- **Tendência:** a participação anual da pegada no total de publicações (mundo e Brasil), comparada com a evolução local.
- **Ausência:** períodos com poucos registros mundiais e o programa ativo no tema. É um indício e nunca uma prova (`notas/openalex_ausencia.md`).

## Resumo em inglês para os classificadores

O classificador de tópicos e o de ODS do OpenAlex usam título e resumo em inglês. A fonte, em ordem:
1. o abstract dos metadados do TEDE;
2. o abstract do próprio PDF (seção `abstract` da extração, D70);
3. se o trabalho não tem abstract em lugar nenhum, uma tradução por IA do resumo original em português, marcada como IA em `Paper.provenance` e com o selo na dashboard.

As análises são repetidas sem os trabalhos do item 3, para mostrar o efeito.

## ODS (RF-A17)

Os ODS vêm junto com a classificação do OpenAlex. O modelo é o [classificador aberto do OpenAlex](https://github.com/ourresearch/openalex-sdgs), rodado localmente com o limiar padrão de 0,4. Os testes são os mesmos dos outros algoritmos:
- **instalação:** os scores publicados são refeitos;
- **consistência:** 3 execuções, das quais se tira a média;
- **disponibilidade:** quantos trabalhos têm ODS;
- **diversidade:** quantos objetivos aparecem, com a entropia normalizada;
- **concordância:** um LLM local julga 30 trabalhos com a rubrica do OpenAlex.

A validação qualitativa são duas perguntas do questionário. Os números publicados pelo OpenAlex (F1 de 0,70, com gabarito de LLMs em trabalhos gerais) servem de referência. Detalhes em `notas/ods.md`.

## Uso da GPU

A A4000 tem 16 GB. Os jobs de GPU rodam um de cada vez, e antes de cada um o worker descarrega o modelo do Ollama (`keep_alive: 0`, ver [FAQ](https://docs.ollama.com/faq)).

| Job | Modelo | Memória medida ou estimada |
|---|---|---|
| Extração de PDF | CPU (PyMuPDF e pypdf); OCR na GPU só se preciso | 0,65 s por trabalho; Docling na GPU só para tabelas |
| Classificador de tópicos do OpenAlex v2 | Qwen3-8B com a camada de 4.516 tópicos, em 8 bits ([bitsandbytes](https://huggingface.co/docs/bitsandbytes/main/en/index)); entrada título, resumo (4.000 caracteres) e local de publicação, cortada em 384 tokens ([v2](https://github.com/ourresearch/openalex-topic-classification)) | 8,3 GB; 488 classificações em 81 s no Artigo 2. Em bf16 precisaria de cerca de 25 GB |
| ODS | Qwen3-Embedding-0.6B mais a camada de 17 objetivos | pouco mais de 1 GB |
| Embeddings | BGE-M3, SPECTER2 e outros | a medir |
| LLM | Qwen3-14B no Ollama | cerca de 9,3 GB mais o contexto |

O classificador de tópicos e o Qwen3-14B juntos passam de 16 GB, por isso nunca rodam ao mesmo tempo.

## Literatura relacionada (RF-A09)

1. **Candidatos:** artigos da pegada no OpenAlex, mais uma busca textual com os termos do tópico, tudo em cache. Custo na [API do OpenAlex](https://help.openalex.org/how-to-use-the-api/rate-limits-and-authentication) (conferido em 2026-11-30): sem chave há um orçamento diário de US$ 0,10 e com a chave gratuita, de US$ 1; cada consulta por id custa 0, cada lista US$ 0,0001 e cada busca US$ 0,001; até 30 pedidos por segundo com chave.
2. **Pontuação:** `a·cosseno(BGE-M3) + b·BM25 + c·sobreposição de tópicos OpenAlex`, com pesos ajustados numa validação pequena. Base: BM25 ([Robertson e Zaragoza, 2009](https://doi.org/10.1561/1500000019)) e busca densa ([Karpukhin et al., 2020](https://doi.org/10.18653/v1/2020.emnlp-main.550)).
3. **Saída:** os N primeiros por tópico e por trabalho, com o motivo da escolha.
4. **Avaliação:** precisão@10 contra duas linhas de base (só textual e só semântica), como em [Järvelin e Kekäläinen (2002)](https://doi.org/10.1145/582415.582418).

## Verificação quantitativa (RF-A11)

Todas as métricas são calculadas no total da execução e por tópico.

| Métrica | Mede |
|---|---|
| NPMI (no texto modelado e numa referência externa) e C_V | Coerência das palavras do tópico |
| Diversidade | Repetição de palavras entre tópicos |
| Cobertura | Parte dos trabalhos que recebem tópico |
| Silhueta (SPECTER2) | Separação dos grupos |
| Estabilidade (ARI entre sementes e bootstrap) | Repetibilidade |
| Lift no texto completo | Concordância com o texto completo |
| AMI com orientadores e com o OpenAlex | Concordância com outras divisões dos mesmos trabalhos |
| Nota de 2 LLMs (com alfa de Krippendorff) | Legibilidade, que entra como um critério entre vários |
| Reatribuição pelos rótulos (acurácia, kappa) | Qualidade dos rótulos |
| Precisão@10 | Literatura relacionada |

## Verificação qualitativa (questionário)

O texto das perguntas, o fluxo e a página do admin estão em `questionario.md`, que é a fonte única. Aqui fica só o método.

**Objetivo:** validar os tópicos, isto é, saber se a área de pesquisa que a pessoa conhece aparece bem representada. Os ODS entram com duas afirmações. Usabilidade e comparação de trabalhos ficam de fora (D64, D75).

**Simples de propósito:**
- formulários longos têm menos participação e respostas de pior qualidade ([Galesic e Bosnjak, 2009](https://doi.org/10.1093/poq/nfp031));
- quem responde pode ser um discente que acabou de entrar e ainda não tem área definida, um egresso com linha firmada, um docente do programa ou de fora, ou alguém da coordenação com visão geral;
- tudo é opcional, e cada pessoa avalia a área que conhece ou o conjunto.

**Formato:**
- Google Forms, sem coletar e-mail nem nome;
- cada afirmação é uma pergunta de múltipla escolha separada (D67), com 5 pontos (Discordo totalmente … Concordo totalmente) e a opção "Não sei avaliar / não vi";
- essa opção fica separada do ponto neutro, para não misturar falta de opinião ou de exposição com opinião neutra ([Krosnick et al., 2002](https://doi.org/10.1086/341394));
- o CSV oficial do Forms é lido por um livro de códigos (D66, `config/questionario.yaml`).

**Análise (RF-A16), com os métodos usuais para itens de escala:**
- **Itens ordinais:** mediana, intervalo interquartil e parte de "concordo" mais "concordo totalmente", sem média ([Jamieson, 2004](https://doi.org/10.1111/j.1365-2929.2004.02012.x); [Sullivan e Artino, 2013](https://doi.org/10.4300/JGME-5-4-18)). Os números vêm sempre com o n.
- **"Não sei avaliar / não vi":** contado à parte e fora da mediana.
- **Gráfico:** barras empilhadas divergentes, centradas no neutro ([Heiberger e Robbins, 2014](https://doi.org/10.18637/jss.v057.i05)).
- **Recortes:** por função e por grande área de formação, só descritivos.
- **Elo com a frente quantitativa:** a mediana humana de cada tópico ao lado das métricas dele, da versão congelada que os participantes viram. O Spearman é calculado só com pelo menos 5 tópicos que tenham 3 avaliações ou mais, e é tratado como exploratório.
- **Comentário final (único campo de texto):** análise de conteúdo por categorias, feita à mão (Bardin, 2016, ISBN 978-85-62938-04-7; procedimento em [Braun e Clarke, 2006](https://doi.org/10.1191/1478088706qp063oa)).

**Privacidade:** nenhuma célula ou cruzamento com menos de 3 respostas é divulgado. A coordenação é somada aos docentes, as áreas de formação são agrupadas em 5, e os comentários são revisados antes de impressos.

**Limites:**
- sem login, respostas duplicadas não são detectáveis;
- todas as afirmações são positivas (possível viés de aquiescência), compensado por afirmações concretas;
- quem responde já viu o que avalia.

**Situação:** o projeto aguarda o parecer do CEP. Antes da aprovação, só há o teste com o Luiz e o orientador.
