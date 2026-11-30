# 09 Roteiro das conversas

Data: 2026-11-30. São 24 conversas, uma de cada vez, com o Luiz acompanhando. As tarefas e os critérios de pronto estão em `08_backlog.md`. Este roteiro diz **em que ordem**, **com que prompt** e **o que conferir**.

## Fluxo de toda conversa

1. Abra o VS Code em `/home/lb/astas-platform` e inicie uma conversa nova (ou use `/clear`).
2. Ajuste o esforço indicado na conversa: **médio** ou **alto**.
3. **Shift+Tab até o modo plano.**
4. Cole o prompt da conversa.
5. O Claude lê os docs e apresenta o plano. **Você lê, corrige e aprova.**
6. Ele implementa em passos pequenos, com um commit por passo, e roda os testes. Você acompanha (**Esc** interrompe; **Esc duas vezes** volta a um ponto anterior).
7. Quando ele disser que terminou o código, digite os comandos de revisão indicados na conversa (`/code-review high` e, quando indicado, `/simplify`). Mande corrigir só o que for real.
8. Confira a **checagem de saída** da conversa.
9. Se faltar algo, peça. Se estiver tudo certo, `/clear`.

**Checagem de saída comum a todas as conversas:**
- [ ] Ele mostrou a evidência de cada tarefa (testes, números, capturas), não só disse que fez.
- [ ] `git log` mostra commits pequenos, como Luiz, sem push.
- [ ] `docs/` foi atualizado com o que deu certo **e o que falhou**, e `02_etapas.md` foi marcado.
- [ ] Decisões novas estão em `03_decisoes.md`, e as fontes em `referencias.md`.
- [ ] `git status` está limpo.

**Se algo der errado:** peça "registre isso como pendência em `docs/pendencias.md` com o motivo" e siga para a próxima tarefa, ou pare a conversa. Não aceite teste "consertado" para passar sem explicação.

---

## Etapa 2. Infraestrutura

### S01: estrutura, Compose com GPU, configuração e migrações (médio)
```
Leia o CLAUDE.md e os docs que ele indica, principalmente docs/08_backlog.md e docs/04_modelagem.md (seção 3a).
Fase atual: exploração e refinamento.
Tarefas desta conversa: E2-01 a E2-04.
Confira na documentação oficial as versões atuais de FastAPI, SQLAlchemy, Alembic, pydantic-settings, Vue 3, Vite, PostgreSQL com pgvector e a imagem CUDA do worker, e cite as fontes.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: `docker compose ps` com tudo saudável; `nvidia-smi` dentro do worker; o worker alcança o Ollama; `alembic upgrade head` e `downgrade base` sem erro; decisão sobre como guardar os embeddings registrada.

### S02: log, fila de jobs, login e rotas (médio)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E2-05 a E2-08.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: um job de exemplo vai de queued a done, também pela linha de comando; a senha de exemplo obriga a troca; o login bloqueia depois de N tentativas; `/dashboard/xyz` dá 404.

### S03: interface base com FUSE, temas e idiomas (médio)
```
Leia o CLAUDE.md, docs/07_interface.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E2-09 e E2-10 (T-UI-01 a T-UI-04).
Use o FUSE UI pela CLI oficial e confira os componentes em https://fuseui.overclk.tech/llms.txt antes de usar. O que o FUSE não tiver não é imitado: registre a falta.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` e `/simplify`.
Checagem: capturas em 360, 768 e 1280 px, claro e escuro, PT e EN; `?lang=en` funciona; o teste de capturas reprova transbordo horizontal (peça para ver uma falha proposital).

### S04: diagramas, CI e documento da etapa 2 (médio)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E2-11 a E2-13.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` cobrindo todos os commits da etapa 2.
Checagem: todos os diagramas Mermaid validados (os errados foram corrigidos); o CI passa; `docs/10_etapa2_infra.md` está escrito. **Fim da etapa 2: revise antes de seguir.**

---

## Etapa 3. Dados

### S05: regras do Artigo 1 e dicionário dos programas (médio)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E3-01 e E3-02.
Use subagente Explore para ler /home/lb/astas-minimal (somente leitura) e resumir as regras de coleta, limpeza, nomes, deduplicação e datas, com o que pode melhorar.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Checagem: o resumo das regras foi lido e aprovado por você; `config/programs.yaml` tem fontes; as siglas foram confirmadas ou as divergências registradas.

### S06: coleta OAI-PMH e limpeza (alto)
```
Leia o CLAUDE.md, docs/08_backlog.md e docs/experimentos/E3-01_regras_minimal.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E3-03 a E3-05.
Adapte e melhore as regras do Artigo 1 (não é porte): cada melhoria é registrada com a versão antiga e o motivo.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: a coleta completa traz 1116 registros, igual ao `completeListSize`; a incremental logo depois traz 0 novos; as contagens por coleção batem com a web; a limpeza confere com a Tabela 1 do Artigo 1.

### S07: pesquisadores, deduplicação, datas e carga (alto)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E3-06 a E3-09.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` e `/simplify`.
Checagem: 1085 obras, 244 no PPGNano; 31 pares de duplicatas (23 no PPGNano), com a sensibilidade de 0,80 a 0,97 igual; 10 de 12 datas recuperadas; checksums dos PDFs conferidos.

### S08: telas de dados no admin e documento da etapa 3 (médio)
```
Leia o CLAUDE.md, docs/07_interface.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E3-10 e E3-11.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` cobrindo a etapa 3.
Checagem: você consegue disparar uma coleta pelo admin e ver o progresso; a fila de revisão funciona. **Fim da etapa 3.**

---

## Etapa 4. Corpus

### S09: pesquisa dos extratores e amostra (alto)
```
Leia o CLAUDE.md, docs/08_backlog.md e a etapa 4 de docs/02_etapas.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E4-01 e E4-02.
Use subagente para pesquisar as versões atuais, licenças, uso de GPU e instalação de pymupdf4llm, Docling, MinerU2.5-Pro, Marker, PaddleOCR-VL-1.6 e GLM-OCR, com links e DOIs.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Checagem: tabela dos extratores com fontes; amostra de cerca de 30 PDFs com o critério de escolha; você aprovou a amostra.

### S10: teste dos extratores e escolha (alto)
```
Leia o CLAUDE.md, docs/08_backlog.md e docs/experimentos/E4-01_extratores.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E4-03 e E4-04. Rode um extrator de cada vez na GPU.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Checagem: tabela com seções encontradas, similaridade com o arquivo TEXT, páginas por segundo e memória de GPU de cada extrator; a escolha é justificada com números bons e ruins. **Você decide junto.**

### S11: extração completa, traduções e embeddings (alto)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E4-05 a E4-08.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` e `/simplify`.
Checagem: introdução e conclusão em pelo menos 238 de 244 obras; 10 traduções lidas por você; embeddings no pgvector, com o teste de vizinhos de uma obra que você conhece. **Fim da etapa 4.**

---

## Etapa 5. Modelo

### S12: reprodução do Artigo 2 e métricas (alto)
```
Leia o CLAUDE.md, docs/05_verificacao.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E5-01 e E5-02.
Use subagente Explore para ler /home/lb/astas-topicmodel (somente leitura): model_runs.py, topic_words.py, preprocess.py e docs/05_evaluation.md, e resumir o que reaproveitar.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: o NMF K=10 reproduz o Artigo 2 (AMI ≈ 1, ou diferença explicada); as métricas têm testes e batem com os valores do artigo.

### S13: candidatos e modelagem com LLM no texto completo (alto)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E5-03 e E5-04.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Checagem: todas as execuções gravadas com tempo e GPU; os tópicos do texto completo comparados com os dos metadados originais.

### S14: escolha do modelo padrão e documento da etapa 5 (alto)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E5-05 a E5-07. A escolha é o padrão da fase 1, não é congelamento.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` e `/simplify` cobrindo a etapa 5.
Checagem: ranking e checagens independentes documentados; tudo que foi descartado está registrado. **Você decide junto. Fim da etapa 5.**

---

## Etapas 6 a 8. Rótulos, OpenAlex e literatura

### S15: rótulos e facetas (alto)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E6-01 a E6-04.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: você leu os rótulos; reatribuição e kappa comparados com o Artigo 2.

### S16: hierarquia do OpenAlex, classificador e cruzamento (alto)
```
Leia o CLAUDE.md, docs/04_modelagem.md (seção 8) e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E7-01 a E7-03.
Use subagente Explore para ler /home/lb/astas-topicmodel (somente leitura): notebooks 06a e 06b e docs/06_openalex.md.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Checagem: concordância de pelo menos 95% com as tags do Artigo 2; tabelas do cruzamento nos 4 níveis.

### S17: tendências, ausência e cobertura (alto)
```
Leia o CLAUDE.md, docs/notas/openalex_ausencia.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E7-04 a E7-07.
Use subagente para buscar estudos sobre a cobertura da OpenAlex por idioma e tipo de documento, com DOIs conferidos.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` cobrindo a etapa 7.
Checagem: 3 contagens conferidas à mão na API; nota de ausência com teste de sensibilidade.

### S18: literatura relacionada (alto)
```
Leia o CLAUDE.md, docs/05_verificacao.md (algoritmo RF-A09) e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E8-01 a E8-05.
Use subagente para pesquisar boas práticas de busca híbrida (BM25 com embeddings) e de avaliação com precisão@k, com fontes.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` e `/simplify`.
Checagem: precisão@10 comparada com as linhas de base; você leu uma amostra.

---

## Etapas 9 e 10. Publicação e dashboard

### S19: relatórios e publicação (médio)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E9-01 a E9-04.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: relatório do PPGNano exportado; publicar, despublicar, voltar e travar testados; uma instância sem GPU renderiza igual.

### S20: dashboard, parte 1 (médio)
```
Leia o CLAUDE.md, docs/07_interface.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E10-01 a E10-04.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high` e `/simplify`.
Checagem: capturas de todas as telas; "fulereno" e "fullerene" dão o mesmo resultado; tocar no mapa abre a obra.

### S21: dashboard, parte 2, e carga (médio)
```
Leia o CLAUDE.md, docs/07_interface.md e docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: E10-05 a E10-09.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: **`/code-review max`** (revisão completa antes do piloto; gasta mais limite).
Checagem: tudo de `07_interface.md` com evidência; p95 abaixo de 1 s com 160 acessos. **Pronto para o piloto.**

---

## Etapa 11. Questionário

### S22: rascunho do formulário e painel qualitativo (alto)
```
Leia o CLAUDE.md, docs/05_verificacao.md e docs/08_backlog.md.
Fase atual: exploração e refinamento, preparando o piloto.
Tarefas desta conversa: E11-01 e E11-02. As respostas nunca saem da instância local nem vão para APIs externas.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: rascunho do formulário revisado por você; painel testado com CSV sintético.

### Piloto (sem Claude)
Você e o orientador usam a dashboard e o rascunho do formulário. Anote tudo. O que precisar mudar volta para a conversa da etapa correspondente.

### S23: ajustes do piloto e congelamento (alto; só depois do parecer do CEP)
```
Leia o CLAUDE.md, docs/05_verificacao.md e docs/08_backlog.md.
Fase: passando de piloto para congelamento (fase 3). O CEP aprovou em <data>.
Ajustes do piloto: <lista>.
Tarefas desta conversa: E11-03 a E11-05.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Checagem: versão publicada travada; os códigos T01..Tn são iguais no formulário e na dashboard; o link do formulário está no admin. **Agora os links podem ser enviados.**

---

## Etapa 12. Repositório público

### S24: tutorial, contribuição e VPS (médio)
```
Leia o CLAUDE.md e docs/08_backlog.md.
Tarefas desta conversa: E12-01 a E12-03. A implantação na VPS é feita comigo, passo a passo; nada vai para a internet sem o meu ok.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
```
Revisão: `/code-review high`.
Checagem: o tutorial foi seguido do zero numa pasta limpa; a URL pública funciona.
