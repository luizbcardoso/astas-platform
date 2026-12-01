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

Acompanha os tópicos na dissertação: cada tópico local ganha o perfil de ODS dos seus trabalhos. Detalhes em `notas/ods.md`.

- **Classificador:** o do OpenAlex desde outubro de 2026, aberto ([repositório](https://github.com/ourresearch/openalex-sdgs); código MIT, pesos CC0).
  - Um LLM julgou cerca de 200 mil trabalhos, objetivo por objetivo, e uma camada de 17 × 1.024 pesos aprendeu esses julgamentos.
  - A entrada é o vetor do [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) sobre o texto `Title: … Abstract: … Venue: …`, cortado em 2.000 caracteres (`classifier/embed.py`).
- **No ASTAS:**
  - roda local, na GPU ou mesmo na CPU, porque o modelo de embedding é pequeno;
  - usa título e resumo em inglês, iguais aos da entrada A;
  - o local de publicação fica vazio ou recebe o nome do programa, o que for mais próximo do benchmark (testado).
- **Confiabilidade publicada** ([benchmarks](https://github.com/ourresearch/openalex-sdgs/blob/main/benchmarks/README.md)):
  - F1 de 0,70 (IC 0,67–0,73) contra 0,29 do classificador antigo, em 2.000 trabalhos sorteados do OpenAlex com gabarito feito por **dois LLMs** (Claude Opus 5.5 e GPT-6.1 Sol);
  - F1 de 75,5 contra 63,6 em 8.767 julgamentos de 244 pesquisadores ([Aurora survey](https://doi.org/10.5281/zenodo.3813230)), numa amostra que favorece o antigo;
  - os ODS 9, 10, 12, 14 e 17 ficam abaixo de 0,50, e a regra nova diz que "um novo dispositivo, material ou método não é, por si só, ODS 9";
  - selos com score entre 0,4 e 0,5 acertam 34% das vezes.
- **Validação no ASTAS** (etapa 7b, depois dos tópicos): reproduzir o benchmark, medir a rota local contra a API, julgar uma amostra estratificada do PPGNano com a rubrica do OpenAlex por um LLM local e por duas pessoas, e fixar o limiar pela precisão medida (`notas/ods.md`).
- **Análises:**
  - ODS por tópico local e por período;
  - comparação com o perfil de ODS mundial e brasileiro da pegada de cada tópico (filtro `sustainable_development_goals.id` e `group_by` na API do OpenAlex).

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

O questionário avalia os tópicos da versão congelada pelo código T01…Tn, que aparece na dashboard e no formulário. Nenhum dado pessoal é coletado.

| Bloco | Conteúdo |
|---|---|
| A. Perfil | Vínculo; área de formação (`config/areas_formacao.yaml`, mais "Outra"); tempo de vínculo; função na gestão |
| B. Sua pesquisa | Tópicos mais próximos da sua pesquisa (até 2) ou "nenhum representa". Para cada tópico escolhido, de 1 a 5: existe no programa; representa a sua pesquisa; o rótulo descreve bem; termos e trabalhos fazem sentido; o equivalente no OpenAlex faz sentido |
| C. Visão geral | Fidelidade, temas ausentes, evolução, utilidade para ingressantes e para a autoavaliação |
| D. Usabilidade | SUS (10 itens), interpretado como em [Bangor, Kortum e Miller (2008)](https://doi.org/10.1080/10447310802205776) |
| E. Outros (opcional) | Interface, tópico faltando, recomendações |
| F. Um trabalho que você conhece (opcional) | Código do trabalho (copiado da página dele). De 1 a 5: os ODS marcados estão corretos; os tópicos do OpenAlex fazem sentido (a mesma pergunta do bloco B, agora por trabalho). Quais ODS marcados não deveriam estar; quais faltaram; qual é o mais relevante (as três com os 17 ODS e "nenhum"). Detalhe em `notas/ods.md` |

**Análise (RF-A16):**
- mediana e parte de 4 e 5 por item e por tópico;
- "nenhum representa" como lacuna de cobertura;
- alfa de Krippendorff;
- Kruskal-Wallis por vínculo e por área;
- escore SUS;
- **Spearman entre a nota humana e as métricas de cada tópico**, que é o elo entre as duas frentes;
- análise de conteúdo das respostas abertas;
- bloco F: precisão e revocação dos ODS por trabalho, a partir dos marcados que "não deveriam estar" e dos que "faltaram", agregadas por objetivo e comparadas com o V3 de `notas/ods.md`.

Subgrupos com menos de 3 respostas não são divulgados.

**Situação:** o projeto aguarda o parecer do CEP. Antes da aprovação só há piloto, feito pela equipe da pesquisa.
