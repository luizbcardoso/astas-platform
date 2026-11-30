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
        D5(Ver trabalho e pesquisador RF-D07/08)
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

## 2. Domínio

```mermaid
classDiagram
    class Program {
      collection
      slug
      name_pt
      name_en
      historic_names
      description
      created_on
      questionnaire_url
      enabled
    }
    class Work {
      handle
      title_pt
      title_en
      type
      defense_date
      abstract_pt
      abstract_en
      keywords
      access
    }
    class Record {
      oai_id
      last_modified
      merged_into
    }
    class Researcher {
      name
      description
    }
    class Authorship {
      role
    }
    class FullText {
      markdown
      introduction
      conclusion
      converter
    }
    class TopicModelRun {
      model
      input
      params
      seed
      metrics
      created_at
    }
    class Topic {
      code
      label_pt
      label_en
      top_terms
      metrics
    }
    class WorkTopic {
      weight
    }
    class OpenAlexTopic {
      topic_id
      subfield
      field
      domain
    }
    class WorkOpenAlex {
      rank
      probability
      route
    }
    class GlobalTrend {
      year
      scope
      count
      share
    }
    class RelatedWork {
      openalex_id
      score
      reason
    }
    class Snapshot {
      version
      published
      manifest
    }
    class Job {
      kind
      status
      log
      metrics
      seconds
    }

    Program "1" o-- "*" Work
    Work "1" *-- "1..*" Record : publicado como
    Work "1" -- "*" Authorship
    Researcher "1" -- "*" Authorship
    Work "1" -- "0..1" FullText
    Program "1" o-- "*" TopicModelRun
    TopicModelRun "1" *-- "*" Topic
    Work "1" -- "*" WorkTopic
    Topic "1" -- "*" WorkTopic
    Work "1" -- "*" WorkOpenAlex
    OpenAlexTopic "1" -- "*" WorkOpenAlex
    OpenAlexTopic "1" -- "*" GlobalTrend
    Topic "1" -- "*" RelatedWork
    Program "1" o-- "*" Snapshot
    Snapshot "1" --> "1" TopicModelRun : congela
    Program "1" -- "*" Job
```

O losango cheio indica composição: o registro não existe sem a obra, e o tópico não existe sem a execução. O losango vazio indica agregação. Um `Snapshot` congela uma execução: é ela que a dashboard mostra e que o questionário avalia.

## 3. Banco de dados (esboço; as migrações da etapa 2 são a versão que vale)

As tabelas ficam em dois esquemas. `work` guarda as tabelas de trabalho, escritas pelo worker. `pub` guarda as tabelas da versão publicada, que só são lidas pela dashboard. Assim a dashboard nunca vê dados pela metade.

```mermaid
erDiagram
    PROGRAM ||--o{ WORK : tem
    WORK ||--|{ RECORD : publicado_como
    WORK ||--o{ AUTHORSHIP : tem
    RESEARCHER ||--o{ AUTHORSHIP : participa
    WORK ||--o| FULL_TEXT : tem
    PROGRAM ||--o{ MODEL_RUN : gera
    MODEL_RUN ||--|{ TOPIC : contem
    TOPIC ||--o{ WORK_TOPIC : agrupa
    WORK ||--o{ WORK_TOPIC : pertence
    WORK ||--o{ WORK_OPENALEX : classificado
    OPENALEX_TOPIC ||--o{ WORK_OPENALEX : recebe
    OPENALEX_TOPIC ||--o{ GLOBAL_TREND : serie
    TOPIC ||--o{ RELATED_WORK : sugere
    PROGRAM ||--o{ SNAPSHOT : publica
    SNAPSHOT }o--|| MODEL_RUN : congela
    PROGRAM ||--o{ JOB : processa
    ADMIN_USER ||--o{ JOB : dispara
```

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
    P --> U[URL pública /sigla]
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
    VPS -- Cloudflare Tunnel --> Internet((astas.overclk.tech/ppgnano))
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
    P([Participante]) --> U[abre /ppgnano]
    U --> B[busca o próprio tema]
    B --> T[vê em quais tópicos T01..Tn ele aparece]
    T --> F[abre o formulário pelo botão]
    F --> Q[escolhe os mesmos códigos e avalia de 1 a 5]
    Q --> R[(respostas no formulário, nunca na plataforma)]
    R --> An[análise local: nota humana × métricas do tópico]
```

O código do tópico é a única ligação entre a resposta e o sistema. Por isso ele é estável dentro de uma versão publicada (RF-A07, RF-D03).
