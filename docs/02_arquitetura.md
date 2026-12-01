# 02 Arquitetura

## Stack

| Camada | Tecnologia |
|---|---|
| Web (admin e dashboard) | [Vue 3](https://vuejs.org/guide/introduction.html), [Vue Router](https://router.vuejs.org/), [Vite](https://vite.dev/guide/), [TypeScript](https://www.typescriptlang.org/docs/), [FUSE UI](https://fuseui.overclk.tech/llms.txt) (sobre [Tailwind CSS v4](https://tailwindcss.com/docs/installation/using-vite) e [Reka UI](https://reka-ui.com/)), [vue-i18n](https://vue-i18n.intlify.dev/) |
| API | [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy 2](https://docs.sqlalchemy.org/en/20/), [Alembic](https://alembic.sqlalchemy.org/en/latest/), [Pydantic](https://docs.pydantic.dev/latest/) |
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
| `/dashboard/{sigla}/…` | público | dashboard do programa (sigla fixa em `config/programs.yaml`) |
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
| `Program` | `collection_id`, `slug`, `acronym`, `name`, `former_names[]`, `description`, `founded_on`, `survey_url`, `is_active` | Um dos 5 PPGs |
| `Paper` | `handle`, `degree` (master, doctorate), `defended_on`, `title`, `title_en`, `abstract_pt`, `abstract_en`, `keywords_pt[]`, `keywords_en[]`, `committee[]`, `access_rights`, `source_url`, `provenance` (jsonb) | `provenance` registra o que foi traduzido por IA e por qual modelo, campo a campo. A banca é só texto |
| `Researcher` | `name`, `aliases[]` | Pessoa que aparece nos trabalhos. Não faz login |
| `Authorship` | `paper_id`, `researcher_id`, `role` (author, advisor, co_advisor), `position` | O papel é da ligação, não da pessoa |
| `PaperFile` | `kind` (pdf, markdown), `path`, `md5`, `sha256`, `source_url` | Arquivo em `media/`. O `md5` é comparado com o do TEDE para decidir se baixa de novo |
| `ModelRun` | `program_id`, `params` (jsonb), `status`, `started_at`, `finished_at` | Uma execução de modelagem |
| `Topic` | `run_id`, `code` (T01…), `label` (jsonb pt/en), `terms[]` | Tópico local de uma execução |
| `PaperTopic` | `paper_id`, `topic_id`, `weight`, `is_primary` | Peso do trabalho em cada tópico |
| `OpenAlexTopic` | `id` (id do OpenAlex), `level` (domain, field, subfield, topic), `name`, `parent_id` | A hierarquia do OpenAlex numa tabela só |
| `PaperOpenAlexTopic` | `paper_id`, `openalex_topic_id`, `rank` (1 a 3), `score`, `source` (local, api) | Como no OpenAlex: o rank 1 é o tópico principal |
| `Snapshot` | `program_id`, `run_id`, `version`, `status` (draft, published, archived), `published_at`, `frozen_at` | `frozen_at` preenchido impede mudar a versão durante a coleta |
| `Sdg` | `id` (1 a 17), `name` (jsonb pt/en), `color` | Os 17 ODS, carregados de `config/sdgs.yaml` (nomes do Ipea e do OpenAlex, cores oficiais) |
| `PaperSdg` | `paper_id`, `sdg_id`, `score`, `source` (local, api) | Todos os 17 scores ficam guardados; a marcação usa o corte de 0,4 |
| `User` | `email`, `password_hash`, `last_login_at` | Criado na tela de configuração da primeira visita. Hash Argon2id ([RFC 9106](https://www.rfc-editor.org/rfc/rfc9106); parâmetros mínimos do [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): 19 MiB, t=2, p=1), com [argon2-cffi](https://argon2-cffi.readthedocs.io/) |

**Tabelas de apoio** (fora do diagrama):
- `user_session`: `token_hash` (SHA-256 do token), `user_id`, `created_at`, `expires_at`, `last_seen_at`. O token aleatório vai só no cookie.
- `login_attempt`: contagem de erros por conta, para o bloqueio de 15 min.
- `job`: fila e log.
- `audit_event`: correções da limpeza.
- `review_item`: fusões e divergências a conferir.
- `metric`: `run_id`, `topic_id` (pode ser vazio), `name`, `value`.
- `embedding`: `paper_id`, `model`, `input`, `vector`. Todo embedding gerado por qualquer método (BGE-M3, SPECTER2, perfis da entrada C, testes) é guardado aqui. A coluna é `vector` sem dimensão fixa, e cada modelo tem um índice HNSW parcial por expressão (`(vector::vector(1024)) ... WHERE model = ...`), como no [README do pgvector](https://github.com/pgvector/pgvector#can-i-store-vectors-with-different-dimensions-in-the-same-column). O HNSW indexa até 2.000 dimensões em `vector` e 4.000 em `halfvec`.
- `document_chunk`: trechos do texto completo.
- `facet`.
- `openalex_trend`: `openalex_topic_id`, `year`, `scope` (world, brazil), `count`, `share`.
- `related_work`.
- `oai_record`: XML bruto da coleta.
- `cache`: respostas de API e de LLM pelo hash da entrada.
- `survey_response` e `survey_report`: só na instância local.

O cruzamento tópico local × OpenAlex é calculado por consulta, e não guardado.

## Armazenamento

- **Esquema `work`:** tudo que o worker e o admin escrevem.
- **Esquema `pub`:** cópia da versão publicada, a única coisa que a dashboard lê. Publicar copia de `work` para `pub`. Voltar a uma versão anterior troca a versão ativa.
- **`media/`:** PDFs, Markdown extraído e figuras.
- **`cache/`:** arquivos temporários que podem ser apagados.
- **CSV:** só como exportação de relatório.

## Implantação

- **Local:** todos os serviços, com o worker na GPU ([NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html)) e o Ollama no host (`host.docker.internal:11434`).
- **VPS:** recebe a exportação do esquema `pub` e os arquivos de `media/` usados por ela, e roda `db`, `api` e `web`. Não calcula nada localmente: não tem GPU nem modelos. Se o admin quiser, um worker no perfil `api` roda só os jobs que dependem de API: coleta incremental, classificação pela [API do OpenAlex](https://help.openalex.org/how-to-use-the-api/rate-limits-and-authentication) e textos pelo Gemini. As chaves ficam no `.env` (`OPENALEX_ROUTE=api`, `OPENALEX_API_KEY`, `LLM_PROVIDER=gemini`, `GEMINI_API_KEY`). Modelagem, embeddings e ODS ficam na máquina local. Fica atrás de um [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/).
