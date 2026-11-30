# 03 Método

## Tópicos locais

Três entradas, comparadas pelos mesmos métodos e métricas (detalhes em `notas/modelagem_com_llm.md`):

| Entrada | Conteúdo |
|---|---|
| A. Metadados EN | título, resumo e palavras-chave em inglês (linha de base do Artigo 2) |
| B. Texto completo PT | introdução, resultados e conclusão extraídos do PDF |
| C. Perfil por LLM (EN) | texto estruturado por aspectos (problema, nanossistema, métodos, aplicação, achados), gerado a partir de A e B, com uma evidência literal por campo |

- **Métodos:** NMF (linha de base, reproduzindo o Artigo 2), BERTopic, vetores combinados, embeddings com instrução, k-LLMmeans, QualIT e TopicGPT. Os métodos caros (ClusterLLM, SciTopic) entram se houver tempo de GPU.
- **Escolha:** só critérios internos, isto é, a regra de escolha v2 do Artigo 2 mais as checagens independentes (texto completo, bootstrap, mesmos trabalhos). O OpenAlex, a tendência e o questionário **não** entram na escolha: são a validação externa, feita depois (D41).
- **Extração de PDF:** teste com cerca de 30 PDFs do acervo entre pymupdf4llm (linha de base), Docling, MinerU2.5-Pro, Marker, PaddleOCR-VL-1.6 e GLM-OCR. Critérios: introdução e conclusão encontradas, similaridade com o texto que o DSpace extrai, páginas por segundo e memória de GPU.

## Ponte com o OpenAlex

Um gera, o outro compara. O modelo local encontra os tópicos só nos textos do programa. O classificador do OpenAlex coloca cada trabalho na taxonomia mundial. Os dois só se cruzam depois.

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

## Literatura relacionada (RF-A09)

1. **Candidatos:** artigos da pegada no OpenAlex, mais uma busca textual com os termos do tópico, tudo em cache.
2. **Pontuação:** `a·cosseno(BGE-M3) + b·BM25 + c·sobreposição de tópicos OpenAlex`, com pesos ajustados numa validação pequena.
3. **Saída:** os N primeiros por tópico e por trabalho, com o motivo da escolha.
4. **Avaliação:** precisão@10 contra duas linhas de base (só textual e só semântica).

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
| D. Usabilidade | SUS (10 itens) |
| E. Outros (opcional) | Interface, tópico faltando, recomendações |

**Análise (RF-A16):**
- mediana e parte de 4 e 5 por item e por tópico;
- "nenhum representa" como lacuna de cobertura;
- alfa de Krippendorff;
- Kruskal-Wallis por vínculo e por área;
- escore SUS;
- **Spearman entre a nota humana e as métricas de cada tópico**, que é o elo entre as duas frentes;
- análise de conteúdo das respostas abertas.

Subgrupos com menos de 3 respostas não são divulgados.

**Situação:** o projeto aguarda o parecer do CEP. Antes da aprovação só há piloto, feito pela equipe da pesquisa.
