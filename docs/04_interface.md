# 04 Interface

Base: [Vue 3](https://vuejs.org/guide/introduction.html) com [Vue Router](https://router.vuejs.org/) e [FUSE UI](https://fuseui.overclk.tech/). O FUSE é recente, então o contexto dele vem da documentação para LLMs: [llms.txt](https://fuseui.overclk.tech/llms.txt) (em português: [pt/llms.txt](https://fuseui.overclk.tech/pt/llms.txt)). Cada página da documentação existe também em `.md`, por exemplo [button.md](https://fuseui.overclk.tech/components/button.md).

## Como o FUSE funciona

- **Instalação:** [guia oficial](https://fuseui.overclk.tech/getting-started/installation.md).
  - A CLI `npx @overclock/fuse-ui@0.8.0 init` (versão fixada) cria o `components.json`, os tokens (`globals.css`), o helper `cn()` e o alias `@`.
  - `add <componente>` copia o código para o projeto; `diff` mostra o que mudou na biblioteca.
  - O pacote do npm é só a CLI ([`@overclock/fuse-ui`](https://www.npmjs.com/package/@overclock/fuse-ui), 0.8.0, MIT, conferido em 2026-11-30). Não existe biblioteca compartilhada em tempo de execução.
- **Requisitos:**
  - Node 18 ou mais novo;
  - [Tailwind CSS v4](https://tailwindcss.com/docs/installation/using-vite) com o plugin `@tailwindcss/vite`;
  - primitivas do [Reka UI](https://reka-ui.com/).
- **Código-fonte:** o repositório da biblioteca é privado. O que cada componente usa por dentro, por exemplo a biblioteca dos gráficos, só se vê depois do `add`.

## Tema

- [Theming](https://fuseui.overclk.tech/getting-started/theming.md) por tokens CSS semânticos e [Dark mode](https://fuseui.overclk.tech/getting-started/dark-mode.md) com a classe `.dark` no `<html>`, controlada por `useColorMode`.
- O [Theme generator](https://fuseui.overclk.tech/theme-generator) confere o contraste nos dois modos.
- O padrão segue o aparelho, um botão troca, e a escolha fica no `localStorage`.
- **Cores por categoria, definidas à mão (D75):** cada categoria tem uma cor fixa, em `config/palette.yaml`, criado pelo agente no E2-09 e conferido pelo validador. A cor acompanha a categoria em todas as telas, e nunca a posição dela num ranking.
  - **Tópicos:** pela grande área (Domain do OpenAlex mais frequente no tópico, RF-D03), com 3 a 4 cores. O código (T01…) vai sempre escrito. Dez cores, uma por tópico, foram testadas na interface antiga e não se distinguiam.
  - **ODS:** a cor oficial de cada objetivo, como ponto ou borda da etiqueta, com o texto na cor normal (`notas/ods.md`). A cor é decorativa, porque o número vai sempre escrito.
- **Conferência das cores:**
  - a paleta é validada nos dois temas, quanto a contraste e daltonismo ([WCAG 2.2](https://www.w3.org/TR/WCAG22/));
  - o agente olha as capturas de cada tela e ajusta o que ficar confuso ou ilegível;
  - o Luiz aprova pelas capturas;
  - nenhuma categoria depende só da cor: há sempre o código, o número ou o nome ao lado.

## Idiomas

| Camada | Origem | Na tela |
|---|---|---|
| Interface (menus, botões) | `pt-BR.json` e `en.json` ([vue-i18n](https://vue-i18n.intlify.dev/)) | sem marca |
| Acervo (títulos, resumos, palavras-chave) | Original do TEDE. O que falta é traduzido por IA na geração, registrado em `Paper.provenance` | selo "tradução por IA" |
| Gerado (rótulos, facetas, texto do método) | Gerado nos dois idiomas e editável no admin | selo "gerado por IA" |

- Nada é traduzido no momento da visita.
- Troca por `?lang=en` ou pelo botão. O padrão é o idioma do navegador, e na dúvida PT.
- Datas e números são formatados pelo idioma com [`Intl`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl).
- O FUSE não tem sistema de idiomas próprio. O [Date Picker](https://fuseui.overclk.tech/components/date-picker.md) e o [Number Field](https://fuseui.overclk.tech/components/number-field.md) já formatam conforme o idioma.
- Os nomes de tópicos do OpenAlex existem só em inglês: aparecem como no original, com a tradução marcada, e com `lang="en"` no elemento ([WCAG 3.1.2](https://www.w3.org/WAI/WCAG22/Understanding/language-of-parts.html)). O mesmo vale para resumos e termos em inglês.
- O `<html lang>` acompanha o idioma escolhido.

## Layout

| Largura | Navegação | Conteúdo |
|---|---|---|
| < 768 px | Barra inferior fixa com as 4 seções ([Button](https://fuseui.overclk.tech/components/button.md) e ícones do FUSE). Topo: símbolo do ASTAS, nome do programa, botão "Avaliar os tópicos" e um botão "Mais" ([Sheet](https://fuseui.overclk.tech/components/sheet.md)) com idioma, tema e "Como foi feito" | Uma coluna, tabelas como lista de cartões. Os logos do programa e da UFN vão no Início e no rodapé |
| 768 a 1279 px | [Navbar](https://fuseui.overclk.tech/components/navbar.md) | Duas colunas |
| ≥ 1280 px | [App Shell](https://fuseui.overclk.tech/blocks/app-shell.md) e [Sidebar](https://fuseui.overclk.tech/components/sidebar.md) | [Grid](https://fuseui.overclk.tech/components/grid.md) |

- Celular primeiro, uma ideia por tela, valores escritos nos gráficos.
- Teste também a 240 px, que é o efeito da fonte grande do Android.
- Nenhum gráfico captura a rolagem da página.
- Alvos de toque de 44 × 44 px no celular ([WCAG 2.5.5](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html)), inclusive em Badges clicáveis, paginação, breadcrumb e etiquetas que filtram; conferir nas capturas de 360 e 240 px. No celular, o intervalo de anos usa dois Selects ("De" e "Até") no lugar do Slider.
- **Acessibilidade da navegação** ([WCAG 2.2](https://www.w3.org/TR/WCAG22/)):
  - a cada troca de rota, o `document.title` muda e o foco vai para o `<h1>`;
  - há um link "Pular para o conteúdo";
  - todo controle tem foco visível;
  - a barra inferior não cobre o elemento focado: o conteúdo tem margem igual à altura dela mais `env(safe-area-inset-bottom)`.
- **Estados vazios e de erro**, cada um com texto nos dois idiomas:
  - trabalho sem ODS: "Nenhum ODS marcado para este trabalho";
  - trabalho sem resumo: "Resumo não disponível no TEDE";
  - tópico sem literatura mundial: "Sem artigos do OpenAlex ligados a este tópico";
  - falha ao carregar: "Não foi possível carregar. Tentar de novo";
  - rota inexistente: [Error Page](https://fuseui.overclk.tech/blocks/error-page.md);
  - busca sem resultado: sugere sinônimo ou o termo em inglês, e lembra que "não encontrei" também é uma resposta.
- **Rede do trabalho:** [Cytoscape.js](https://js.cytoscape.org/) (3.35.0, MIT, sem dependências), só nesse bloco (D45, D54). Detalhe na seção "Rede do trabalho" abaixo.
- **Barra inferior do celular:** montada com Button do FUSE num contêiner fixo (D46).

## Bibliotecas fora do FUSE

**Regra (D54):**
- o FUSE vem primeiro;
- sem React e sem componentes imitados;
- o que o FUSE não tem vem de uma biblioteca consolidada, com licença aberta, mantida e com documentação oficial;
- cada caso fica registrado aqui e em `decisoes.md`.

| Necessidade | Biblioteca | Motivo |
|---|---|---|
| Rede do trabalho | [Cytoscape.js](https://js.cytoscape.org/) | Feita para grafos, toque unificado, sem dependências, MIT |
| 3D | nenhuma | O [three.js](https://threejs.org/) é a referência para 3D na web, mas aqui o 3D não acrescenta informação e piora o celular e a acessibilidade |

## Rede do trabalho

Uma rede pequena: o trabalho no centro e até 5 parecidos ao redor, com no máximo umas 15 ligações. É o caso simples do Cytoscape.js. As opções abaixo foram conferidas na [documentação](https://js.cytoscape.org/).

- **Layout:** `concentric`, com o trabalho no centro. As posições não mudam entre visitas.
- **Interação:**
  - `userZoomingEnabled: false`, `userPanningEnabled: false`, `boxSelectionEnabled: false` e `autoungrabify: true`, para a rede não capturar a rolagem nem ser arrastada sem querer no celular;
  - um toque num nó (`cy.on('tap', 'node', …)`) abre o trabalho.
- **Cores:** lidas dos tokens CSS do FUSE com `getComputedStyle` ao montar e de novo ao trocar o tema. O rótulo de cada nó vem dos dados (`'label': 'data(label)'`).
- **Componente:**
  - um componente Vue próprio, pequeno, sem pacote de terceiros que embrulhe o Cytoscape;
  - carregado só na página do trabalho (`import()` dinâmico), para não pesar nas outras.
- **Vale a pena?** O agente decide no protótipo (E2-13) se a rede mostra algo que a lista "Trabalhos parecidos" não mostra. Se não mostrar, a rede sai e a biblioteca não entra.
- **Por que Cytoscape.js:** é a biblioteca de redes mais usada no JavaScript ([artigo](https://doi.org/10.1093/bioinformatics/btv557); cerca de 27 milhões de downloads por semana no [npm](https://www.npmjs.com/package/cytoscape), em parte por ser usada pelo Mermaid). Ela desenha sozinha, sem código de desenho nosso. O [d3-force](https://d3js.org/d3-force) é menor, mas obriga a escrever o desenho; o vis-network e o Sigma.js têm tamanho parecido e menos uso.
- **Limite (limiar):**
  - a biblioteca pesa cerca de 139 KB comprimida ([Bundlephobia](https://bundlephobia.com/package/cytoscape@3.35.0)) e só carrega na página do trabalho;
  - essa página precisa ficar dentro das metas "boas" do [Core Web Vitals](https://web.dev/articles/vitals) no celular: maior conteúdo visível em até 2,5 s, resposta ao toque em até 200 ms e deslocamento da página até 0,1, medidos com o Lighthouse no modo celular;
  - o espaço da rede fica reservado, para a página não pular quando ela aparece.
- **Acessibilidade:** o canvas não é lido por leitor de tela. A lista "Trabalhos parecidos", logo abaixo, traz a mesma informação em texto, e o bloco tem um `aria-label` que aponta para ela.

## Animação

O FUSE tem um módulo de [Animation](https://fuseui.overclk.tech/animation.md) com 32 presets em utilitários do Tailwind. Só os presets usados entram no CSS.

| Recurso | Como | Uso no ASTAS |
|---|---|---|
| Entrada | `animate-fade`, `animate-slide-up`, `animate-zoom`, `animate-blur-up` e outros (18 no total) | Cartões e gráficos ao aparecer. O conteúdo nunca começa com `display: none`: só a opacidade e a posição animam, para leitor de tela, busca na página, impressão e capturas verem tudo |
| Revelação ao rolar | Diretiva `v-in-view` com o prefixo `in-view:` (`npx @overclock/fuse-ui@0.8.0 add in-view`). Toca uma vez; com `.repeat`, toca toda vez | Seções abaixo da dobra |
| Escalonamento | Não há utilitário próprio: cada item recebe um `motion-delay-{ms}` maior | Grade de cartões de tópicos, com atraso total abaixo de 300 ms. Sem animação no admin e na impressão |
| Tempo | `motion-duration-{ms}`, `motion-delay-{ms}`, `motion-ease-out`, `motion-ease-spring` | Padrão curto, entre 150 e 300 ms |
| Repetir ao filtrar | Trocar a `key` do elemento ou alternar a classe | Gráfico redesenhado ao mudar o filtro |
| Movimento reduzido | Com [`prefers-reduced-motion`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion), todo preset termina na hora e os loops param; o conteúdo continua aparecendo | Automático |
| Carregamento | [Skeleton](https://fuseui.overclk.tech/components/skeleton.md) e [Spinner](https://fuseui.overclk.tech/components/spinner.md), que também param com movimento reduzido | Antes dos dados |

**O que o FUSE não documenta:**
- **Contagem animada dos números:** o [Stat Card](https://fuseui.overclk.tech/blocks/stat-card.md) não tem. O número entra com `animate-slide-up` ou `animate-fade`, sem contar de 0 até o valor.
- **Animação interna dos gráficos:** nenhuma página de gráfico fala de animação ao montar nem ao trocar os dados. O movimento vem do preset aplicado ao [Chart Card](https://fuseui.overclk.tech/blocks/chart-card.md) e da troca de `key` ao filtrar. Se o gráfico instalado animar sozinho, isso fica registrado.

## Gráficos do FUSE: o que eles fazem e o que falta

Conferido nas páginas de cada gráfico em 2026-11-30.

| Gráfico | O que traz | Limite para o ASTAS | Saída |
|---|---|---|---|
| [Bar Chart](https://fuseui.overclk.tech/charts/bar-chart.md) | `data`, `x`, `series`, `stacked`, `valueFormat`, legenda; tabela oculta para leitor de tela | Os valores só aparecem no tooltip, ao passar o mouse | Totais escritos no Chart Card ou ao lado, com [Bar List](https://fuseui.overclk.tech/charts/bar-list.md) |
| [Line Chart](https://fuseui.overclk.tech/charts/line-chart.md) | `series`, `curveType` (padrão `CurveType.MonotoneX`), `area`, legenda; o tooltip segue o ponteiro | O mesmo: nada escrito sem passar o mouse | O valor inicial, o final e a variação escritos no cartão |
| [Scatter Chart](https://fuseui.overclk.tech/charts/scatter-chart.md) | `x`, `y`, `pointSize`, `color`, linha de tendência opcional | Não documenta evento de clique nem destaque de série, e o mapa precisa de "tocar no ponto abre o trabalho" | Conferir depois do `add`; se não houver evento, a lista de trabalhos ao lado faz a ligação |
| [Confusion Matrix](https://fuseui.overclk.tech/charts/confusion-matrix.md) | Matriz quadrada com um só vetor de `labels`; cada célula mostra o número escrito | Não serve para tópico × período nem para tópico × OpenAlex, que não são quadradas | [Table](https://fuseui.overclk.tech/components/table.md) com a intensidade por célula |
| [Sparkline](https://fuseui.overclk.tech/charts/sparkline.md), [Donut Chart](https://fuseui.overclk.tech/charts/donut-chart.md) (legenda e rótulo central), [Tracker](https://fuseui.overclk.tech/charts/tracker.md) | Como na documentação | — | Uso direto |

O `CurveType.MonotoneX` é a API do [Unovis](https://unovis.dev/), o que indica que os gráficos do FUSE usam o Unovis. Isso só se confirma depois do `add`.

## Princípios

- **TL;DR em cada página:** no topo, 2 a 4 números que importam. Abaixo, uma visualização principal. O detalhe fica para quem rolar ou tocar.
- **Interativo antes de textual:** cartões que abrem, filtros que redesenham os gráficos com animação, pontos que levam ao trabalho.
- **Poucas métricas e bem explicadas:** cada número tem um rótulo escrito. As métricas técnicas ficam só na página "Como foi feito".
- **Nada depende de passar o mouse:** os tooltips dos gráficos são um extra. O [Tooltip](https://fuseui.overclk.tech/components/tooltip.md) e o [Hover Card](https://fuseui.overclk.tech/components/hover-card.md) não levam informação que não esteja na tela.
- **A referência é o `astas-interface`, mas não é para copiar:** menos métricas, mais interação e animação.

## Marca

| Elemento | Onde aparece | Arquivo |
|---|---|---|
| Logo do PPGNano | Topo da dashboard do programa | `web/public/brand/programs/ppgnano-{horizontal,vertical}-on-{light,dark}.svg`; o caminho fica em `config/programs.yaml` (`logo.on_light`, `logo.on_dark`) |
| Logo da UFN | Topo ou rodapé, ao lado do logo do programa | `web/public/brand/ufn-on-{light,dark}.svg` |
| Logo da Overclock | Rodapé, junto ao crédito do FUSE UI | `web/public/brand/overclock-{horizontal,vertical}-on-{light,dark}.svg` |
| ASTAS | Topo: símbolo e nome; no celular e no favicon, só o símbolo | `web/public/brand/astas/astas-{icon,horizontal}-{solid,outline}-on-{light,dark}.svg`, um **marcador provisório** (D51) até o logo feito por um designer |

**Acessibilidade dos logos:** `alt="Programa de Pós-Graduação em Nanociências"`, `alt="Universidade Franciscana"` e `alt="Overclock"`; `alt=""` quando o nome já está escrito ao lado. O logo completo só aparece onde cabe com 200 px; no topo do celular vai só o símbolo do ASTAS.

**Arquivos:**
- **Originais** (recebidos em 2026-11-30):
  - `ppgnano-*-on-dark.svg`: o logo do PPGNano é todo branco, para fundo escuro;
  - `ufn-on-light.svg`: o logo da UFN é azul `#1C4D87` com azuis claros, para fundo claro;
  - `overclock-*-on-light.svg`: monocromático preto (`#111111`).
- **Derivados** (só troca de cor, sem mudar o desenho):
  - `ppgnano-*-on-light.svg`: branco trocado por `#1C4D87`;
  - `ufn-on-dark.svg`: `#1C4D87` trocado por branco, com os azuis claros mantidos;
  - `overclock-*-on-dark.svg`: `#111111` trocado por branco.
- **ASTAS (marcador provisório):**
  - o símbolo de rede, desenhado aqui, e o nome em texto, até a entrega do logo por um designer;
  - para trocar, basta substituir os arquivos com os mesmos nomes.
- **Nome:** AI-Driven Scientific Trend Analysis System. A página "Como foi feito" explica cada parte: IA que encontra os temas, produção científica do programa, tendência no tempo e no mundo, e sistema que gera e publica.
- **Uso:** o tema escolhe a versão.
- **Inversão de cor:** preto no fundo claro e branco no fundo escuro, como no [manual de marca da Overclock](https://marca.overclk.tech/), que tem versões monocromáticas preta (`#111111`) e branca. O mesmo vale para os outros logos.
- **Tamanho mínimo (manual da Overclock):** o logo completo nunca abaixo de 200 px de largura; abaixo disso, só o ícone, que tem mínimo de 16 px.
- **Horizontal ou vertical:** o horizontal vai no topo do computador; o vertical, ou só o emblema, no celular.

## Navegação

Quatro seções, iguais no celular e no computador:

| Seção | Rota | Pergunta que responde |
|---|---|---|
| **Início** | `/dashboard/{sigla}` | O que o programa produz e como mudou? |
| **Tópicos** | `/dashboard/{sigla}/topicos` | Quais são os temas e como se relacionam? |
| **Trabalhos** | `/dashboard/{sigla}/trabalhos` | Onde está o trabalho X ou o tema Y? |
| **Mundo** | `/dashboard/{sigla}/mundo` | Onde o programa está na literatura mundial? |
| (Como foi feito) | `/dashboard/{sigla}/metodo` | Como os tópicos foram encontrados e quais os limites? |

"Como foi feito" (`/dashboard/{sigla}/metodo`: método, limites e créditos) e "Avaliar os tópicos (5 min)" (o questionário, quando houver link) ficam no topo e no rodapé.

**Questionário sem interromper:**
- a pessoa encontra o convite no caminho natural de uso, sem janela que se abre sozinha, sem aviso que bloqueia a tela e sem contagem de visitas;
- além do topo e do rodapé, há um cartão discreto no fim de cada página de tópico ("Este tópico (T03) é da sua área? Diga o que achou no questionário: escolha T03.") e no fim dos resultados da busca ("Encontrou sua área? Avalie os tópicos no questionário.");
- o botão abre o formulário numa nova aba, e o texto vem dos arquivos de tradução;
- sem link no admin, nada disso aparece (RF-D09).

## Páginas

### Início
- **Topo:** logos do programa e da UFN e nome do programa. Nos programas ainda não validados com a comunidade (nunca no PPGNano), um aviso neutro ([Alert](https://fuseui.overclk.tech/components/alert.md)).
- **Busca** com a dica "Digite uma palavra da sua área de pesquisa e veja em quais tópicos ela aparece" (RF-D06).
- **4 cartões ([Stat Card](https://fuseui.overclk.tech/blocks/stat-card.md)) com entrada escalonada:** trabalhos, dissertações/teses, primeiro e último ano, orientadores.
- **Gráfico principal:** trabalhos por ano, com filtro por tipo ([Tabs](https://fuseui.overclk.tech/components/tabs.md): todos, mestrado, doutorado), redesenhado com animação.
- **Tópicos em destaque:** 3 a 4 cartões ([Card](https://fuseui.overclk.tech/components/card.md): código em destaque, rótulo, tamanho, Sparkline com o valor inicial e o final escritos). Tocar abre o tópico.
- **"O que mudou":** os tópicos que mais cresceram e os que mais caíram, pela **parte** dos trabalhos do período (%) no primeiro e no último período, com os dois valores escritos. Contagens brutas enganam, porque os períodos têm tamanhos diferentes.
- **ODS do programa:** um cartão com os principais objetivos (Bar List).

### Tópicos
- **Busca** no topo, como no Início.
- **Grade de cartões T01…Tn:** código em destaque, rótulo, tamanho, área e Sparkline com os valores escritos (ou "▲ cresce", "▼ cai"), com filtro por área ([Toggle](https://fuseui.overclk.tech/components/toggle.md) ou [Select](https://fuseui.overclk.tech/components/select.md)).
- **Mapa dos trabalhos:** dispersão 2D colorida por grande área. Escolher um tópico destaca os pontos dele e mostra a lista dos trabalhos logo abaixo. No celular, o mapa é só ilustração (244 pontos não dão alvos de toque) e a lista é o caminho; o mapa tem `aria-label` que aponta para a lista. Se o Scatter Chart tiver evento de toque, no computador o ponto abre o trabalho.
- **Matriz tópico × período:** Table com a intensidade e o número escrito. No celular, um cartão por tópico com os períodos numa linha de números.

### Tópico (`/topicos/T03`)
- **Cabeçalho:**
  - [Breadcrumb](https://fuseui.overclk.tech/components/breadcrumb.md);
  - código, rótulo, número de trabalhos e área;
  - selo "gerado por IA" ([Badge](https://fuseui.overclk.tech/components/badge.md)).
- **Corpo:**
  - termos principais (Bar List);
  - evolução no tempo (Line Chart, com os valores inicial e final escritos);
  - "Do que tratam os trabalhos" (as facetas: material e aplicação);
  - ODS dos trabalhos do tópico (Bar List).
- **Este tópico no mundo:**
  - caminho na classificação do OpenAlex, escrito como "Grande área › Campo › Subcampo › Tópico", com o nome original em inglês em letra menor;
  - tendência no mundo e no Brasil contra a local;
  - aviso de cobertura.
- **Trabalhos do tópico:** lista de cartões com [Pagination](https://fuseui.overclk.tech/components/pagination.md).
- **Na literatura mundial:** até 5 artigos (título, ano, link).
- **Convite ao questionário:** cartão discreto no fim da página, quando houver link.

### Trabalhos
- **Busca no topo** ([Input](https://fuseui.overclk.tech/components/input.md) ou [Command](https://fuseui.overclk.tech/components/command.md)), sem diferenciar acentos.
- **Filtros** ([Filter Bar](https://fuseui.overclk.tech/blocks/filter-bar.md)):
  - ano ([Slider](https://fuseui.overclk.tech/components/slider.md) de intervalo);
  - tipo;
  - tópico;
  - ODS.

  No celular, os filtros abrem num [Sheet](https://fuseui.overclk.tech/components/sheet.md).
- **Resultado em cartões:** título, autor, ano e tópico principal. Sem resultado, [Empty State](https://fuseui.overclk.tech/components/empty-state.md).

### Trabalho (`/trabalhos/{id}`)
- **Cabeçalho:**
  - título e tipo (Badge);
  - **ODS** logo depois do título, numa linha que quebra: etiquetas "ODS 13 · Clima" ([Badge](https://fuseui.overclk.tech/components/badge.md)), com o ponto na cor oficial, o nome curto de `config/sdgs.yaml` e o nome completo no `aria-label`. Abaixo, em letra pequena: "Marcados automaticamente por IA; pode haver erros. Como é feito →". Sem ícones (RF-D11, `notas/ods.md`);
  - autor e orientador, com o coorientador só quando houver, e data de defesa, numa [Description List](https://fuseui.overclk.tech/components/description-list.md).
- **Palavras-chave** em Badges.
- **Resumo** recolhido em [Collapsible](https://fuseui.overclk.tech/components/collapsible.md), com "ler mais".
- **Botões:** abrir no TEDE e PDF, ambos com link para o TEDE (o ASTAS não serve os PDFs). Em trabalho com a versão completa sob embargo, o botão de PDF leva à página do trabalho no TEDE.
- **Tópicos deste trabalho:** Badges com o código e "principal" ou "secundário" (sem decimais), e uma pequena rede com este trabalho no centro e os mais parecidos ao redor, coloridos pelo tópico (D45).
- **Trabalhos parecidos:** até 5 do programa.
- **Na literatura mundial:** até 5 artigos do OpenAlex (título, ano, link). São calculados na geração (RF-A09), e a página não chama a API.

### Mundo (título da página: "O programa na literatura mundial")
- **Distribuição do programa:** por campo e subcampo do OpenAlex (Bar List com os números escritos).
- **Por tópico:** tendência local contra a mundial e a brasileira, em cartões com Sparkline.
- **"Períodos com poucas publicações no mundo":** com o aviso de que é um indício e não uma prova.

### Como foi feito
- **Conteúdo:** o que significa o nome ASTAS, os ODS com que o ASTAS contribui (9.5, 16.10 e 4; `notas/ods.md`), de onde vêm os dados, como os tópicos foram encontrados (em linguagem simples), as 3 ou 4 métricas principais com explicação, os limites e os créditos.
- **Forma:** perguntas e respostas em [Accordion](https://fuseui.overclk.tech/components/accordion.md) ou [FAQ Section](https://fuseui.overclk.tech/blocks/faq-section.md), e os logos no rodapé com [Site Footer](https://fuseui.overclk.tech/blocks/site-footer.md).

## Admin (`/admin`)

A mesma base do FUSE, para uso no computador. Cada botão de ação dispara um job (RF-A13), que mostra o andamento, o log e o tempo e pode ser cancelado.

| Tela | O que faz | Requisitos |
|---|---|---|
| Programas | Escolhe quais processar e publicar; endereço do OAI-PMH com teste; link do questionário | RF-A02 |
| Coleta | **Atualizar** (incremental, `from=`) ou **Coletar tudo de novo**; novos, alterados e iguais | RF-A03 |
| Limpeza e revisão | **Limpar de novo** refaz as regras e confere os PDFs pelo MD5; fila de revisão (programa × coleção, pesquisadores duplicados, versões a conferir) | RF-A04, RF-A05, RF-A14, D58, D71 |
| Textos | Extração em camadas e tradução do que falta; trabalhos com seção omitida ou fora da faixa | RF-A05, D70 |
| Modelagem | Configura e roda uma execução (modelo, entrada, K, sementes); compara execuções pelas métricas e define a padrão | RF-A06, RF-A11 |
| Rótulos e facetas | Gera, revisa e edita os rótulos PT/EN e as facetas | RF-A07 |
| OpenAlex e ODS | Classificação, cruzamento, tendências, literatura relacionada e ODS | RF-A08 a A10, RF-A17 |
| Relatórios | Relatório por execução e por programa, exportável | RF-A12 |
| Publicação | Publicar, despublicar, voltar e congelar | RF-A15 |
| Questionário | Lê o CSV do Forms, mostra gráficos e o relatório e imprime em PDF (`questionario.md`) | RF-A16 |
| Jobs | Fila, histórico e logs | RF-A13 |

## Componentes FUSE por necessidade

Sugestão da pesquisa, não lista fechada: o agente instala o FUSE e escolhe os componentes na etapa E2-09, com o código deles à vista (D68).

Lista completa em [llms.txt](https://fuseui.overclk.tech/llms.txt) (conferida em 2026-11-30).

| Necessidade | Componentes |
|---|---|
| Estrutura | App Shell, Sidebar, Navbar, [Page Header](https://fuseui.overclk.tech/blocks/page-header.md), [Section Header](https://fuseui.overclk.tech/blocks/section-header.md), Site Footer, [Container](https://fuseui.overclk.tech/components/container.md), Grid, [Separator](https://fuseui.overclk.tech/components/separator.md), [Scroll Area](https://fuseui.overclk.tech/components/scroll-area.md) |
| Números e gráficos | Stat Card, Chart Card, Bar Chart, Line Chart, Sparkline, Donut Chart, Bar List, Scatter Chart, Tracker |
| Conteúdo | Card, Badge, Description List, Collapsible, Accordion, Breadcrumb, Alert |
| Listas, busca e filtros | [Data Table](https://fuseui.overclk.tech/blocks/data-table.md), Table, Filter Bar, Pagination, Command, [Combobox](https://fuseui.overclk.tech/components/combobox.md), Tabs, Select, Toggle, [Button Group](https://fuseui.overclk.tech/components/button-group.md), Slider, Sheet |
| Admin | [Login](https://fuseui.overclk.tech/blocks/auth-login.md), [Auth Card](https://fuseui.overclk.tech/blocks/auth-card.md), [Settings Section](https://fuseui.overclk.tech/blocks/settings-section.md), [Form](https://fuseui.overclk.tech/components/form.md), [Stepper](https://fuseui.overclk.tech/components/stepper.md), [Progress](https://fuseui.overclk.tech/components/progress.md), [Activity Feed](https://fuseui.overclk.tech/blocks/activity-feed.md), [Toast](https://fuseui.overclk.tech/components/toast.md), [Alert Dialog](https://fuseui.overclk.tech/components/alert-dialog.md), [Switch](https://fuseui.overclk.tech/components/switch.md), [Status](https://fuseui.overclk.tech/components/status.md), [File Input](https://fuseui.overclk.tech/components/file-input.md) (CSV do formulário no painel qualitativo) |
| Estados | Skeleton, Spinner, Empty State, [Error Page](https://fuseui.overclk.tech/blocks/error-page.md) |
| Movimento | Animation (presets e `v-in-view`) |

**Fora do escopo:**
- [Cookie Consent](https://fuseui.overclk.tech/components/cookie-consent.md): a parte pública não usa cookies.
- Hover Card e Tooltip como único lugar de uma informação: nada depende de passar o mouse.
