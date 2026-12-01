# CLAUDE.md

Contexto do ASTAS Platform. Leia nesta ordem: `README.md`, `docs/01_requisitos.md`, `docs/02_arquitetura.md`, `docs/03_metodo.md`, `docs/04_interface.md`, `docs/06_backlog.md`, `docs/07_fluxo.md`, `docs/decisoes.md` e `docs/pendencias.md`. Ao conferir um item de `pendencias.md`, registre o resultado e tire o item da lista.

## Fase atual

**Exploração e refinamento.** Os modelos e os tópicos podem mudar e nada está congelado. As fases estão em `docs/06_backlog.md`.

## Repositórios anteriores (somente leitura)

`/home/lb/astas-minimal`, `/home/lb/astas-topicmodel` e `/home/lb/astas-interface`. Nunca altere esses repositórios. O código deles é a base, e aqui ele é adaptado e melhorado, com cada melhoria registrada em `docs/decisoes.md`. O NMF K=10 do Artigo 2 é a linha de base e precisa ser reproduzido.

## Regras

- A dashboard só lê a versão publicada. Nenhum modelo, embedding ou LLM roda em tempo de visita.
- A parte pública não tem login, cookies de rastreamento nem log de acesso.
- As respostas do questionário existem só na instância local. Nunca vão para a versão publicada nem para APIs externas.
- O único banco é o PostgreSQL (com pgvector). Não usar DuckDB.
- Use os componentes do FUSE UI como vêm da biblioteca, conferidos em https://fuseui.overclk.tech/llms.txt. Sem React. O que ela não tiver não se imita: compõe-se com os componentes dela ou usa-se uma biblioteca consolidada do mercado, como o Cytoscape.js para a rede (D54). Registre cada caso.
- Confira versões e APIs na documentação oficial antes de usar. Não invente funções, componentes nem referências.
- Toda afirmação técnica em `docs/` leva o link da fonte (documentação oficial, artigo ou guia). As versões conferidas ficam em `docs/referencias.md`.
- Segredos só no `.env`.
- Dados fictícios (por exemplo, respostas de teste do questionário) e o código que os gera não entram no git: são criados fora do repositório ou em `data/`, usados para mostrar e apagados depois.

## Código

- Simples, legível e de fácil manutenção. Sem comentários óbvios.
- Identificadores em inglês. Documentação em português, direta.
- Log de cada ação relevante (ação, métrica, tempo).
- Textos da interface só nos arquivos de tradução.

## Forma de trabalho

- Planeje antes de implementar e espere a aprovação do plano.
- Trabalhe em passos pequenos, com um commit por passo (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`), sem push.
- Uma tarefa só está pronta com a evidência do critério de pronto (`docs/06_backlog.md`): testes, números ou capturas.
- Registre no `docs/` o que funcionou **e o que falhou**, com versões e números. Decisões vão para `docs/decisoes.md` e fontes conferidas para `docs/referencias.md`.
- Telas conferidas em 360, 768 e 1280 px, nos temas claro e escuro e em PT e EN. Nada depende de passar o mouse.
