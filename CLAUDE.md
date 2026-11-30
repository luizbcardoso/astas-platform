# CLAUDE.md, instruções para o Claude Code no astas-platform

Versão final do ASTAS (dissertação de Luiz Batista Cardoso, PPGNano, UFN): painel administrativo que gera, a partir dos pipelines, as dashboards públicas dos cinco programas da UFN.

Antes de qualquer código, leia nesta ordem: `docs/00_visao.md`, `docs/01_requisitos.md`, `docs/02_etapas.md` (execute na ordem, uma etapa por vez, e espere a revisão do Luiz), `docs/03_decisoes.md`, `docs/04_modelagem.md`, `docs/05_verificacao.md`, `docs/07_interface.md`, **`docs/08_backlog.md` (tarefas, critérios de pronto e protocolo de cada conversa)**, `docs/09_roteiro_sessoes.md` (ordem das conversas) e o plano aprovado `docs/plano_aprovado_2026-11-29.md`. Toda fonte usada entra em `docs/referencias.md`, conferida.

## Repositórios de origem (somente leitura)

`/home/lb/astas-minimal`, `/home/lb/astas-topicmodel` e `/home/lb/astas-interface`. Nunca altere esses repositórios. Abra qualquer DuckDB deles com `read_only=True`; aqui não se usa DuckDB, o banco é só o PostgreSQL. O código é portado para cá, não importado de lá.

## Regras

- A dashboard pública só lê a versão publicada. Nenhum modelo, embedding ou LLM roda enquanto ela está no ar.
- A parte pública não tem login, cookies nem log de acesso. Só o painel tem login.
- O NMF K=10 sobre os resumos em inglês é a referência do PPGNano e precisa reproduzir o Artigo 2.
- Use os componentes e tokens do FUSE UI como vêm da biblioteca, sem workarounds. Confira a documentação em https://fuseui.overclk.tech/llms.txt antes de usar um componente.
- Confira versões de bibliotecas e nomes de funções na documentação oficial atual. Não invente nomes.
- Segredos só no `.env`. Nunca escreva uma chave em arquivo versionado, log ou documentação.

## Código

- Simples, legível e de fácil manutenção. Sem comentários óbvios, sem lambdas rebuscadas.
- Código e identificadores em inglês (`Program`, `Paper`, `Researcher`). Documentação em português.
- Toda ação relevante usa a função de log (ação, métrica e tempo).
- Textos da interface só nos arquivos de tradução (PT e EN), curtos e diretos.
- Se trocar uma solução por outra melhor, registre a antiga e o motivo em `docs/03_decisoes.md`.

## Verificação

- Cada tela em 360, 768 e 1280 px, temas claro e escuro, PT e EN, comparando as capturas de celular e computador. Nada depende de passar o mouse.
- Atualize `docs/02_etapas.md` ao concluir cada item.

## Git

Um commit por mudança (`feat:`, `fix:`, `docs:`, `refactor:`), com o Luiz como autor. Não faça push.

## Protocolo

Siga o protocolo de `docs/08_backlog.md`:
- plano em modo plano e espera do "ok";
- passos pequenos, cada um com commit;
- testes e evidência;
- documentação de acertos **e falhas**;
- parada ao fim da etapa.

Uma tarefa sem a evidência pedida não está pronta.
