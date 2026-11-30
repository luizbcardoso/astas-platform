# 07 Interface: tema, idiomas e celular

Data: 2026-11-30. Detalha RF-D11, RNF06, RNF07 e RNF10. As versões das bibliotecas são conferidas na documentação oficial quando a tarefa for feita. As lições da primeira interface estão em `astas-interface/docs/08_interface.md`.

## 1. Tema claro e escuro

- Usa o **Theming** do FUSE (tokens semânticos de cor, raio e tipografia) e o **Dark mode** (classe `.dark` no `<html>`, controlada por `useColorMode`).
- O tema padrão segue o aparelho (`prefers-color-scheme`). Um botão no topo troca o tema, e a escolha fica no `localStorage` do navegador. Não há cookie, e a escolha não sai do aparelho (RNF08).
- O painel admin usa o mesmo esquema.
- Os gráficos do FUSE herdam os tokens. A paleta das áreas e dos tópicos é conferida nos dois temas, para contraste e para quem não distingue cores, antes de ser fixada.

## 2. Idiomas: três camadas de texto

| Camada | Exemplo | De onde vem o PT e o EN | Marca na tela |
|---|---|---|---|
| **Textos da interface** | menus, botões, títulos, avisos | Arquivos `pt-BR.json` e `en.json`, escritos à mão. Nenhum texto fica fixo no código (RNF10) | nenhuma |
| **Conteúdo do acervo** | títulos, resumos, palavras-chave | O original do TEDE quando existe. Quando falta (todos os títulos existem só em PT, e algumas palavras-chave EN faltam), a tradução é feita por LLM **na geração**, guardada com a origem (`autor` ou `ia`) e o modelo, e revisável no admin | selo "tradução por IA" e link para o original |
| **Conteúdo gerado** | rótulos dos tópicos, facetas, descrições, página "Como foi feito" | Gerado nos dois idiomas na mesma etapa (RF-A07) e editável no admin. Os nomes dos tópicos do OpenAlex existem só em inglês: aparecem como estão, com a tradução PT marcada como IA | selo "gerado por IA" nos rótulos |

- Nada é traduzido na hora em que o visitante abre a página. A dashboard só lê a versão publicada (RNF03).
- **Troca de idioma:**
  - parâmetro na URL (`/dashboard/ppgnano?lang=en`), para que o link enviado já abra no idioma certo;
  - botão no topo;
  - sem parâmetro, vale o idioma do navegador, e na dúvida o PT;
  - a escolha fica no `localStorage`.
- Biblioteca: `vue-i18n` (versão a conferir na etapa 2). O FUSE não tem um componente de idioma, então o seletor é um `Select` ou `Dropdown Menu` do próprio FUSE.
- Datas e números são formatados pelo idioma (`Intl`): vírgula decimal em PT, ponto em EN.

## 3. Celular e computador: simples e dinâmico

**Princípios:**
- Desenho primeiro para o celular, depois o computador. O participante pode abrir o link do formulário no telefone.
- Uma ideia por tela, textos curtos e números escritos (sem depender de passar o mouse).
- Movimento discreto: presets de entrada e revelação ao rolar do **Animation** do FUSE, que respeitam `prefers-reduced-motion`. Skeleton enquanto carrega.

| Largura | Navegação | Conteúdo |
|---|---|---|
| até 767 px (celular) | Navbar compacta com o menu num **Sheet** (gaveta). O FUSE não tem barra inferior, então ela não é imitada (RNF06) | uma coluna; cartões empilhados; tabelas viram lista de cartões; gráficos na largura toda, com os valores escritos |
| 768 a 1279 px (tablet) | Navbar | duas colunas onde couber |
| 1280 px ou mais (computador) | **App Shell** com **Sidebar** | grade de cartões; mapa 2D e matriz com mais espaço |

**Lições da primeira interface que já valem como regra:**
- Testar também com a fonte grande do Android, que reduz a largura efetiva para 180 a 240 px. Nada pode transbordar para o lado.
- A rolagem da página nunca pode ser capturada por um gráfico: nada de zoom pela roda do mouse; o zoom, quando existir, fica em botões.
- Rótulos curtos no menu do celular e quebra de linha em textos longos.
- Alvos de toque grandes, com o mínimo do WCAG 2.2 (critério 2.5.8, 24 px) e 44 px como alvo de projeto.

## 4. Tarefas

Cada tarefa vira um item da etapa indicada e é dada como feita só com a evidência.

| ID | Tarefa | Etapa | Evidência |
|---|---|---|---|
| T-UI-01 | Instalar o FUSE pela CLI (`init`) no `web/`, com Theming e Dark mode | 2 | página de teste nos dois temas |
| T-UI-02 | `vue-i18n` com `pt-BR.json` e `en.json`, troca por `?lang=` e pelo botão, idioma do navegador como padrão, `localStorage` | 2 | mesma tela em PT e EN, link com `?lang=en` |
| T-UI-03 | Layout base: Navbar com Sheet no celular, App Shell com Sidebar no computador, Site Footer com os créditos | 2 | capturas em 360, 768 e 1280 px |
| T-UI-04 | Teste automático de capturas (Playwright): todas as rotas × 3 larguras × 2 temas × 2 idiomas, mais 240 px, com erro de console e transbordo horizontal reprovando | 2 | relatório do teste |
| T-UI-05 | Campos bilíngues no banco (`*_pt`, `*_en`, `*_source`, `*_model`) para títulos, palavras-chave, rótulos e facetas | 3 e 6 | migração e auditoria |
| T-UI-06 | Tradução por LLM, na geração, só do que falta, com cache versionado e revisão no admin | 4 | contagem de traduzidos por campo |
| T-UI-07 | Rótulos e facetas gerados nos dois idiomas, editáveis | 6 | tela de revisão no admin |
| T-UI-08 | Selos "tradução por IA" e "gerado por IA" e link para o original | 10 | captura |
| T-UI-09 | Paleta das áreas e dos tópicos validada nos dois temas (contraste e daltonismo) | 10 | resultado do validador de paleta |
| T-UI-10 | Animações do FUSE nos cartões e gráficos, com Skeleton no carregamento e teste com `prefers-reduced-motion` | 10 | vídeo ou capturas |
| T-UI-11 | Teste com a fonte grande do Android e alvos de toque ≥ 44 px | 10 | capturas a 240 px |
| T-UI-12 | Formatação de datas e números por idioma (`Intl`) | 10 | captura PT e EN |
