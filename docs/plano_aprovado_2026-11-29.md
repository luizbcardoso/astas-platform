# Plano: ASTAS versão final (astas-platform)

## Contexto

O ASTAS passou por três etapas de aprendizagem e teste, cada uma num repositório:
- `astas-minimal`: pipeline do TEDE (Artigo 1).
- `astas-topicmodel`: tópicos e OpenAlex (Artigo 2). NMF K=10 nos resumos em inglês foi o escolhido entre 753 execuções.
- `astas-interface`: dashboard Dash só do PPGNano.

O `astas-platform` (`/home/lb/astas-platform`, etapa 0 já commitada) é a versão final e independente, com **duas visões**:

1. **Painel admin** (login, caminho oculto). Escolhe os PPGs, extrai e atualiza os metadados, limpa e popula o banco e modela os tópicos de forma configurável. Gera métricas, gráficos e relatórios, compara com a OpenAlex e a literatura mundial, busca os trabalhos relacionados e publica a dashboard.
2. **Dashboard pública por PPG** (`/ppgnano` como caso de uso), sem login. Mostra o resultado e traz o link do formulário, que o Luiz coloca manualmente.

**Fluxo completo:** admin → pipeline → relatório → publicar → URL pública → Luiz põe o link do Forms → envia a URL aos participantes → o feedback volta pelo formulário.

**Verificação em duas frentes:** quantitativa (métricas do sistema) e qualitativa (questionário). O resultado vira o Artigo 3 ou entra direto na dissertação, então tudo é documentado: tentativas, falhas, soluções e versões definitivas.

## Decisões firmadas

1. **Onde roda:** desenvolvimento e geração nesta máquina, com GPU A4000. Os dados gerados ficam em `data/` e `cache/` e não entram no git: quem clona gera os seus. Para a VPS vai só a versão publicada exportada (pull mais FTP), e lá nada é recalculado. Sem GPU, a geração usa a API do OpenAlex e o Gemini.
2. **Modelo:** o definitivo é escolhido aqui, partindo dos modelos do Artigo 2 como justificativa e melhorando em cima deles. O treino é feito na GPU, e o modelo é congelado na versão publicada usada na coleta.
3. **Questionário:** o do CEP é a base, sem rigidez; esta plataforma define a versão final. A área de formação de base (lista do edital) substitui a lista de linhas oficiais, que não existe.
4. ⚠️ **Coleta em dezembro:** pelo relatório do CEP, a coleta com participantes depende do parecer (próxima reunião em 15/12). Antes disso dá para fazer só piloto e testes.

## Como o OpenAlex se relaciona com a descoberta de tópicos

O desenho é "um gera, outro compara", e a independência entre os dois é o que dá sentido à comparação:

- **Descoberta (de baixo para cima):** o modelo de tópicos lê só os textos do programa e encontra as linhas locais. Ele não usa nada da OpenAlex.
- **Classificação (de cima para baixo):** o classificador v2 da OpenAlex (Qwen3-8B com uma camada sobre 4.516 tópicos) lê título e resumo de cada trabalho. Ele devolve os tópicos mais prováveis e as probabilidades, e cada tópico já traz a hierarquia **Domain → Field → Subfield → Topic**.
- **Ponte, em quatro níveis da hierarquia:**
  - tabela cruzada linha local × Domain/Field/Subfield/Topic, com contagens e participações;
  - pegada de cada linha, que são os itens com ≥2 trabalhos;
  - AMI entre as classificações em cada nível;
  - "equivalente mundial" de cada linha.
- **Tempo:**
  - a série anual de artigos no mundo e no Brasil em cada pegada, dividida pelo total do ano;
  - a tendência de subir ou descer (inclinação e log2 entre períodos, com intervalo);
  - a comparação com a linha no programa (Spearman) e com a troca de orientadores;
  - a ausência de registros no período, sempre como indício e nunca como prova.
- **Literatura relacionada:** um algoritmo próprio, descrito no RF-A09.

## Requisitos funcionais

Cada requisito tem ID fixo, usado em `docs/01_requisitos.md`, nos commits e nos testes. O arquivo será reescrito com esta estrutura.

### Visão 1: Painel administrativo

| ID | Requisito | Descrição |
|---|---|---|
| RF-A01 | Acesso | Login com usuário e senha num caminho definido no `.env` (`ADMIN_PATH`), com sessão `HttpOnly`. O primeiro admin é criado por comando. Qualquer outro caminho de admin dá 404. |
| RF-A02 | Fonte e programas | A URL do OAI-PMH é configurável e há um teste de conexão (Identify). O dicionário traz os 5 PPGs da UFN: coleção, sigla, nomes históricos, descrição, data de criação e link do questionário. O admin marca quais programas são processados e publicados. |
| RF-A03 | Extração otimizada | Coleta completa na primeira vez e incremental depois, com `from=` pela data da última coleta e pelo `last_modified`. Cada página é guardada em cache para retomar se cair. O total é conferido contra o `completeListSize` e a contagem da web. Mostra o progresso, o tempo e quantos registros são novos, alterados ou iguais. |
| RF-A04 | Limpeza e carga | Aplica as regras do Artigo 1 (nomes, idioma dos resumos, palavras-chave, datas, deduplicação e recuperação do ano pela capa). Cada correção fica em auditoria e o banco é populado só para os PPGs escolhidos. Os registros cujo nome de programa não bate com a coleção vão para revisão. |
| RF-A05 | Textos completos | Baixa os PDFs e converte para Markdown, com o conversor escolhido na etapa 4. Extrai introdução, conclusão e corpo, e traduz por LLM só o inglês que falta. Tudo fica em cache e só reprocessa o que mudou. |
| RF-A06 | Modelagem configurável | O admin escolhe o modelo, a entrada (resumo EN, resumo PT, texto completo ou vetores combinados), o K ou o tamanho mínimo, as sementes e o vocabulário. O padrão é o definitivo da etapa 5. Usa a GPU quando há e roda só na CPU quando não há. Cada execução fica salva com parâmetros, versões e sementes. |
| RF-A07 | Rótulos e facetas | Um LLM escreve o rótulo de cada tópico a partir de até 15 títulos. Por padrão é o Qwen3 14B local, com o Gemini como alternativa. As facetas são o nanossistema, a aplicação e os métodos, cada uma com a evidência citada. O admin pode editar os rótulos, e cada tópico recebe um código estável (T01…). |
| RF-A08 | Classificação OpenAlex | Classificador v2 na GPU em 8 bits, com a API como alternativa automática. Guarda os 3 tópicos principais com as probabilidades e a hierarquia Domain/Field/Subfield/Topic. Mostra a concordância entre a rota local e a API quando as duas forem rodadas. |
| RF-A09 | Literatura relacionada | O algoritmo (descrito abaixo) encontra, para cada tópico local e para cada trabalho, os artigos mais relacionados da literatura mundial, com a explicação de por que cada um foi escolhido. |
| RF-A10 | Comparação e tendências | A tabela cruzada nos 4 níveis da hierarquia, as pegadas, a AMI por nível, as séries anuais no mundo e no Brasil, a tendência de cada linha e a análise de ausência com teste de sensibilidade. |
| RF-A11 | Verificação quantitativa | Métricas de cada execução (ver abaixo), globais e por tópico, com comparação entre execuções e a regra de ranking v2 do Artigo 2 aplicada. |
| RF-A12 | Relatórios | Uma página de relatório por execução e por PPG, com todos os gráficos e tabelas das etapas. Pode ser exportada em HTML ou PDF e em CSV, para a dissertação e o artigo. |
| RF-A13 | Jobs | Cada etapa roda como um job, um por vez, com estado, log ao vivo, métricas e tempo, e o job pode ser cancelado. Os mesmos jobs também rodam pela linha de comando. |
| RF-A14 | Revisão | Unir pesquisadores duplicados, preencher a descrição dos pesquisadores e conferir as variações de nome dos programas. |
| RF-A15 | Publicação | Gera a versão publicada (snapshot) de um PPG com manifesto de reprodutibilidade, publica e despublica (sem versão publicada, a página dá 404) e volta a uma versão anterior. Exporta a versão para outra instância (VPS). |

### Visão 2: Dashboard pública por PPG

| ID | Requisito | Descrição |
|---|---|---|
| RF-D01 | Endereço | `/{sigla}` mostra só a versão publicada e dá 404 se a sigla não existe ou o PPG não está publicado. A raiz lista os PPGs publicados. Não há login, cookies de rastreamento nem log de acesso. |
| RF-D02 | Visão geral | Trabalhos publicados, dissertações e teses, distribuição por ano, orientadores, coorientação e parte em acesso aberto. Os números vêm com o rótulo escrito, sem depender de passar o mouse. |
| RF-D03 | Tópicos | Catálogo T01…Tn, cada um com rótulo, termos, número de trabalhos, área e evolução no tempo. O código aparece em todas as telas, porque é por ele que o formulário se liga à resposta. |
| RF-D04 | Página do tópico | Termos, trabalhos mais representativos, facetas e evolução. Inclui o bloco "Local × Mundo" (Domain/Field/Subfield/Topic, tendência no mundo e no Brasil, aviso de cobertura) e a literatura mundial relacionada. |
| RF-D05 | Tópicos × trabalhos | Mapa 2D dos trabalhos coloridos por tópico e matriz ano × tópico. Tocar num ponto abre o trabalho. |
| RF-D06 | Busca | Por palavra (título, resumo, palavras-chave e nomes), sem diferenciar acentos, mostrando em quais tópicos o termo aparece. Permite ao participante achar o próprio tema. |
| RF-D07 | Trabalho | Metadados, tópicos e pesos, tópicos da OpenAlex, trabalhos parecidos no programa, literatura mundial relacionada e link para o TEDE. |
| RF-D08 | Pesquisador(a) | Papéis, trabalhos e tópicos relacionados. A descrição fica vazia até ser preenchida no admin. |
| RF-D09 | Método | Página curta "Como foi feito": de onde vêm os dados, o modelo, as métricas principais em linguagem simples e os limites. |
| RF-D10 | Questionário | O botão "Avaliar o sistema" usa o link que o Luiz cola no admin e só aparece quando há link. |
| RF-D11 | Idioma e tema | PT e EN, com as traduções por IA marcadas, tema claro e escuro, e conferência em celular e computador. |

### Requisitos não funcionais (resumo; a lista completa já está em `docs/01_requisitos.md`)

- Docker primeiro, com Postgres.
- Design FUSE UI usado sem gambiarras.
- Dashboard leve, sem GPU e com p95 < 1 s.
- GPU preferida, com APIs como alternativa.
- Privacidade.
- Segredos só no `.env`.
- Textos nos arquivos de i18n.
- Reprodutibilidade.
- Log de ação, métrica e tempo.
- Documentação por etapa.

## Design com FUSE UI (conferido em fuseui.overclk.tech/llms.txt, 2026-11-29)

**Regra:** usar só o que o FUSE oferece, instalado pela CLI (`init`/`add`, com o código copiado para o projeto). Quando ele não tem algo, a solução mais simples possível ou nada, e a falta vai registrada em `docs/03_decisoes.md`. Nada de imitar componente nem forçar resultado.

| Necessidade | Componente FUSE |
|---|---|
| Estrutura | App Shell, Sidebar, Navbar, Page Header, Section Header, Site Footer, Container, Grid |
| Números | Stat Card, Chart Card, Description List |
| Gráficos | Bar Chart (por ano), Line Chart (tendência local × mundo), Sparkline (mini-tendência no catálogo), Donut Chart (Domain/Field), Bar List (termos e tópicos OpenAlex), Scatter Chart (mapa 2D dos trabalhos), Tracker (presença do tópico por ano) |
| Matrizes | Confusion Matrix, para a tabela cruzada linha × OpenAlex e para ano × tópico. Se não servir para matriz não quadrada ou rótulos longos, vira uma Table comum |
| Listas | Data Table (trabalhos, jobs, execuções), Filter Bar, Pagination, Table |
| Busca e filtros | Command, Combobox, Tags Input, Tabs, Select |
| Admin | Login e Auth Card, Stepper (etapas do pipeline), Progress e Progress Circle, Activity Feed (log dos jobs), Toast, Alert Dialog, Settings Section, Form, Switch, Status |
| Estados | Skeleton, Spinner, Empty State, Error Page (404) |
| Movimento | Animation (32 presets de entrada e revelação ao rolar, usados com moderação nos cartões e gráficos), Collapsible, Dialog/Sheet. Tudo respeita `prefers-reduced-motion` |
| Tema | Theming com tokens e Dark mode (classe `.dark` com `useColorMode`) |

**Pontos a conferir antes de usar:**
- **Gráficos sem hover:** se os gráficos do FUSE só mostram valores no tooltip, os valores principais vão escritos ao lado (Bar List ou rótulos), porque nada pode depender de passar o mouse.
- **Rede de pessoas:** não há componente de grafo, e a rede sai da dashboard. Isso combina com o foco em tópicos; se for necessária, fica no relatório do admin como imagem.
- **Cookie Consent:** não se aplica, porque a parte pública não usa cookies.

## Diagramas na documentação

Os diagramas são escritos em Mermaid, versionados e prontos para virar figura do artigo:
- **Requisitos e arquitetura:** casos de uso das duas visões; domínio, em diagrama de classes; ER do Postgres; implantação (local com GPU e VPS só leitura).
- **Pipeline e jobs:** atividade do pipeline completo, de extrair até publicar; sequência de um job disparado no admin.
- **Modelagem:** fluxo do estudo de modelos (candidatos → ranking → checagens → congelamento).
- **OpenAlex:** a ponte local × OpenAlex nos 4 níveis; o algoritmo de literatura relacionada; a ligação entre o questionário e o catálogo de tópicos.
- **Figuras de resultado:** geradas pelo relatório (RF-A12) e exportadas em SVG e PNG.

## Referências (documentadas desde o início)

**Regra:** toda escolha de método, métrica, ferramenta ou padrão cita a fonte no `docs/` da etapa. As fontes são reunidas numa lista única, **`docs/referencias.md`**:
- uma entrada por referência, no formato ABNT ou APA (o mesmo da dissertação), com o DOI entre parênteses ou o link;
- cada entrada traz a etapa e o requisito em que é usada (ex.: "usada em: Etapa 5, RF-A11");
- só entra o que foi conferido na fonte original (DOI que abre e título que bate), sem referência inventada; o que ainda não foi conferido fica marcado "a conferir";
- softwares e modelos também entram (versão e repositório): FastAPI, Vue, FUSE UI, PostgreSQL, BGE-M3, Qwen3, Gemma, classificador OpenAlex v2, Docling e pymupdf4llm.

**Sementes por tema:**
- **Engenharia de software e requisitos:** Pressman e Maxim, *Software Engineering: A Practitioner's Approach*; Sommerville, *Software Engineering*; UML 2.5.1 (OMG); IEEE/ISO/IEC 29148 (requisitos); ISO/IEC 25010 (qualidade); Hevner et al. 2004 (Design Science, já na dissertação).
- **Validação quantitativa:**
  - Röder et al. 2015 (C_V);
  - Lau et al. 2014 (NPMI contra julgamento humano);
  - Dieng et al. 2020 (diversidade);
  - Hoyle et al. 2021 e 2025;
  - Hosseiny Marani & Baumer 2024 (estabilidade);
  - Hubert & Arabie 1985 (ARI);
  - Vinh et al. 2010 (AMI);
  - Rousseeuw 1987 (silhueta);
  - Stammbach et al. 2023 e Yang et al. 2025 (LLM como avaliador);
  - Cohen 1960 e Hayes & Krippendorff 2007;
  - Grootendorst 2022;
  - Lee & Seung 1999 (NMF);
  - Chen et al. 2024 (BGE-M3).
- **Validação qualitativa:** Chang et al. 2009; Likert 1932; Brooke 1996 (SUS); Bangor et al. 2008 (interpretação do SUS); Krippendorff 2018; Bardin 2016; Resoluções CNS 466/2012 e 510/2016.
- **OpenAlex e literatura mundial:**
  - Priem et al. 2022;
  - van Eck & Waltman 2024;
  - OurResearch 2026 (classificador);
  - Vasilas et al. 2026;
  - Tan et al. 2026;
  - Culbert et al. 2025;
  - estudos de cobertura da OpenAlex por idioma e tipo de documento (a buscar e conferir na etapa 7);
  - Robertson & Zaragoza 2009 (BM25);
  - Karpukhin et al. 2020 e outras fontes de busca híbrida e densa (a conferir na etapa 8);
  - Järvelin & Kekäläinen 2002 (nDCG, precisão@k).
- **Interface e visualização:** Tufte 2001; Munzner 2014 (*Visualization Analysis and Design*); Nielsen (heurísticas); WCAG 2.2 (acessibilidade); documentação do FUSE UI.
- **Artigos do próprio ASTAS:** Artigo 1 (doi:10.13140/RG.2.2.15334.59204), Artigo 2 (doi:10.13140/RG.2.2.14836.59523), Artigo 3 em andamento.

Cada etapa acrescenta à lista as fontes que usar, e `docs/experimentos/` aponta para elas.

## RF-A09: algoritmo de literatura relacionada (proposta, a validar e documentar)

1. **Candidatos:** para cada tópico local, buscar na OpenAlex os artigos e revisões da sua pegada (filtro por topic id e período), mais uma busca textual com os termos e facetas do tópico em inglês. Reaproveitar e ampliar o corpus de referência do Artigo 2 (18.400 resumos) como base em cache. O resumo vem do `abstract_inverted_index`.
2. **Representação:** BGE-M3 do título e do resumo de cada candidato. O tópico local é representado pelo centroide dos seus trabalhos (vetores combinados) e cada trabalho pelo próprio vetor.
3. **Pontuação híbrida:**
   - `s = a·cos(semântico) + b·BM25(termos do tópico) + c·sobreposição de tópicos da OpenAlex (prob. do classificador)`;
   - pesos ajustados num conjunto de validação pequeno;
   - citações normalizadas por ano servem só para desempate;
   - remoção de quase-duplicatas.
4. **Saída:** os N primeiros por tópico e por trabalho, com a explicação "por que" (termos em comum, tópico da OpenAlex em comum, similaridade).
5. **Avaliação:** precisão@10 julgada por dois LLMs, com concordância medida, e uma amostra lida pelo Luiz. Comparar com só a busca textual e com só a semântica como linhas de base. Documentar em `docs/experimentos/`, incluindo o que não funcionou.
6. **Custo:** respostas da API em cache e uma única chave, respeitando a cota diária.

As fontes das boas práticas (busca híbrida, BM25 com embeddings, avaliação de recomendação) serão pesquisadas e conferidas na etapa correspondente.

## Verificação em duas frentes

**Quantitativa (RF-A11):**
- coerência NPMI (interna e com a referência OpenAlex) e C_V;
- diversidade, cobertura e silhueta no SPECTER2;
- estabilidade (ARI entre sementes e bootstrap);
- *lift* sobre o texto completo;
- AMI com orientadores e com a OpenAlex nos 4 níveis;
- nota de dois LLMs, com o alfa de Krippendorff entre eles;
- reatribuição pelos rótulos (acurácia e kappa);
- precisão@10 da literatura relacionada.

As métricas são calculadas também **por tópico**, para serem cruzadas com as notas humanas.

**Qualitativa (questionário v2, rascunho a fechar na etapa 11):**
- **Bloco A:** vínculo, área de formação de base (lista do edital), tempo de vínculo e função na gestão.
- **Bloco B:** "Qual(is) tópico(s) (T01…) mais se aproxima(m) da sua pesquisa?", com até 2 escolhas e a opção **"nenhum representa"** (que responde se o tópico existe). Depois, para o tópico escolhido, de 1 a 5:
  - existe na produção do programa;
  - representa bem a minha pesquisa (de fraco a forte);
  - o rótulo descreve bem;
  - termos e trabalhos fazem sentido;
  - o equivalente mundial faz sentido.
- **Bloco C:** visão global.
- **Bloco D:** SUS.
- **Bloco E:** campos abertos opcionais "Outros", para feedback de interface, tópico faltando, recomendações e comentários.
- **Análise local** (notebook fora da plataforma pública):
  - mediana e % de respostas 4 ou 5 por tópico;
  - Krippendorff;
  - Kruskal-Wallis por vínculo e por área;
  - escore SUS;
  - **Spearman entre a nota humana e as métricas de cada tópico**;
  - contagem de "nenhum representa".

## Etapas (uma por vez, com revisão do Luiz entre elas)

Cada etapa fecha com commit, `docs/NN_etapa.md` (data, versões, máquina, decisões, falhas e soluções) e uma entrada em `docs/03_decisoes.md`. Os experimentos, bons e ruins, ficam em `docs/experimentos/`.

1. **Requisitos e modelagem:** reescrever `01_requisitos.md` com os RFs acima. Diagramas Mermaid de casos de uso, domínio, modelo do Postgres (tabelas de trabalho e tabelas publicadas), sequência dos jobs e implantação.
2. **Infra mínima:** Compose com Postgres, FastAPI, Vue 3 + FUSE UI e worker com perfil GPU. Fila de jobs no Postgres, login do admin e `.env`. Antes, confirmar o Docker Desktop com a GPU visível no WSL.
3. **Programas, extração e carga** (RF-A02 a A04, A14): o coletor do dicionário e da lista de áreas do edital. Verificação: 1085 trabalhos e 244 do PPGNano.
4. **Corpus** (RF-A05): comparar pymupdf4llm e Docling num subconjunto, extrair as seções e gerar embeddings em cache.
5. **Modelo definitivo** (RF-A06, A11), na GPU:
   - candidatos: NMF EN (referência do Artigo 2), BERTopic k-means em BGE-M3, agrupamento sobre vetores combinados de resumo e texto completo, e a variante hierárquica;
   - regra de ranking v2 e checagens independentes;
   - a OpenAlex só depois da escolha;
   - o vencedor é congelado e o padrão fica configurável.
6. **Rótulos e facetas** (RF-A07).
7. **OpenAlex e tendências** (RF-A08, A10).
8. **Literatura relacionada** (RF-A09).
9. **Relatórios** (RF-A12) e **publicação** (RF-A15).
10. **Dashboard pública** (RF-D01 a D11), conferida por capturas em celular e computador.
11. **Questionário v2:** formulário, piloto com 2 ou 3 pessoas, notebook de análise e, se a mudança for substancial, texto da emenda ao CEP.
12. **Exportação para a VPS e repositório público:** README tutorial, CONTRIBUTING e licença.

**Caminho crítico para a coleta:** 2, 3, 4, 5, 6, 7, 9 e 10. O painel admin pode começar simples (jobs e relatórios) e ganhar o restante das telas depois.

## Código a reaproveitar (portar, nunca importar)

- **`astas-minimal`:** notebooks 01 a 03, `utils.py` e `schema.md`.
- **`astas-topicmodel`:**
  - `preprocess.py`, `topic_words.py`, `model_runs.py` e `llm.py`;
  - `external/openalex-topic-classification/v2`;
  - lógica de `06a`, `06b` e `06c` (`data/crosswalk.csv`, `footprints.json`), `08` e `09`;
  - `docs/05_evaluation.md`.
- **`astas-interface`:** `export/build_interface_db.py` (títulos, obras parecidas, mapa) e `export/translate.py`.

## Verificação ponta a ponta

- `docker compose up` sobe tudo; o admin só abre no caminho oculto, e `/sigla-inexistente` dá 404.
- Uma coleta completa e depois uma incremental: a incremental baixa só o que mudou e os totais batem com o Artigo 1.
- NMF K=10 reproduz o Artigo 2 (AMI ≈ 1), e o classificador local concorda ≥95% com as tags do Artigo 2.
- A literatura relacionada tem precisão@10 relatada contra as linhas de base.
- O relatório de cada execução gera todos os gráficos e pode ser exportado.
- A dashboard publicada é conferida por capturas em 360 e 1280 px, nos dois temas e nos dois idiomas, sem erro no console. O link do formulário aparece depois de colado no admin.
- A versão exportada sobe noutra instância sem GPU e renderiza igual.
