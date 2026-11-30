# ASTAS Platform

**AI-Driven Scientometrics Trend Analysis System.** Mostra o que cada programa de pós-graduação pesquisa: os tópicos das teses e dissertações, como eles mudam no tempo e onde ficam na literatura mundial do OpenAlex.

Dissertação de mestrado de Luiz Batista Cardoso, Programa de Pós-Graduação em Nanociências (PPGNano), Universidade Franciscana (UFN).

> **Estado:** etapa 1 (requisitos e modelagem). O plano completo está em [docs/02_etapas.md](docs/02_etapas.md).

## Como funciona

```mermaid
flowchart LR
    TEDE[(TEDE<br/>OAI-PMH)] --> W[Worker<br/>coleta, tópicos,<br/>OpenAlex, LLM]
    W --> DB[(PostgreSQL)]
    A[Painel admin<br/>/admin, com login] --> API[API FastAPI]
    API --> DB
    DB --> S[Versão publicada]
    S --> D[Dashboard pública<br/>/dashboard/ppgnano]
```

- **Painel administrativo:** em `/admin`, com login. Configura a fonte do TEDE, escolhe os programas, roda o processamento e publica uma versão.
- **Dashboard pública:** em `/dashboard/{sigla}` (ex.: `/dashboard/ppgnano`), sem login. Lê só a versão publicada; nenhum modelo roda enquanto ela está no ar.

## Requisitos

| Parte | Requisito |
|---|---|
| Rodar a dashboard | Docker com Compose. Não precisa de GPU. |
| Gerar os dados | GPU NVIDIA (recomendado; testado numa RTX A4000 com 16 GB) **ou** chaves de API do OpenAlex e do Gemini. Sem GPU, o classificador do OpenAlex usa a API e o LLM usa o Gemini. |
| LLM local | [Ollama](https://ollama.com) em `localhost:11434` com `qwen3:14b`. |

## Documentação

| Arquivo | Conteúdo |
|---|---|
| [00_visao.md](docs/00_visao.md) | O que é, atores, escopo, glossário |
| [01_requisitos.md](docs/01_requisitos.md) | Requisitos funcionais e não funcionais |
| [02_etapas.md](docs/02_etapas.md) | Plano por etapas |
| [03_decisoes.md](docs/03_decisoes.md) | Decisões e motivos |
| [04_modelagem.md](docs/04_modelagem.md) | Diagramas (casos de uso, domínio, banco, pipeline, implantação) |
| [05_verificacao.md](docs/05_verificacao.md) | Verificação quantitativa e qualitativa |
| [06_infra_gpu.md](docs/06_infra_gpu.md) | Docker, GPU, Ollama e disco |
| [07_interface.md](docs/07_interface.md) | Tema, idiomas e celular, com tarefas |
| [08_backlog.md](docs/08_backlog.md) | Tarefas por etapa, critérios de pronto e protocolo |
| [09_roteiro_sessoes.md](docs/09_roteiro_sessoes.md) | Ordem das conversas, prompts e checagens |
| [referencias.md](docs/referencias.md) | Referências com DOI |
| [notas/openalex_ausencia.md](docs/notas/openalex_ausencia.md) | Períodos sem registros no OpenAlex |

## Origem

Reúne três repositórios anteriores, que continuam como registro dos artigos: `astas-minimal` (coleta e banco), `astas-topicmodel` (tópicos e OpenAlex) e `astas-interface` (primeira dashboard, só do PPGNano).

## Créditos

Desenvolvido por Luiz Batista Cardoso · design com [FUSE UI](https://fuseui.overclk.tech/), da Overclock.
