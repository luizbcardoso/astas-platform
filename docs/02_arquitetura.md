# 02 Arquitetura

## Stack

| Camada | Tecnologia |
|---|---|
| Web (admin e dashboard) | Vue 3, Vite, TypeScript, FUSE UI, vue-i18n |
| API | FastAPI, SQLAlchemy, Alembic |
| Worker | Python 3.12 com CUDA: coleta, extração de PDF, modelos, classificador do OpenAlex |
| Dependências | `uv` com `uv.lock` no Python; `npm` com `package-lock.json` na web; versões exatas |
| Banco | PostgreSQL com pgvector |
| LLM | Ollama local (Qwen3 14B) como principal; API externa compatível com OpenAI (ex.: GLM) ou Gemini como alternativa, ativada só se o local falhar na calibração (D43) |
| Orquestração | Docker Compose, com o worker no perfil `gpu` ou `cpu` |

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
| `PaperFile` | `kind` (pdf, markdown), `path`, `sha256`, `source_url` | Arquivo em `media/` |
| `ModelRun` | `program_id`, `params` (jsonb), `status`, `started_at`, `finished_at` | Uma execução de modelagem |
| `Topic` | `run_id`, `code` (T01…), `label` (jsonb pt/en), `terms[]` | Tópico local de uma execução |
| `PaperTopic` | `paper_id`, `topic_id`, `weight`, `is_primary` | Peso do trabalho em cada tópico |
| `OpenAlexTopic` | `id` (id do OpenAlex), `level` (domain, field, subfield, topic), `name`, `parent_id` | A hierarquia do OpenAlex numa tabela só |
| `PaperOpenAlexTopic` | `paper_id`, `openalex_topic_id`, `rank` (1 a 3), `score`, `source` (local, api) | Como no OpenAlex: o rank 1 é o tópico principal |
| `Snapshot` | `program_id`, `run_id`, `version`, `status` (draft, published, archived), `published_at`, `frozen_at` | `frozen_at` preenchido impede mudar a versão durante a coleta |
| `User` | `email`, `password_hash`, `last_login_at` | Criado na tela de configuração da primeira visita. Hash Argon2id |

**Tabelas de apoio** (fora do diagrama):
- `job`: fila e log.
- `audit_event`: correções da limpeza.
- `review_item`: fusões e divergências a conferir.
- `metric`: `run_id`, `topic_id` (pode ser vazio), `name`, `value`.
- `embedding`: `paper_id`, `model`, `input`, `vector`. Todo embedding gerado por qualquer método (BGE-M3, SPECTER2, perfis da entrada C, testes) é guardado aqui.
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

- **Local:** todos os serviços, com o worker na GPU e o Ollama no host (`host.docker.internal:11434`).
- **VPS:** recebe só a exportação do esquema `pub` e os arquivos de `media/` usados por ela. Não tem worker nem GPU. Fica atrás de um Cloudflare Tunnel.
