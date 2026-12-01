# ASTAS Platform

**AI-Driven Scientific Trend Analysis System.** Mapeia os tópicos de pesquisa das teses e dissertações de um programa de pós-graduação e os compara com a literatura mundial do OpenAlex.

Versão final do ASTAS, desenvolvido no Programa de Pós-Graduação em Nanociências (PPGNano) da Universidade Franciscana (UFN). Ela substitui três repositórios anteriores, que ficam como registro dos artigos: `astas-minimal` (coleta), `astas-topicmodel` (tópicos e OpenAlex) e `astas-interface` (primeira dashboard).

```mermaid
flowchart LR
    TEDE[(TEDE)] --> W[Worker: coleta, PDFs, tópicos, OpenAlex]
    W --> DB[(PostgreSQL)]
    A[admin] --> DB
    DB --> P[Versão publicada] --> D[dashboard]
```

- **`/admin`** (com login): configura, processa, avalia e publica.
- **`/dashboard/{sigla}`** (público, ex.: `/dashboard/ppgnano`): mostra só a versão publicada. Nenhum modelo roda enquanto a página está no ar.

## Requisitos para rodar

| Para | Precisa de |
|---|---|
| Ver a dashboard | Docker com Compose |
| Gerar os dados | GPU NVIDIA (recomendado; sem GPU, o classificador usa a API do OpenAlex) e chave gratuita do OpenAlex (séries mundiais e literatura relacionada); chave de um LLM externo só se a calibração pedir (D43) |
| LLM local | Ollama |

## Documentação

| Arquivo | Conteúdo |
|---|---|
| [01_requisitos.md](docs/01_requisitos.md) | O que o sistema faz |
| [02_arquitetura.md](docs/02_arquitetura.md) | Stack, rotas, domínio, armazenamento e implantação |
| [03_metodo.md](docs/03_metodo.md) | Tópicos, ponte com o OpenAlex e verificação quantitativa e qualitativa |
| [04_interface.md](docs/04_interface.md) | Tema, idiomas e celular |
| [05_ambiente.md](docs/05_ambiente.md) | Máquina, GPU e serviços |
| [06_backlog.md](docs/06_backlog.md) | Fases, etapas, tarefas e critérios de pronto |
| [07_fluxo.md](docs/07_fluxo.md) | Checklist do fluxo inteiro, com os portões entre as fases |
| [decisoes.md](docs/decisoes.md) | Decisões e motivos |
| [pendencias.md](docs/pendencias.md) | O que está decidido, o que falta conferir e o que se mede na execução |
| [questionario.md](docs/questionario.md) | Formulário pronto para o Google Forms e livro de códigos |
| [referencias.md](docs/referencias.md) | Fontes |
| [guias/](docs/guias/) | Guias testados para o agente: Docling no Docker, extração dos PDFs (com código de referência) |
| [notas/](docs/notas/) | Notas de método para os artigos |

## Créditos

Desenvolvido por Luiz Batista Cardoso · design com [FUSE UI](https://fuseui.overclk.tech/), da Overclock.
