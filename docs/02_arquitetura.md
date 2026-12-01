# 02 Arquitetura

## Stack

| Camada | Tecnologia |
|---|---|
| Web (admin e dashboard) | [Vue 3](https://vuejs.org/guide/introduction.html), [Vue Router](https://router.vuejs.org/), [Vite](https://vite.dev/guide/), [TypeScript](https://www.typescriptlang.org/docs/), [FUSE UI](https://fuseui.overclk.tech/llms.txt) (sobre [Tailwind CSS v4](https://tailwindcss.com/docs/installation/using-vite) e [Reka UI](https://reka-ui.com/)), [vue-i18n](https://vue-i18n.intlify.dev/) |
| API | Python 3.12, [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy 2](https://docs.sqlalchemy.org/en/20/), [Alembic](https://alembic.sqlalchemy.org/en/latest/), [Pydantic](https://docs.pydantic.dev/latest/) |
| Worker | Python 3.12 com CUDA: coleta ([OAI-PMH 2.0](https://www.openarchives.org/OAI/openarchivesprotocol.html)), extração de PDF, modelos, [classificador do OpenAlex](https://github.com/ourresearch/openalex-topic-classification) |
| Dependências | [`uv`](https://docs.astral.sh/uv/) com `uv.lock` no Python; `npm` com [`package-lock.json`](https://docs.npmjs.com/cli/v10/configuring-npm/package-lock-json) na web; versões exatas |
| Banco | [PostgreSQL](https://www.postgresql.org/docs/current/) com [pgvector](https://github.com/pgvector/pgvector) (imagem `pgvector/pgvector`) |
| LLM | [Ollama](https://docs.ollama.com/) local ([Qwen3 14B](https://huggingface.co/Qwen/Qwen3-14B)) como principal; API externa compatível com OpenAI (ex.: [GLM](https://docs.z.ai/guides/overview/quick-start)) ou [Gemini](https://ai.google.dev/gemini-api/docs/openai) como alternativa, ativada só se o local falhar na calibração (D43) |
| Orquestração | [Docker Compose](https://docs.docker.com/compose/), com o worker no [perfil](https://docs.docker.com/compose/how-tos/profiles/) `gpu` ([reserva de GPU](https://docs.docker.com/compose/how-tos/gpu-support/)) ou `cpu` |

As versões são fixadas na etapa 2, depois de conferidas na documentação oficial.

## Rotas

| Rota | Acesso | Uso |
|---|---|---|
| `/` | público | redireciona para `/dashboard` |
| `/dashboard` | público | lista os programas publicados |
| `/dashboard/{sigla}/…` | público | dashboard do programa (sigla fixa em `config/programs.yaml`): `topicos/T03`, `trabalhos/{id}` (número final do handle), `mundo`, `metodo` |
| `/admin/…` | login | painel |
| `/api/public/…` | público, só leitura do esquema `pub` | dados da dashboard |
| `/api/admin/…` | sessão | dados e jobs do admin |

## Domínio

```mermaid
classDiagram
    direction LR
    Program "1" -- "*" Paper
    Paper "1" -- "*" Authorship
    Researcher "1" -- "*" Authorship
    Paper "1" -- "*" PaperFile
    Program "1" -- "*" ModelRun
    ModelRun "1" -- "*" Topic
    Paper "*" -- "*" Topic : PaperTopic
    Paper "*" -- "0..3" OpenAlexTopic : PaperOpenAlexTopic
    Paper "*" -- "*" Sdg : PaperSdg
    OpenAlexTopic "*" --> "0..1" OpenAlexTopic : parent
    Snapshot "*" --> "1" ModelRun
    Program "1" -- "*" Snapshot
```

| Entidade | Campos principais | Observação |
|---|---|---|
| `Program` | `collection` (texto, ex.: `280`), `slug`, `acronym`, `name` (jsonb pt/en; sem `en`, usa o `pt`), `former_names[]`, `description`, `founded_on`, `logo` (jsonb, claro e escuro; sem logo, a sigla em texto), `survey_url`, `process_enabled`, `publish_enabled`, `is_validated` | Um dos 5 PPGs. Os campos fixos vêm de `config/programs.yaml`; `survey_url` e as chaves `*_enabled` só no banco |
| `Paper` | `program_id`, `handle` (`UFN-BDTD/1000`), `oai_identifier`, `degree` (master, doctorate), `year`, `year_source` (metadado, capa), `language`, `text_status` (full, partial_only, none), `defended_on`, `title`, `title_en`, `abstract_pt`, `abstract_en`, `keywords_pt[]`, `keywords_en[]`, `committee[]`, `access_rights`, `source_url`, `provenance` (jsonb) | `provenance` registra o que foi traduzido por IA e por qual modelo, campo a campo. A banca é só texto |
| `Researcher` | `name`, `aliases[]` | Pessoa que aparece nos trabalhos. Não faz login |
| `Authorship` | `paper_id`, `researcher_id`, `role` (author, advisor, co_advisor), `position` | O papel é da ligação, não da pessoa |
| `PaperFile` | `original_name`, `bundle`, `path`, `md5`, `sha256`, `source_url`, `name_signal` (partial, full, neutral), `access_status` (on_disk, embargoed, missing), `page_count`, `page_sources` (jsonb: páginas por camada), `is_chosen`, `choice_reason`, `needs_review` | PDF em `media/`. O `md5` é comparado com o do TEDE para decidir se baixa de novo; a escolha da versão segue a D71 |
| `ModelRun` | `program_id`, `params` (jsonb), `status`, `started_at`, `finished_at` | Uma execução de modelagem |
| `Topic` | `run_id`, `code` (T01…), `label` (jsonb pt/en), `terms[]` | Tópico local de uma execução |
| `PaperTopic` | `paper_id`, `topic_id`, `weight`, `is_primary` | Peso do trabalho em cada tópico |
| `OpenAlexTopic` | `id` (id do OpenAlex), `level` (domain, field, subfield, topic), `name`, `parent_id` | A hierarquia do OpenAlex numa tabela só |
| `PaperOpenAlexTopic` | `paper_id`, `openalex_topic_id`, `rank` (1 a 3), `score`, `source` (local, api) | Como no OpenAlex: o rank 1 é o tópico principal |
| `Snapshot` | `program_id`, `run_id`, `version`, `status` (draft, published, archived), `published_at`, `frozen_at`, `manifest` (jsonb) | Congelada (`frozen_at`), não pode ser despublicada nem trocada, e os rótulos daquele programa não podem ser editados; só o admin descongela, com registro em `audit_event` |
| `Sdg` | `id` (1 a 17), `name` (jsonb pt/en), `color` | Os 17 ODS, carregados de `config/sdgs.yaml` (nomes do Ipea e do OpenAlex, cores oficiais) |
| `PaperSdg` | `paper_id`, `sdg_id`, `score`, `source` (local, api) | Todos os 17 scores ficam guardados (média de 3 execuções). Análises usam o corte de 0,4; a dashboard mostra a partir de 0,5 (D75) |
| `User` | `email`, `password_hash`, `last_login_at` | Criado na tela de configuração da primeira visita. Hash Argon2id ([RFC 9106](https://www.rfc-editor.org/rfc/rfc9106); parâmetros mínimos do [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): 19 MiB, t=2, p=1), com [argon2-cffi](https://argon2-cffi.readthedocs.io/) |

**Tabelas de apoio** (fora do diagrama):
- `user_session`: `token_hash` (SHA-256 do token), `user_id`, `created_at`, `expires_at`, `last_seen_at`. O token aleatório vai só no cookie.
- `login_attempt`: contagem de erros por conta, para o bloqueio de 15 min. Com um admin só, um ataque pode bloquear o Luiz por 15 min; é aceito e documentado.
- `setting`: `key`, `value`, `updated_at`. O `.env` dá os valores padrão (por exemplo, `OPENALEX_ROUTE`, `LLM_PROVIDER`), e o admin pode sobrepor.
- `job`: fila, estado, progresso, `heartbeat_at`, log.
- `audit_event`: correções da limpeza.
- `review_item`: fusões e divergências a conferir.
- `metric`: `run_id`, `topic_id` (pode ser vazio), `name`, `value`.
- `embedding`: `paper_id`, `model`, `input`, `vector`. Todo embedding gerado por qualquer método (BGE-M3, SPECTER2, perfis da entrada C, testes) é guardado aqui. A coluna é `vector` sem dimensão fixa, e cada modelo tem um índice HNSW parcial por expressão (`(vector::vector(1024)) ... WHERE model = ...`), como no [README do pgvector](https://github.com/pgvector/pgvector#can-i-store-vectors-with-different-dimensions-in-the-same-column). O HNSW indexa até 2.000 dimensões em `vector` e 4.000 em `halfvec`.
- `paper_section`: `paper_id`, `file_id`, `kind` (resumo, abstract, introduction, objectives, methods, results, articles, conclusion, references), `title`, `first_page`, `last_page`, `method` (outline, toc, pattern, front), `status` (found, omitted, out_of_range), `char_count`, `text`. Resultado da extração (D70).
- `document_chunk`: trechos de uma `paper_section`, se a estratégia S3 ficar (D53).
- `facet`.
- `openalex_trend`: `openalex_topic_id`, `year`, `scope` (world, brazil), `count`, `share`.
- `related_work`: `run_id`, `paper_id`, `related_paper_id`, `rank`, `similarity` (os 5 parecidos, RF-A18).
- `paper_projection`: `run_id`, `paper_id`, `x`, `y`; o método e a semente ficam nos `params` da execução (RF-A18).
- `literature_item`: artigos do OpenAlex escolhidos para tópicos e trabalhos, com o motivo (RF-A09).
- `oai_record`: `identifier`, `datestamp`, `set_spec`, `xml`, `sha256`, `deleted`. O hash diz se o registro mudou na coleta incremental.
- `cache`: respostas de API e de LLM pelo hash da entrada.

O cruzamento tópico local × OpenAlex é calculado por consulta, e não guardado.

## Armazenamento

- **Esquema `work`:** tudo que o worker e o admin escrevem.
- **Esquema `pub`:** a única coisa que a dashboard lê. As tabelas de `pub` têm `snapshot_id`, e `pub.active_snapshot(program_id, snapshot_id)` diz qual versão está no ar para cada programa. Publicar copia os dados daquela execução de `work` para `pub` com o novo `snapshot_id`; voltar a uma versão anterior só troca a linha de `active_snapshot`, porque as cópias antigas continuam lá.
- **Modelos e migrações:** os mesmos modelos do SQLAlchemy servem aos dois esquemas, com [`schema_translate_map`](https://docs.sqlalchemy.org/en/20/core/connections.html#translation-of-schema-names). A primeira migração cria as extensões `vector` e `unaccent`.
- **`media/`:** PDFs e figuras. As seções extraídas ficam no banco (`paper_section`).
- **`cache/`:** arquivos temporários que podem ser apagados.
- **CSV:** só como exportação de relatório. O CSV do questionário não é guardado (D74).

## Testes

- **API e worker:** [pytest](https://docs.pytest.org/) contra um PostgreSQL com pgvector de verdade (o serviço `db` do Compose de teste), com fixtures pequenas montadas à mão. Os jobs de GPU têm uma versão falsa, que devolve resultados fixos, para os testes rodarem só na CPU.
- **Web:** [Vitest](https://vitest.dev/) para componentes e funções; [Playwright](https://playwright.dev/) para capturas, erro de console e transbordo (E2-10).
- **Extração:** um teste por grupo do catálogo de `guias/extracao_pdf/`.
- **CI:** `make ci` roda tudo localmente; o workflow do GitHub repete o mesmo quando houver push.

## Implantação

- **Local:** todos os serviços, com o worker na GPU ([NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)) e o Ollama no host (`host.docker.internal:11434`).
- **Servidor público:** fora do escopo deste projeto; o Luiz configura depois. A única regra para o código é que a dashboard lê só o esquema `pub`.
