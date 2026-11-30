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
| < 768 px | Barra inferior fixa com as 4 seções (Button e ícones do FUSE) e topo enxuto | Uma coluna, tabelas como lista de cartões |
| 768 a 1279 px | Navbar | Duas colunas |
| ≥ 1280 px | App Shell e Sidebar | Grade |

- Celular primeiro, uma ideia por tela, valores escritos nos gráficos.
- Animações do FUSE com `prefers-reduced-motion` e Skeleton no carregamento.
- Teste também a 240 px, que é o efeito da fonte grande do Android.
- Nenhum gráfico captura a rolagem da página.
- Alvos de toque de 44 px.
- **Rede do trabalho:** biblioteca de grafo dedicada só a esse bloco, com as cores do tema do FUSE, sem zoom pela roda do mouse e sem depender de passar o mouse (D45).
- **Barra inferior do celular:** montada com Button do FUSE num contêiner fixo (D46).

## Princípios

- **TL;DR em cada página:** no topo, 2 a 4 números que importam. Abaixo, uma visualização principal. O detalhe fica para quem rolar ou tocar.
- **Interativo antes de textual:** cartões que abrem, filtros que redesenham os gráficos com animação, pontos que levam ao trabalho.
- **Poucas métricas e bem explicadas:** cada número tem um rótulo escrito. As métricas técnicas ficam só na página "Como foi feito".
- **A referência é o `astas-interface`, mas não é para copiar:** menos métricas, mais interação e animação.

## Marca

| Elemento | Onde aparece | Arquivo |
|---|---|---|
| Logo do programa (PPGNano; um por programa) | Topo da dashboard do programa | `web/public/brand/programs/{sigla}.svg`, com o caminho em `config/programs.yaml` (`logo`) |
| Logo da UFN | Topo ou rodapé, ao lado do logo do programa | `web/public/brand/ufn.svg` |
| Logo da Overclock | Rodapé, junto ao crédito do FUSE UI | `web/public/brand/overclock.svg` |
| ASTAS | Topo, como marca textual (nome em tipografia do tema) | sem logo por enquanto; trocar quando houver |

Os SVGs são usados como recebidos, com versão clara e escura quando existir.

## Navegação

Quatro seções, iguais no celular e no computador:

| Seção | Rota | Pergunta que responde |
|---|---|---|
| **Início** | `/dashboard/{sigla}` | O que o programa produz e como mudou? |
| **Tópicos** | `/dashboard/{sigla}/topicos` | Quais são os temas e como se relacionam? |
| **Trabalhos** | `/dashboard/{sigla}/trabalhos` | Onde está o trabalho X ou o tema Y? |
| **Mundo** | `/dashboard/{sigla}/mundo` | Onde o programa está na literatura mundial? |

"Como foi feito" (método, limites e créditos) e "Avaliar o sistema" (o questionário, quando houver link) ficam no topo e no rodapé.

## Páginas

### Início
- **Topo:** logos do programa e da UFN, nome do programa e aviso de "não validado" quando for o caso.
- **4 cartões com números animados:** trabalhos, dissertações/teses, primeiro e último ano, orientadores.
- **Gráfico principal:** trabalhos por ano, com filtro animado por tipo (Tabs: todos, mestrado, doutorado).
- **Tópicos em destaque:** 3 a 4 cartões (código, rótulo, tamanho, sparkline). Tocar abre o tópico.
- **"O que mudou":** um cartão com os tópicos que mais cresceram e os que mais caíram entre o primeiro e o último período.

### Tópicos
- **Grade de cartões T01…Tn:** rótulo, tamanho, área e sparkline, com filtro por área.
- **Mapa dos trabalhos:** dispersão 2D colorida por tópico. Tocar num ponto abre o trabalho, e escolher um tópico destaca os pontos dele.
- **Matriz tópico × período:** a intensidade mostra o número de trabalhos.

### Tópico (`/topicos/T03`)
- **Cabeçalho:** código, rótulo, número de trabalhos, área e selo "gerado por IA".
- **Corpo:**
  - termos principais (Bar List);
  - evolução no tempo (linha);
  - facetas mais comuns (nanossistema, aplicação).
- **Local × Mundo:**
  - caminho na taxonomia do OpenAlex (Domain › Field › Subfield › Topic);
  - tendência no mundo e no Brasil contra a local;
  - aviso de cobertura.
- **Trabalhos do tópico:** lista de cartões.
- **Na literatura mundial:** até 5 artigos (título, ano, link).

### Trabalhos
- **Busca no topo**, sem diferenciar acentos, com filtros por ano, tipo e tópico.
- **Resultado em cartões:** título, autor, ano e tópico principal.

### Trabalho (`/trabalhos/{handle}`)
- **Cabeçalho:**
  - título e tipo (badge);
  - autor e orientador, com o coorientador só quando houver;
  - data de defesa.
- **Palavras-chave** em badges.
- **Resumo** recolhido, com "ler mais".
- **Botões:** abrir no TEDE e PDF.
- **Tópicos deste trabalho:** badges com o peso e uma pequena rede com este trabalho no centro e os mais parecidos ao redor, coloridos pelo tópico.
- **Trabalhos parecidos:** até 5 do programa.
- **Na literatura mundial:** até 5 artigos do OpenAlex (título, ano, link). São calculados na geração (RF-A09), e a página não chama a API.

### Mundo
- **Distribuição do programa:** por Field e Subfield do OpenAlex (Donut e Bar List).
- **Por tópico:** tendência local contra a mundial e a brasileira, em cartões com sparkline.
- **"Poucos registros no mundo":** períodos de ausência, com o aviso de que é um indício e não uma prova.

### Como foi feito
- **Conteúdo:** de onde vêm os dados, como os tópicos foram encontrados (em linguagem simples), as 3 ou 4 métricas principais com explicação, os limites e os créditos.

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
