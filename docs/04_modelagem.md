# 04 Modelagem de software

Data: 2026-11-29. Diagramas em Mermaid, que o GitHub desenha direto do Markdown. A notação segue a UML 2.5.1 (OMG, 2017) dentro do que o Mermaid permite. Onde o Mermaid não tem o diagrama UML, a aproximação é dita no texto. Fontes em `docs/referencias.md`.

## 1. Casos de uso

O Mermaid não tem diagrama de casos de uso, então ele é aproximado por um fluxograma: os atores ficam à esquerda e os casos de uso, com o requisito entre parênteses, ficam agrupados por visão.

```mermaid
flowchart LR
    V([Visitante / participante])
    A([Administrador])
    TEDE[[TEDE OAI-PMH]]
    OA[[OpenAlex]]
    LLM[[Ollama / Gemini]]

    subgraph Publica[Dashboard pública]
        D1(Ver visão geral RF-D02)
        D2(Explorar tópicos RF-D03/04)
        D3(Ver tópicos × trabalhos RF-D05)
        D4(Buscar o próprio tema RF-D06)
        D5(Ver trabalho RF-D07)
        D6(Abrir o questionário RF-D10)
    end

    subgraph Painel[Painel administrativo]
        A1(Entrar RF-A01)
        A2(Configurar fonte e programas RF-A02)
        A3(Extrair e atualizar RF-A03)
        A4(Limpar e carregar RF-A04/05)
        A5(Modelar tópicos RF-A06/07)
        A6(Classificar e comparar com OpenAlex RF-A08/09/10)
        A7(Ver métricas e relatório RF-A11/12)
        A8(Revisar RF-A14)
        A9(Publicar RF-A15)
    end

    V --- D1 & D2 & D3 & D4 & D5 & D6
    A --- A1 & A2 & A3 & A4 & A5 & A6 & A7 & A8 & A9
    A3 --- TEDE
    A6 --- OA
    A5 --- LLM
```

## 2. Domínio (v2, aprovado em 2026-11-30)

A proposta parte das ideias do Luiz (usuário, paper, topics, openalex_topics) com quatro ajustes:

1. **`User` separado de `Researcher`** (aprovado). `User` é só quem entra no `/admin`. `Researcher` é a pessoa que aparece nos metadados e não faz login. Misturar os dois criaria contas para centenas de pessoas que nunca vão entrar e misturaria dados pessoais com credenciais.
2. **O papel fica na ligação, não na pessoa** (aprovado). "Orientador" não é um tipo de pesquisador: a mesma pessoa é autora numa obra e orientadora em outra. A classe `Authorship` liga `Paper` a `Researcher` com o papel (`author`, `advisor`, `co_advisor`) e a ordem. A banca **não** vira `Researcher`: não participou da construção do trabalho e não serve à autoavaliação. Os nomes da banca ficam só como texto nos detalhes do trabalho (`committee_names`). A pergunta "quem orientou fulano?" é respondida pelas obras dele, e cada obra pode ter um ou mais orientadores e coorientadores.
3. **Uma obra pode ter mais de um tópico do OpenAlex.** O OpenAlex guarda até 3 tópicos por obra, cada um com uma nota, e marca o primeiro como `primary_topic`. O classificador devolve a mesma lista ordenada. Por isso `PaperOpenAlexTopic` guarda a posição (1 a 3) e a probabilidade: as comparações usam o principal, e as pegadas e tendências podem usar os 3, com peso.
4. **Os tópicos locais pertencem a uma execução do modelo.** Cada execução gera os seus tópicos. A versão publicada aponta para uma execução, e é ela que a dashboard e o questionário usam. Uma obra pode ter peso em vários tópicos locais (o NMF dá pesos), e um deles é o principal.

```mermaid
classDiagram
    class User {
      email
      password_hash
      must_change_password
      last_login
    }
    class Program {
      collection
      slug
      acronym
      name_pt / name_en
      historic_names
      description
      created_on
      questionnaire_url
      enabled
    }
    class Paper {
      handle
      type
      defense_date
      title_pt / title_en (+source)
      abstract_pt / abstract_en (+source)
      keywords_pt / keywords_en (+source) [listas]
      committee_names [texto]
      cnpq_area
      access
      funding
      tede_url
    }
    class PaperFile {
      bundle
      file_name
      source_url
      media_path
      checksum
    }
    class FullText {
      markdown_path
      introduction
      conclusion
      extractor
    }
    class Researcher {
      name
      name_variants
    }
    class Authorship {
      role: author | advisor | co_advisor
      position
    }
    class TopicModelRun {
      config
      status
      created_at
    }
    class Topic {
      code T01..Tn
      label_pt / label_en (+source)
      top_terms
      area
    }
    class PaperTopic {
      weight
      is_main
    }
    class OpenAlexDomain { openalex_id; name }
    class OpenAlexField { openalex_id; name }
    class OpenAlexSubfield { openalex_id; name }
    class OpenAlexTopic {
      openalex_id
      name
      keywords
      description
    }
    class PaperOpenAlexTopic {
      rank 1..3
      probability
      route: local | api
    }
    class OpenAlexTrend {
      year
      scope: world | brazil
      count
      share
    }
    class Snapshot {
      version
      published_at
      manifest
    }

    Program "1" o-- "*" Paper
    Paper "1" *-- "*" PaperFile
    Paper "1" -- "0..1" FullText
    Paper "1" -- "1..*" Authorship
    Researcher "1" -- "*" Authorship
    Program "1" o-- "*" TopicModelRun
    TopicModelRun "1" *-- "*" Topic
    Paper "1" -- "*" PaperTopic
    Topic "1" -- "*" PaperTopic
    OpenAlexDomain "1" *-- "*" OpenAlexField
    OpenAlexField "1" *-- "*" OpenAlexSubfield
    OpenAlexSubfield "1" *-- "*" OpenAlexTopic
    Paper "1" -- "0..3" PaperOpenAlexTopic
    OpenAlexTopic "1" -- "*" PaperOpenAlexTopic
    OpenAlexTopic "1" -- "*" OpenAlexTrend
    Program "1" o-- "*" Snapshot
    Snapshot "*" --> "1" TopicModelRun : congela
```

**Classes de apoio**, fora do diagrama para não poluir:
- `Job`: etapas disparadas no admin.
- `AuditLog`: cada correção da limpeza, com antes, depois e regra.
- `TopicCrosswalk`: tópico local × entidade do OpenAlex em cada nível, com contagem e participação. É derivada e recalculada a cada execução.
- `RelatedWork`: obras do OpenAlex sugeridas por tópico ou por obra, com nota e motivo.
- `Facet`: nanossistema, aplicação e métodos de cada obra, com a evidência e o modelo.
- `SourceConfig`: endereço do OAI-PMH e prefixo.
- `QuestionnaireImport` e `QuestionnaireResponse`: só na instância local (RF-A16, RNF08).

**Arquivos (como o `MEDIA_ROOT` do Django).** O banco guarda só o caminho relativo e o checksum. O arquivo fica em `media/`:
- `media/pdf/{handle}/{arquivo}.pdf`;
- `media/fulltext/{handle}.md`;
- `media/figures/{run_id}/...`.

## 3. Onde ficam as métricas e os artefatos (decidido em 2026-11-30)

**O PostgreSQL é o único banco** (sem DuckDB, D27).

| Tipo | Onde |
|---|---|
| Métricas da execução e de cada tópico | tabela `metric(run_id, scope, topic_id, name, value, params jsonb)` |
| Pesos obra × tópico, coordenadas do mapa 2D, facetas, cruzamento com o OpenAlex, tendências | tabelas próprias |
| Embeddings (BGE-M3, SPECTER2) | colunas `vector` do pgvector. Também servem às buscas de trabalhos parecidos e de literatura relacionada (RF-A09) |
| Respostas de API e de LLM | tabela de cache, com o hash da entrada como chave. Pode ser esvaziada e regerada |
| PDF, Markdown extraído, figuras | `media/`, com o caminho relativo e o checksum no banco |
| CSV | só exportação do relatório (RF-A12) |

Decisões desta conversa:
- **Palavras-chave:** listas dentro do trabalho, como vêm do TEDE. Agrupar palavras-chave entre trabalhos fica de fora, porque os tópicos já fazem esse papel.
- **Pesquisador:** sem página própria na dashboard. Os nomes aparecem dentro do trabalho, que tem link para o TEDE.

## 3a. Banco de dados (PostgreSQL)

Este é o desenho de referência para as migrações da etapa 2. Os nomes de tabelas e colunas ficam em inglês (`CLAUDE.md`). Qualquer mudança na implementação atualiza este diagrama no mesmo commit.

**Dois esquemas:**
- **`work`:** tudo que o worker e o admin escrevem.
- **`pub`:** cópia somente leitura da versão publicada, que é a única coisa que a dashboard lê. Publicar copia as linhas de `work` para `pub` com o `snapshot_id`. Voltar a uma versão anterior troca o `snapshot` ativo. A exportação para a VPS é um `pg_dump` só do esquema `pub` mais os arquivos de `media/` usados.

### Acervo (work)

```mermaid
erDiagram
    SOURCE_CONFIG {
        int id PK
        text oai_url
        text metadata_prefix
    }
    PROGRAM {
        int id PK
        text collection UK
        text slug UK
        text acronym
        text name_pt
        text name_en
        text_arr historic_names
        text description_pt
        text description_en
        date created_on
        text site_url
        text questionnaire_url
        bool enabled
        jsonb sources
    }
    HARVEST {
        int id PK
        text mode "full|incremental"
        timestamptz from_date
        int declared_total
        int n_new
        int n_changed
        int n_same
        timestamptz started_at
        timestamptz finished_at
    }
    RAW_RECORD {
        text oai_id PK
        text collection
        timestamptz datestamp
        text xml
        text sha256
        int harvest_id FK
    }
    PAPER {
        int id PK
        int program_id FK
        text handle UK
        text type
        date defense_date
        text date_precision
        text date_source
        text title_pt
        text title_en
        text title_en_source "author|ia"
        text abstract_pt
        text abstract_en
        text abstract_en_source
        text_arr keywords_pt
        text_arr keywords_en
        text keywords_en_source
        text cnpq_area
        text access
        date embargo_until
        text_arr funding
        text_arr committee_names
        text tede_url
        text_arr merged_oai_ids
        timestamptz last_modified
    }
    PAPER_FILE {
        int id PK
        int paper_id FK
        text bundle
        text file_name
        text source_url
        text media_path
        text checksum
        bigint size_bytes
    }
    FULL_TEXT {
        int paper_id PK
        text markdown_path
        text introduction
        text conclusion
        int body_words
        text extractor
        text extractor_version
    }
    FULLTEXT_CHUNK {
        int paper_id FK
        int idx
        text section
        text text
    }
    RESEARCHER {
        int id PK
        text name
        text name_folded
        text_arr name_variants
    }
    AUTHORSHIP {
        int paper_id FK
        int researcher_id FK
        text role "author|advisor|co_advisor"
        int position
    }
    AUDIT_LOG {
        bigint id PK
        int job_id FK
        text entity
        text entity_id
        text field
        text before
        text after
        text rule
    }
    REVIEW_ITEM {
        int id PK
        text kind "name_merge|program_mismatch"
        jsonb payload
        text status
    }
    EMBEDDING {
        int paper_id FK
        text model
        text input "abstract_en|abstract_pt|fulltext|combined"
        vector vec
    }

    HARVEST ||--o{
        RAW_RECORD : traz
    PROGRAM ||--o{
        PAPER : tem
    PAPER ||--o{
        PAPER_FILE : tem
    PAPER ||--o| FULL_TEXT : tem
    PAPER ||--o{
        FULLTEXT_CHUNK : dividido
    PAPER ||--|{
        AUTHORSHIP : tem
    RESEARCHER ||--o{
        AUTHORSHIP : participa
    PAPER ||--o{
        EMBEDDING : representado
```

### Tópicos e OpenAlex (work)

```mermaid
erDiagram
    MODEL_RUN {
        int id PK
        int program_id FK
        jsonb config
        int seed
        jsonb versions
        text status
        timestamptz started_at
        timestamptz finished_at
    }
    TOPIC {
        int id PK
        int run_id FK
        text code "T01.."
        text label_pt
        text label_en
        text label_source "llm|admin"
        text label_model
        jsonb top_terms
        text area
        int size
    }
    PAPER_TOPIC {
        int run_id FK
        int paper_id FK
        int topic_id FK
        real weight
        bool is_main
    }
    PAPER_MAP {
        int run_id FK
        int paper_id FK
        real x
        real y
    }
    METRIC {
        bigint id PK
        int run_id FK
        text scope "run|topic"
        int topic_id FK
        text name
        double value
        jsonb params
    }
    FACET {
        int paper_id FK
        text kind "nanosystem|application|method"
        text value
        text evidence
        text model
    }
    OA_DOMAIN {
        text id PK
        text name
    }
    OA_FIELD {
        text id PK
        text domain_id FK
        text name
    }
    OA_SUBFIELD {
        text id PK
        text field_id FK
        text name
    }
    OA_TOPIC {
        text id PK
        text subfield_id FK
        text name
        text_arr keywords
        text description
    }
    PAPER_OA_TOPIC {
        int paper_id FK
        text oa_topic_id FK
        int rank "1..3"
        real probability
        text route "local|api"
        text classifier_version
    }
    CROSSWALK {
        int run_id FK
        int topic_id FK
        text level "domain|field|subfield|topic"
        text oa_entity_id
        int n_papers
        real share
    }
    OA_TREND {
        text level
        text oa_entity_id
        int year
        text scope "world|brazil"
        int count
        int total
        real share
    }
    RELATED_WORK {
        bigint id PK
        int run_id FK
        int topic_id FK
        int paper_id FK
        text openalex_work_id
        text title
        int year
        text doi
        real score
        jsonb reasons
        int rank
    }

    MODEL_RUN ||--|{
        TOPIC : gera
    TOPIC ||--o{
        PAPER_TOPIC : agrupa
    MODEL_RUN ||--o{
        PAPER_MAP : posiciona
    MODEL_RUN ||--o{
        METRIC : mede
    OA_DOMAIN ||--|{
        OA_FIELD : contem
    OA_FIELD ||--|{
        OA_SUBFIELD : contem
    OA_SUBFIELD ||--|{
        OA_TOPIC : contem
    OA_TOPIC ||--o{
        PAPER_OA_TOPIC : recebe
    TOPIC ||--o{
        CROSSWALK : cruza
    TOPIC ||--o{
        RELATED_WORK : sugere
```

`PAPER_TOPIC`, `PAPER_MAP`, `FACET` e `PAPER_OA_TOPIC` ligam-se a `PAPER` do diagrama do acervo.

### Operação, publicação e questionário

```mermaid
erDiagram
    APP_USER {
        int id PK
        text email UK
        text password_hash "argon2"
        bool must_change_password
        timestamptz last_login_at
    }
    SESSION {
        text id PK
        int user_id FK
        timestamptz expires_at
    }
    LOGIN_ATTEMPT {
        bigint id PK
        inet ip
        bool success
        timestamptz at
    }
    JOB {
        int id PK
        text kind
        int program_id FK
        jsonb params
        text status "queued|running|done|failed|canceled"
        real progress
        text log
        jsonb metrics
        timestamptz started_at
        timestamptz finished_at
    }
    SNAPSHOT {
        int id PK
        int program_id FK
        int run_id FK
        int version
        text status "draft|published|archived"
        bool locked
        timestamptz published_at
        jsonb manifest
    }
    CACHE {
        text key PK "sha256 da entrada"
        text kind "llm|openalex|tede"
        text provider
        text model
        jsonb response
        timestamptz created_at
    }
    QUESTIONNAIRE_IMPORT {
        int id PK
        int snapshot_id FK
        text phase "pilot|collection"
        text file_name
        timestamptz imported_at
    }
    QUESTIONNAIRE_RESPONSE {
        int id PK
        int import_id FK
        jsonb profile
        text_arr chosen_topics
        jsonb answers
        jsonb open_text
    }
    ANALYSIS_REPORT {
        int id PK
        int import_id FK
        text text_md
        text author "manual|llm"
        text model
        timestamptz updated_at
    }

    APP_USER ||--o{
        SESSION : abre
    APP_USER ||--o{
        JOB : dispara
    SNAPSHOT ||--o{
        QUESTIONNAIRE_IMPORT : avaliado_por
    QUESTIONNAIRE_IMPORT ||--|{
        QUESTIONNAIRE_RESPONSE : contem
    QUESTIONNAIRE_IMPORT ||--o{
        ANALYSIS_REPORT : analisa
```

**Regras que valem para todas as tabelas:**
- **Questionário:** `QUESTIONNAIRE_*` e `ANALYSIS_REPORT` existem só na instância local. Nunca são copiadas para `pub` nem exportadas (RNF08).
- **Versão travada:** `SNAPSHOT.locked = true` impede despublicar ou trocar a versão durante a coleta (fase 4, D31).
- **Embeddings:** a dimensão do `vector` depende do modelo (BGE-M3 tem 1024, SPECTER2 tem 768). A etapa 2 decide entre uma tabela por modelo e uma coluna por dimensão, e registra a escolha em `03_decisoes.md`.
- **Esquema `pub`:** tem as tabelas `program`, `paper`, `authorship`, `researcher`, `topic`, `paper_topic`, `paper_map`, `facet`, `oa_*`, `paper_oa_topic`, `crosswalk`, `oa_trend`, `related_work`, `similar_paper` e `metric` (só as métricas que a página do método mostra), cada uma com `snapshot_id`.

## 4. Atividade do pipeline completo

```mermaid
flowchart TD
    S((início)) --> C[Configurar fonte e programas]
    C --> E[Extrair OAI-PMH completo ou incremental]
    E --> K{Total confere com completeListSize e web?}
    K -- não --> X1((para e registra))
    K -- sim --> L[Limpar, unificar nomes, deduplicar, recuperar datas]
    L --> T[Baixar PDFs, converter, extrair seções]
    T --> V[Embeddings em cache]
    V --> M[Modelar tópicos com a configuração escolhida]
    M --> R[Rótulos e facetas por LLM]
    R --> O[Classificar no OpenAlex]
    O --> W[Cruzamento, tendências, ausência]
    W --> Q[Literatura relacionada]
    Q --> Me[Métricas e relatório]
    Me --> Rev{Administrador aprova?}
    Rev -- não --> M
    Rev -- sim --> P[Publicar versão]
    P --> U[URL pública /dashboard/sigla]
    U --> F[Administrador cola o link do formulário]
    F --> Fim((fim))
```

## 5. Sequência de uma etapa disparada no painel

```mermaid
sequenceDiagram
    actor Adm as Administrador
    participant Web as Painel (Vue)
    participant API as API (FastAPI)
    participant DB as PostgreSQL
    participant Wk as Worker (GPU)

    Adm->>Web: escolhe etapa e programa
    Web->>API: POST /admin/jobs
    API->>DB: INSERT job (status = queued)
    API-->>Web: id do job
    loop até terminar
        Wk->>DB: pega o próximo job (FOR UPDATE SKIP LOCKED)
        Wk->>Wk: executa e grava log e métricas
        Wk->>DB: UPDATE job (log, progresso)
        Web->>API: GET /admin/jobs/{id}
        API->>DB: SELECT job
        API-->>Web: estado, log, progresso
    end
    Wk->>DB: UPDATE job (status = done, segundos, métricas)
    Web-->>Adm: relatório da etapa
```

## 6. Implantação

```mermaid
flowchart LR
    subgraph Local[Máquina de desenvolvimento e geração]
        direction TB
        Wl[worker + GPU A4000]
        Al[API]
        Pl[(PostgreSQL)]
        Vl[web]
        Ol[[Ollama]]
        Wl --- Pl
        Al --- Pl
        Vl --- Al
        Wl --- Ol
    end
    subgraph VPS[VPS, só leitura]
        direction TB
        Av[API]
        Pv[(PostgreSQL, só esquema pub)]
        Vv[web]
        Av --- Pv
        Vv --- Av
    end
    Local -- exporta versão publicada, pull e FTP --> VPS
    VPS -- Cloudflare Tunnel --> Internet((astas.overclk.tech/dashboard/ppgnano))
```

Na VPS, a dashboard não recalcula nada (RNF03, RNF05).

## 7. Estudo do modelo definitivo

```mermaid
flowchart LR
    I[Entradas: resumo EN, resumo PT, texto completo, vetores combinados] --> G[Grade: modelos × K × sementes]
    G --> Sc[Métricas iguais para todas as execuções]
    Sc --> Rk[Regra de escolha v2 do Artigo 2]
    Rk --> Ch[Checagens independentes: texto completo, bootstrap, mesmas obras]
    Ch --> Fz[Congelar o vencedor]
    Fz --> OAc[Só então: concordância com a OpenAlex]
```

A OpenAlex entra só depois da escolha. Se entrasse antes, a comparação deixaria de ser independente (`docs/03_decisoes.md`, D12).

## 8. Ponte local × OpenAlex

```mermaid
flowchart TB
    subgraph Local[Descoberta, de baixo para cima]
        Tx[textos do programa] --> TM[modelo de tópicos] --> LT[linhas T01..Tn]
    end
    subgraph Global[Classificação, de cima para baixo]
        Tx2[título + resumo de cada obra] --> CL[classificador OpenAlex v2] --> H[Domain > Field > Subfield > Topic]
    end
    LT --> X[cruzamento obra a obra nos 4 níveis]
    H --> X
    X --> FP[pegada de cada linha]
    FP --> TR[série anual no mundo e no Brasil]
    TR --> TD[tendência local × mundo]
    FP --> AU[períodos sem registros, como indício]
    FP --> RL[literatura relacionada]
```

## 9. Questionário e catálogo de tópicos

```mermaid
flowchart LR
    P([Participante]) --> U[abre /dashboard/ppgnano]
    U --> B[busca o próprio tema]
    B --> T[vê em quais tópicos T01..Tn ele aparece]
    T --> F[abre o formulário pelo botão]
    F --> Q[escolhe os mesmos códigos e avalia de 1 a 5]
    Q --> R[(respostas no formulário, nunca na plataforma)]
    R --> An[análise local: nota humana × métricas do tópico]
```

O código do tópico é a única ligação entre a resposta e o sistema. Por isso ele é estável dentro de uma versão publicada (RF-A07, RF-D03).
