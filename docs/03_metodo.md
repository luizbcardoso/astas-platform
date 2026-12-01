# 03 Método

## Tópicos locais

Os métodos, a configuração do LLM e o contexto partem da literatura, mas a escolha é feita por experimento nesta plataforma. Nada aqui é resultado antes de testado.

Três entradas, comparadas pelos mesmos métodos e métricas (detalhes em `notas/modelagem_com_llm.md`):

| Entrada | Conteúdo |
|---|---|
| A. Metadados EN | título, resumo e palavras-chave em inglês (linha de base do Artigo 2) |
| B. Texto completo PT | introdução, resultados e conclusão extraídos do PDF |
| C. Perfil por LLM (EN) | texto estruturado por aspectos (problema, nanossistema, métodos, aplicação, achados), gerado a partir de A e B, com uma evidência literal por campo |

- **Métodos:** NMF ([scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.NMF.html); linha de base, reproduzindo o Artigo 2), [BERTopic](https://maartengr.github.io/BERTopic/), vetores combinados, embeddings com instrução, k-LLMmeans, QualIT e TopicGPT. Os métodos caros (ClusterLLM, SciTopic) entram se houver tempo de GPU.
- **Escolha:** só critérios internos, isto é, a regra de escolha v2 do Artigo 2 mais as checagens independentes (texto completo, bootstrap, mesmos trabalhos). O OpenAlex, a tendência e o questionário **não** entram na escolha: são a validação externa, feita depois (D41).
- **Contexto e configuração do LLM (D53):** decididos por experimento na amostra de calibração, sem fixar antes. São 5 estratégias de contexto (só seções curtas; uma chamada por seção e depois a fusão; recuperação de trechos por campo; 1/5 do trabalho no Qwen3 com 32K; contexto longo pela API como teto) e 3 configurações do Qwen3 (sem raciocínio e temperatura 0; com raciocínio e temperatura 0; com raciocínio a partir de 0,5). O ponto de partida vem da literatura, e o detalhe está em `notas/modelagem_com_llm.md`. O Ollama precisa de `num_ctx` explícito ([FAQ](https://docs.ollama.com/faq)): sem isso, na A4000, o padrão é 4K ([Context length](https://docs.ollama.com/context-length)). A saída é JSON validado por esquema ([saída estruturada](https://docs.ollama.com/capabilities/structured-outputs) com Pydantic).
- **Calibração do LLM (D43):** antes de gerar os 244 perfis, uma amostra de 20 trabalhos é processada pelo modelo local e pela API externa. O local fica como principal se: o JSON for válido em pelo menos 99% dos casos, a evidência conferir no texto em pelo menos 95% dos campos e a concordância com a API for comparável à concordância entre os dois modelos do Artigo 2 (kappa de cerca de 0,75). Se não, o local vira alternativa e a API vira a principal. O provedor e o modelo de cada saída ficam registrados.
- **Extração de PDF (D52):** o [Docling](https://docling-project.github.io/docling/) na GPU é o extrator padrão (`AcceleratorDevice.CUDA`, ver [GPU](https://docling-project.github.io/docling/usage/gpu/)).
  - Ele roda em CUDA como biblioteca dentro do worker, com o PyTorch da mesma versão de CUDA da imagem. O driver do host (CUDA 13.2) aceita as rodas `cu130`.
  - A outra opção é o [docling-serve](https://github.com/docling-project/docling-serve) como serviço à parte (imagens `docling-serve-cu128` e `-cu130`, sem tag `latest`, sempre com a versão fixada). Ela fica como alternativa, porque a imagem `cu128` já veio com o `onnxruntime` de CPU no lugar do de GPU ([issue #2528](https://github.com/docling-project/docling/issues/2528)).
  - O teste de pronto é o log mostrar `cuda` como dispositivo e as páginas por segundo.
  - O guia oficial dá cerca de 4 páginas por segundo numa RTX 5070 sem OCR; a A4000 é medida. Ele é conferido em cerca de 30 PDFs do acervo contra o [pymupdf4llm](https://pymupdf.readthedocs.io/en/latest/pymupdf4llm/) (linha de base). Critérios: introdução e conclusão encontradas, similaridade com o texto que o DSpace extrai, páginas por segundo e memória de GPU. Só se o Docling falhar entram os outros: [MinerU2.5-Pro](https://github.com/opendatalab/MinerU), [Marker](https://github.com/datalab-to/marker), [PaddleOCR-VL-1.6](https://github.com/PaddlePaddle/PaddleOCR) e [GLM-OCR](https://github.com/zai-org/GLM-OCR) (referência: [OmniDocBench](https://github.com/opendatalab/OmniDocBench)).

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
| Extração de PDF | Docling na GPU | a medir (E4-01) |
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

## Verificação qualitativa (questionário, rascunho)

**Objetivo:** só validar os tópicos, isto é, se a área de pesquisa que a pessoa conhece aparece bem representada. Os ODS entram como adicional. Usabilidade e comparação de trabalhos ficam de fora (D64).

**Simples de propósito:**
- formulários longos têm menos participação e respostas de pior qualidade ([Galesic e Bosnjak, 2009](https://doi.org/10.1093/poq/nfp031));
- quem responde pode ser um discente que acabou de entrar e ainda não tem área definida, um egresso com linha firmada, um docente interno ou externo, ou alguém da coordenação com visão geral;
- tudo é opcional, e cada pessoa avalia a área que conhece.

**Formato:**
- Google Forms, sem coletar e-mail nem nome;
- escala de 5 pontos (Discordo totalmente … Concordo totalmente) mais **Não sei avaliar**;
- o tipo de pergunta do Forms é escolhido no E11-01. A "Escala linear" exporta o número, mas não tem espaço para o "Não sei avaliar". A "Grade de múltipla escolha" e a "Múltipla escolha" aceitam a opção extra e exportam o texto da opção ([guia](https://doc2form.dev/blog/multiple-choice-grid-google-forms/));
- o "Não sei avaliar" fica separado do ponto neutro: quem não conhece o assunto não é obrigado a escolher o meio da escala, o que misturaria falta de opinião com opinião neutra ([Krosnick et al., 2002](https://doi.org/10.1086/341394)).

| Seção | Perguntas | Tipo |
|---|---|---|
| 0. Consentimento | Termo aprovado pelo CEP | aceite |
| 1. Perfil | Função no programa: discente de mestrado, discente de doutorado, egresso, docente do programa, docente externo, coordenação ou gestão | múltipla escolha |
| | Área de formação (`config/areas_formacao.yaml`, mais "Outra") | lista |
| 2. Área avaliada | Tópico (T01…Tn) mais próximo da sua área de pesquisa ou de uma área que você conhece; ou "Ainda não tenho área definida / prefiro avaliar o conjunto", que pula para a seção 4 | lista |
| 3. O tópico escolhido | O tópico representa bem essa área. O nome do tópico descreve bem o tema. Os trabalhos do tópico pertencem a ele. O equivalente na literatura mundial faz sentido | escala |
| 4. O conjunto | Os tópicos, juntos, representam a produção do programa. Não falta nenhum tema importante. O sistema ajuda a entender as linhas do programa | escala |
| 5. ODS (adicional) | Os ODS marcados nos trabalhos que vi fazem sentido. Os ODS ajudam a ver a contribuição do programa | escala |
| 6. Comentário | Comentário livre | texto, opcional |

São 2 perguntas de perfil, 1 de escolha, até 9 afirmações e 1 campo aberto, o que dá cerca de 5 minutos.

**Exportação (D66):**
- **Como:** ao fim da coleta, desligar "Aceitando respostas" e baixar pelo caminho oficial, Respostas → Mais → **Baixar respostas (.csv)** ([ajuda do Google](https://support.google.com/docs/answer/139706)). Assim o número de respostas exportadas é o número relatado.
- **Forma do arquivo:** uma linha por pessoa e uma coluna por pergunta, e as linhas de uma grade viram colunas `Pergunta [linha]`.
- **Ordem:** o CSV não vem ordenado por data, e a ordem não importa para a análise.
- **Leitura no painel:**
  - um livro de códigos (`config/questionario.yaml`) liga cada coluna, pelo texto exato da pergunta, a um código de item (por exemplo, `Q3_1`);
  - também liga cada rótulo da escala a um número de 1 a 5, com "Não sei avaliar" como ausente e contado à parte;
  - a leitura não depende da posição das colunas;
  - o arquivo é lido em UTF-8, por causa dos acentos;
  - uma coluna sem correspondência no livro de códigos gera erro legível;
  - o arquivo original fica intacto.
- **Fora:** a API do Forms ([`forms.responses`](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses)) também entrega as respostas, mas exige um projeto no Google Cloud e OAuth. Para uma coleta única, o CSV basta.

**Análise (RF-A16), com os métodos usuais para itens de escala:**
- **Itens tratados como ordinais:** mediana, intervalo interquartil e parte de "concordo" e "concordo totalmente" por item, sem média ([Jamieson, 2004](https://doi.org/10.1111/j.1365-2929.2004.02012.x); [Sullivan e Artino, 2013](https://doi.org/10.4300/JGME-5-4-18)).
- **"Não sei avaliar":** contado à parte e fora da mediana.
- **Gráfico:** barras empilhadas divergentes, centradas no neutro, por item e por tópico ([Heiberger e Robbins, 2014](https://doi.org/10.18637/jss.v057.i05)).
- **Recortes:** o mesmo gráfico por função no programa e por área de formação, só descritivo.
- **Escolhas da seção 2:** quantos escolheram cada tópico e quantos não tinham área definida.
- **Elo com a frente quantitativa:** Spearman entre a mediana de cada tópico e as métricas dele, só nos tópicos com pelo menos 3 avaliações.
- **Comentários:** análise de conteúdo por categorias (Bardin, 2016, ISBN 978-85-62938-04-7; procedimento em [Braun e Clarke, 2006](https://doi.org/10.1191/1478088706qp063oa)), feita à mão.

**Privacidade:** grupos com menos de 3 respostas não são divulgados. A coordenação é um grupo pequeno, e por isso entra junto com os docentes no relatório.

**Situação:** o projeto aguarda o parecer do CEP. Antes da aprovação só há piloto, feito pela equipe da pesquisa.
