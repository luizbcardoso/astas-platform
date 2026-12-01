# ASTAS Platform

**AI-Driven Scientific Trend Analysis System.** Maps the research topics of a graduate program's theses and dissertations and compares them with world literature in OpenAlex.

Final version of ASTAS, built at the Graduate Program in Nanosciences (PPGNano) of Universidade Franciscana (UFN). It replaces three earlier repositories, kept as the record of the papers: `astas-minimal` (harvest), `astas-topicmodel` (topics and OpenAlex) and `astas-interface` (first dashboard).

```mermaid
flowchart LR
    TEDE[(TEDE)] --> W[Worker: harvest, PDFs, topics, OpenAlex, SDGs]
    W --> DB[(PostgreSQL)]
    A[admin] --> DB
    DB --> P[Published version] --> D[dashboard]
```

- **`/admin`** (login): configures, processes, evaluates and publishes.
- **`/dashboard/{slug}`** (public, e.g. `/dashboard/ppgnano`): shows only the published version. No model runs while the page is served.

## Requirements

| To | You need |
|---|---|
| View the dashboard | Docker with Compose |
| Generate the data | NVIDIA GPU (recommended; without a GPU the OpenAlex classifier runs through its API), a free OpenAlex key (world series and related literature), Ollama; an external LLM key only if calibration asks for it (D43) |

## Documentation

| File | Content |
|---|---|
| [01_requirements.md](docs/01_requirements.md) | What the system does |
| [02_architecture.md](docs/02_architecture.md) | Stack, routes, data model, storage, tests, environment |
| [03_method.md](docs/03_method.md) | Topic modeling, OpenAlex bridge, SDGs, quantitative and qualitative verification |
| [04_interface.md](docs/04_interface.md) | Dashboard and admin design |
| [05_backlog.md](docs/05_backlog.md) | Phases, stages, tasks, evidence and gates |
| [decisions.md](docs/decisions.md) | Decisions and reasons |
| [questionnaire.md](docs/questionnaire.md) | Google Forms questionnaire and the admin report page |
| [references.md](docs/references.md) | Sources |
| [guides/](docs/guides/) | Tested guides with reference code (PDF extraction, Docling on Docker) |
| [notes/](docs/notes/) | Method notes for the papers |

## Credits

Developed by Luiz Batista Cardoso · design with [FUSE UI](https://fuseui.overclk.tech/) by Overclock.
