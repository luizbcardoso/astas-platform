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

## 2. Domínio (proposta v2, em discussão com o Luiz em 2026-11-30)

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
