# 04 Interface

## Tema

- Theming e Dark mode do FUSE (classe `.dark`, `useColorMode`).
- O padrão segue o aparelho, um botão troca, e a escolha fica no `localStorage`.
- A paleta de tópicos e áreas é validada nos dois temas, quanto a contraste e daltonismo.

## Idiomas

| Camada | Origem | Na tela |
|---|---|---|
| Interface (menus, botões) | `pt-BR.json` e `en.json` (vue-i18n) | sem marca |
| Acervo (títulos, resumos, palavras-chave) | Original do TEDE. O que falta é traduzido por IA na geração, registrado em `Paper.provenance` | selo "tradução por IA" |
| Gerado (rótulos, facetas, texto do método) | Gerado nos dois idiomas e editável no admin | selo "gerado por IA" |

- Nada é traduzido no momento da visita.
- Troca por `?lang=en` ou pelo botão. O padrão é o idioma do navegador, e na dúvida PT.
- Datas e números são formatados pelo idioma (`Intl`).
- Os nomes de tópicos do OpenAlex existem só em inglês: aparecem como no original, com a tradução marcada.

## Layout

| Largura | Navegação | Conteúdo |
|---|---|---|
| < 768 px | Navbar e menu em Sheet | Uma coluna, tabelas como lista de cartões |
| 768 a 1279 px | Navbar | Duas colunas |
| ≥ 1280 px | App Shell e Sidebar | Grade |

- Celular primeiro, uma ideia por tela, valores escritos nos gráficos.
- Animações do FUSE com `prefers-reduced-motion` e Skeleton no carregamento.
- Teste também a 240 px, que é o efeito da fonte grande do Android.
- Nenhum gráfico captura a rolagem da página.
- Alvos de toque de 44 px.
- O FUSE não tem barra de navegação inferior nem grafo de rede: nenhum dos dois é imitado.

## Componentes FUSE por necessidade

| Necessidade | Componentes |
|---|---|
| Estrutura | App Shell, Sidebar, Navbar, Page Header, Site Footer |
| Números e gráficos | Stat Card, Chart Card, Bar Chart, Line Chart, Sparkline, Donut Chart, Bar List, Scatter Chart, Tracker |
| Matrizes | Confusion Matrix. Se não servir para matriz não quadrada, Table |
| Listas e busca | Data Table, Filter Bar, Pagination, Command, Combobox, Tabs, Select |
| Admin | Login, Stepper, Progress, Activity Feed, Toast, Alert Dialog, Form, Switch, Status |
| Estados | Skeleton, Spinner, Empty State, Error Page |

Fonte: https://fuseui.overclk.tech/llms.txt (conferido em 2026-11-29).
