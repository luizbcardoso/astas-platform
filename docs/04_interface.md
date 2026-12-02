# 04 Interface

Base: [Vue 3](https://vuejs.org/guide/introduction.html), [Vue Router](https://router.vuejs.org/) and [FUSE UI](https://fuseui.overclk.tech/). FUSE is recent, so its context comes from its LLM docs: [llms.txt](https://fuseui.overclk.tech/llms.txt); every docs page also exists as `.md` (e.g. [button.md](https://fuseui.overclk.tech/components/button.md)). UI texts below are the Portuguese defaults; each has an English version in `en.json`.

## FUSE

- **Install:** [official guide](https://fuseui.overclk.tech/getting-started/installation.md). `npx @overclock/fuse-ui@0.8.0 init` creates `components.json`, the tokens (`globals.css`), `cn()` and the `@` alias; `add <component>` copies code into the project; `diff` shows library changes. The npm package is only the CLI ([`@overclock/fuse-ui`](https://www.npmjs.com/package/@overclock/fuse-ui), 0.8.0, MIT). Needs Node ≥ 18, [Tailwind CSS v4](https://tailwindcss.com/docs/installation/using-vite) with `@tailwindcss/vite`, and [Reka UI](https://reka-ui.com/).
- **The agent installs FUSE and chooses the components in E2-09 (D68)**, with their code in view. The component table at the end is a suggestion, not a closed list. The library's source repository is private; what each component uses inside (e.g. the chart library) is only visible after `add`.

## Theme and colour

- [Theming](https://fuseui.overclk.tech/getting-started/theming.md) by semantic CSS tokens; [dark mode](https://fuseui.overclk.tech/getting-started/dark-mode.md) with `.dark` on `<html>` via `useColorMode`; the [theme generator](https://fuseui.overclk.tech/theme-generator) checks contrast. Default follows the device; a button switches; the choice stays in `localStorage`.
- **Fixed colour per category (D75)** in `config/palette.yaml`, created by the agent in E2-09 and validated for contrast and colour blindness in both themes ([WCAG 2.2](https://www.w3.org/TR/WCAG22/)); Luiz approves from screenshots. Colour follows the category, never its rank.
  - **Topics:** by large area (most frequent OpenAlex Domain, FR-D03), 3–4 colours, the code (T01…) always written. One colour per topic was tested in the old interface and could not be told apart.
  - **SDGs:** the official colour as a dot or border on the tag, text in the normal colour (`notes/sdg.md`). The number is always written, so colour is decorative.
- No category depends on colour alone.

## Languages

| Layer | Source | On screen |
|---|---|---|
| Interface | `pt-BR.json` and `en.json` ([vue-i18n](https://vue-i18n.intlify.dev/)) | — |
| Collection (titles, abstracts, keywords) | TEDE original; what is missing is AI-translated at generation and recorded in `Paper.provenance` | "tradução por IA" badge |
| Generated (labels, facets, method text) | Generated in both languages, editable in the admin | "gerado por IA" badge |

- **Portuguese is the default**, on the dashboard, the admin and the reports; English through the switch or `?lang=en`. Nothing is translated at visit time.
- Dates and numbers through [`Intl`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl). `<html lang>` follows the chosen language; English content inside PT pages (OpenAlex names, abstracts) gets `lang="en"`, and Portuguese content inside EN pages (original titles, abstracts, names) gets `lang="pt-BR"` ([WCAG 3.1.2](https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts.html)). The chosen language is kept in `localStorage`, like the theme, and `?lang` is carried across internal links.

## Layout and accessibility

| Width | Navigation | Content |
|---|---|---|
| < 768 px | Fixed bottom bar with the 4 sections ([Button](https://fuseui.overclk.tech/components/button.md), D46). Top: ASTAS logo with its name, the program name centred when it fits (D91), the invite (short form "Avaliar", same i18n key family; it must fit at 360 and 240 px) and a "Mais" button ([Sheet](https://fuseui.overclk.tech/components/sheet.md)) with language and theme as segmented switches (D91) and "Como foi feito" | One column, tables as card lists; UFN logo in the footer, one row (D88) |
| 768–1279 px | [Navbar](https://fuseui.overclk.tech/components/navbar.md) | Two columns |
| ≥ 1280 px | [App Shell](https://fuseui.overclk.tech/blocks/app-shell.md) and [Sidebar](https://fuseui.overclk.tech/components/sidebar.md) | [Grid](https://fuseui.overclk.tech/components/grid.md) |

- Mobile first, one idea per screen, values written on the charts; also test at 240 px (Android large font); no chart captures page scroll.
- Touch targets 44 × 44 px on phones ([WCAG 2.5.5](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)), including clickable badges, pagination, breadcrumb and filter tags; on phones the year range uses two Selects ("De", "Até") instead of a Slider.
- On every route change, `document.title` updates and focus moves to the `<h1>` (which gets `tabindex="-1"`); a "Pular para o conteúdo" link; visible focus everywhere; the bottom bar never covers the focused element (content padding = bar height + `env(safe-area-inset-bottom)`).
- **Empty and error states** (PT and EN): work without SDGs ("Nenhum ODS marcado para este trabalho"), without abstract ("Resumo não disponível no TEDE"), topic without world literature ("Sem artigos do OpenAlex ligados a este tópico"), load failure ("Não foi possível carregar. Tentar de novo"), unknown route ([Error Page](https://fuseui.overclk.tech/blocks/error-page.md)), empty search (suggests a synonym or the English term and says that "not found" is also an answer).

## Libraries outside FUSE (D54)

FUSE first; no React and no imitated components; what FUSE lacks comes from an established, maintained, open-licensed library, recorded here and in `decisions.md`. No 3D: [three.js](https://threejs.org/) adds no information here and hurts phones and accessibility.

**Work network ([Cytoscape.js](https://js.cytoscape.org/) 3.35.0, MIT, no dependencies; [paper](https://doi.org/10.1093/bioinformatics/btv557)):** the work at the centre and up to 5 similar works.
- `concentric` layout; `userZoomingEnabled`, `userPanningEnabled`, `boxSelectionEnabled` false and `autoungrabify` true, so it never captures scroll; tapping a node (`cy.on('tap', 'node', …)`) opens the work; colours read from FUSE tokens with `getComputedStyle`, again on theme change.
- Own small Vue component, loaded only on the work page (`import()`); ~139 KB gzip ([Bundlephobia](https://bundlephobia.com/package/cytoscape@3.35.0)); space reserved so the page does not shift.
- Budget: the work page stays within the "good" [Core Web Vitals](https://web.dev/articles/vitals) on a phone (LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1, Lighthouse mobile).
- The canvas is not read by screen readers; the "Trabalhos parecidos" list below carries the same information, and the block's `aria-label` points to it.
- The agent decides in E2-13 whether the network adds anything to the list; if not, it and the library are dropped.

## Animation

FUSE [Animation](https://fuseui.overclk.tech/animation.md): 32 presets as Tailwind utilities.
- Entrance (`animate-fade`, `animate-slide-up`, …) for cards and charts; `v-in-view` (`npx @overclock/fuse-ui@0.8.0 add in-view`) for content below the fold; staggering by increasing `motion-delay-{ms}`, total under 300 ms; 150–300 ms durations; re-trigger on filter by changing the `key`.
- Content never starts as `display: none`; only opacity and position animate, so screen readers, find-in-page, print and screenshots see everything.
- [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) ends every preset at once. No animation in the admin or in print. No animated counting (the Stat Card has none).

## FUSE charts

| Chart | Limit for ASTAS | Way out |
|---|---|---|
| [Bar Chart](https://fuseui.overclk.tech/charts/bar-chart.md), [Line Chart](https://fuseui.overclk.tech/charts/line-chart.md) | Values only in the hover tooltip | Totals, first and last values written next to the chart, or a [Bar List](https://fuseui.overclk.tech/charts/bar-list.md) |
| [Scatter Chart](https://fuseui.overclk.tech/charts/scatter-chart.md) | No documented click event or series highlight | Check after `add`; the list below the map makes the link |
| [Confusion Matrix](https://fuseui.overclk.tech/charts/confusion-matrix.md) | Square only | Non-square matrices as a [Table](https://fuseui.overclk.tech/components/table.md) with written numbers |
| [Sparkline](https://fuseui.overclk.tech/charts/sparkline.md), [Tracker](https://fuseui.overclk.tech/charts/tracker.md) | Shape only | First and last values (or "▲ cresce", "▼ cai") written |

`CurveType.MonotoneX` is the [Unovis](https://unovis.dev/) API, so FUSE charts probably use Unovis; confirm after `add`.

## Principles

- A short summary at the top of each page (2–4 numbers), one main visual below, details for whoever scrolls.
- Few metrics, each with a written label; technical metrics only on "Como foi feito".
- Nothing depends on hover: [Tooltip](https://fuseui.overclk.tech/components/tooltip.md) and [Hover Card](https://fuseui.overclk.tech/components/hover-card.md) never hold the only copy of information.
- `astas-interface` is a reference, not a template: fewer metrics, more interaction.

## Brand

| Element | Where | File |
|---|---|---|
| PPGNano | Início, at the right of the name when the row has room (D90) | `web/public/brand/programs/ppgnano-{horizontal,vertical}-on-{light,dark}.svg` (path in `config/programs.yaml`) |
| UFN | Footer, opposite the credit (D86, D88) | `web/public/brand/ufn-on-{light,dark}.svg` |
| Overclock | Footer, after "Desenvolvido por" (D86) | `web/public/brand/overclock-{horizontal,vertical}-on-{light,dark}.svg` |
| ASTAS | Top: mark and name; on phones and favicon, the mark only | `web/public/brand/astas/astas-{icon,horizontal}-{solid,outline}-on-{light,dark}.svg`, a **placeholder** (D51) until a designer delivers the logo; replace files keeping the names |

- Originals: PPGNano all white (on dark), UFN blue `#1C4D87` (on light), Overclock mono black `#111111`. Derived files only swap colours (D48), as the [Overclock brand manual](https://marca.overclk.tech/) does with its black and white versions.
- The full logo never below 200 px wide; below that, the mark only (minimum 16 px).
- `alt="Programa de Pós-Graduação em Nanociências"`, `alt="Universidade Franciscana"`, `alt="Overclock"`; `alt=""` when the name is written next to it.
- Name: AI-Driven Scientific Trend Analysis System, explained on "Como foi feito".

## Navigation

| Section | Route | Question |
|---|---|---|
| **Início** | `/dashboard/{slug}` | What does the program produce and how did it change? |
| **Tópicos** | `/dashboard/{slug}/topicos` | What are the themes and how do they relate? |
| **Trabalhos** | `/dashboard/{slug}/trabalhos` | Where is work X or theme Y? |
| **Mundo** | `/dashboard/{slug}/mundo` | Where is the program in world literature? |
| (Como foi feito) | `/dashboard/{slug}/metodo` | How were the topics found and what are the limits? |

**Questionnaire invite, never interrupting:** "Avaliar os tópicos (5 min)" (i18n key `invite.full`; `invite.short` = "Avaliar" in the phone header) in the header and footer; a discreet card at the end of each topic page ("Este tópico (T03) é da sua área? Diga o que achou no questionário: escolha T03.") and at the end of search results ("Encontrou sua área? Avalie os tópicos no questionário."). No pop-ups, no blocking notices, no visit counting; opens the form in a new tab, announced with an icon and the hidden text "(abre em nova aba)"; hidden when the admin has no link (FR-D09).

## Pages

**Início**
- Program name as the `h1` on the left; the program's vertical mark on the right of the same row, in its own colours at 70% opacity, shown only when the row is at least 42 rem wide (D90); the UFN logo only in the footer (D86). A neutral notice only for programs not validated with their community (never PPGNano).
- Search with the hint "Digite uma palavra da sua área de pesquisa e veja em quais tópicos ela aparece" (FR-D06).
- 4 [Stat Cards](https://fuseui.overclk.tech/blocks/stat-card.md): works, dissertations/theses, first and last year, supervisors.
- Works per year with a type filter ([Tabs](https://fuseui.overclk.tech/components/tabs.md): all, master's, doctorate).
- Featured topics: 3–4 [Cards](https://fuseui.overclk.tech/components/card.md) with the code in large type, label, size and a Sparkline with values written.
- "O que mudou": topics that grew or shrank most by **share** of works in the first and last period (%), both values written; raw counts mislead because periods differ in size.
- SDGs of the program (Bar List).

**Tópicos**
- Search, as on Início.
- T01…Tn cards: code in large type, label, size, area, Sparkline with values, filter by area.
- Map of works coloured by large area; choosing a topic highlights its points and lists its works below. On phones the map is illustrative (244 points give no usable targets) and the list is the path; `aria-label` points to the list. On desktop a point opens the work if the Scatter Chart has a tap event.
- Topic × period matrix as a Table with written numbers; on phones one card per topic with a row of numbers.

**Tópico (`topicos/T03`)**
- Header: [Breadcrumb](https://fuseui.overclk.tech/components/breadcrumb.md), code, label, number of works, area, "gerado por IA" [Badge](https://fuseui.overclk.tech/components/badge.md).
- Body: main terms (Bar List); evolution (Line Chart with first and last values); "Do que tratam os trabalhos" (facets: material and application); the topic's SDGs (Bar List).
- "Este tópico no mundo": the OpenAlex path written as "Grande área › Campo › Subcampo › Tópico", with the English name smaller; world and Brazil trend against the local one; coverage notice.
- Works of the topic with [Pagination](https://fuseui.overclk.tech/components/pagination.md); up to 5 world articles; the questionnaire invite at the end.

**Trabalhos**
- Search ([Input](https://fuseui.overclk.tech/components/input.md) or [Command](https://fuseui.overclk.tech/components/command.md)) with the "topics where the term appears" summary.
- Filters ([Filter Bar](https://fuseui.overclk.tech/blocks/filter-bar.md); a Sheet on phones): year, type, topic, SDG.
- Result cards: title, author, year, main topic; [Empty State](https://fuseui.overclk.tech/components/empty-state.md) when none.

**Trabalho (`trabalhos/{id}`)**
- Title and type; **SDG tags right after the title** in a wrapping row: "ODS 13 · Clima" (Badge with the official colour as a dot, short name from `config/sdgs.yaml`, full name as visually hidden text, since `aria-label` on a plain span is not reliably read), and below them, small: "Marcados automaticamente por IA; pode haver erros. Como é feito →". No icons (FR-D11).
- Author, supervisor, co-supervisor when present, defence date ([Description List](https://fuseui.overclk.tech/components/description-list.md)); keywords as Badges; abstract in a [Collapsible](https://fuseui.overclk.tech/components/collapsible.md).
- Buttons "Abrir no TEDE" and "PDF" (the PDF link on TEDE; ASTAS does not serve files; under embargo, the TEDE page).
- Topics of this work: Badges with the code and "principal" or "secundário" (no decimals), and the small network (optional, see above).
- Up to 5 similar works; up to 5 world articles (computed at generation, no API call at visit time).

**Mundo** (title "O programa na literatura mundial")
- Program distribution by OpenAlex field and subfield (Bar List with numbers).
- Per topic: local trend against world and Brazil (cards with Sparkline and values).
- "Períodos com poucas publicações no mundo", always with the notice that it is an indication, not proof.

**Como foi feito**
- Meaning of the name; the SDGs ASTAS serves (9.5, 16.10, 4; `notes/sdg.md`); data sources; how topics were found, in plain language; 3–4 main metrics explained; limits; credits.
- Q&A in an [Accordion](https://fuseui.overclk.tech/components/accordion.md) or [FAQ Section](https://fuseui.overclk.tech/blocks/faq-section.md); logos in the page footer (D86).

## Admin (`/admin`)

Same FUSE base, for desktop use, Portuguese by default with English available. Each action button starts a job (FR-A13) with progress, log, time and cancel.

| Screen | Does | Requirements |
|---|---|---|
| Programas | Which to process and publish; OAI-PMH test; questionnaire link | FR-A02 |
| Coleta | **Atualizar** (incremental) or **Coletar tudo de novo**; new, changed, unchanged, deleted | FR-A03 |
| Limpeza e revisão | **Limpar de novo** reruns the rules and the MD5 sync; review queue (program × collection, duplicate researchers, PDF versions to check) | FR-A04, FR-A05, FR-A14, D58, D71 |
| Textos | Layered extraction and missing translations; works with omitted or out-of-range sections | FR-A05, D70 |
| Modelagem | Configure and run (model, input, K, seeds); compare runs by metrics; set the default | FR-A06, FR-A11, FR-A18 |
| Rótulos e facetas | Generate, review and edit PT/EN labels and facets | FR-A07 |
| OpenAlex e ODS | Classification, cross-tab, trends, related literature, SDGs | FR-A08–A10, FR-A17 |
| Relatórios | Report per run and per program, CSV and print to PDF | FR-A12 |
| Publicação | Publish, unpublish, roll back, freeze | FR-A15 |
| Questionário | Reads the Forms CSV, shows charts and the report, prints to PDF | FR-A16 |
| Jobs | Queue, history, logs | FR-A13 |

## Suggested FUSE components

Full list in [llms.txt](https://fuseui.overclk.tech/llms.txt) (checked 2026-11-30).

| Need | Components |
|---|---|
| Structure | App Shell, Sidebar, Navbar, [Page Header](https://fuseui.overclk.tech/blocks/page-header.md), [Section Header](https://fuseui.overclk.tech/blocks/section-header.md), Site Footer, [Container](https://fuseui.overclk.tech/components/container.md), Grid, [Separator](https://fuseui.overclk.tech/components/separator.md), [Scroll Area](https://fuseui.overclk.tech/components/scroll-area.md) |
| Numbers and charts | Stat Card, [Chart Card](https://fuseui.overclk.tech/blocks/chart-card.md), Bar Chart, Line Chart, Sparkline, Bar List, Scatter Chart, Tracker |
| Content | Card, Badge, Description List, Collapsible, Accordion, Breadcrumb, [Alert](https://fuseui.overclk.tech/components/alert.md) |
| Lists, search, filters | [Data Table](https://fuseui.overclk.tech/blocks/data-table.md), Table, Filter Bar, Pagination, Command, [Combobox](https://fuseui.overclk.tech/components/combobox.md), Tabs, [Select](https://fuseui.overclk.tech/components/select.md), [Toggle](https://fuseui.overclk.tech/components/toggle.md), [Button Group](https://fuseui.overclk.tech/components/button-group.md), Sheet |
| Admin | [Login](https://fuseui.overclk.tech/blocks/auth-login.md), [Auth Card](https://fuseui.overclk.tech/blocks/auth-card.md), [Settings Section](https://fuseui.overclk.tech/blocks/settings-section.md), [Form](https://fuseui.overclk.tech/components/form.md), [Stepper](https://fuseui.overclk.tech/components/stepper.md), [Progress](https://fuseui.overclk.tech/components/progress.md), [Activity Feed](https://fuseui.overclk.tech/blocks/activity-feed.md), [Toast](https://fuseui.overclk.tech/components/toast.md), [Alert Dialog](https://fuseui.overclk.tech/components/alert-dialog.md), [Switch](https://fuseui.overclk.tech/components/switch.md), [Status](https://fuseui.overclk.tech/components/status.md), [File Input](https://fuseui.overclk.tech/components/file-input.md) |
| States | [Skeleton](https://fuseui.overclk.tech/components/skeleton.md), [Spinner](https://fuseui.overclk.tech/components/spinner.md), Empty State, Error Page |

Out of scope: [Cookie Consent](https://fuseui.overclk.tech/components/cookie-consent.md) (no cookies on the public part).
