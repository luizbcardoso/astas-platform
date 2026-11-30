# 08 Backlog: tarefas, critérios de pronto e protocolo de trabalho

Data: 2026-11-30. Planejado pelo Luiz com o Claude antes do desenvolvimento.

Cada tarefa tem um ID fixo (E2-01, E3-04…), que aparece no commit e no `docs/NN_etapa.md` da etapa. **Uma tarefa só fica pronta com a evidência pedida.** "Funcionou" sem evidência não conta.

Fase atual: **exploração e refinamento** (D31). Os tópicos podem mudar e nada está congelado.

---

## Protocolo de cada conversa (o Claude Code segue sempre)

1. **Ler** o `CLAUDE.md` e os documentos que ele indica. Entender a tarefa e a evidência pedida.
2. **Planejar em modo plano** (Shift+Tab):
   - quais arquivos cria ou altera;
   - as versões das bibliotecas, conferidas na documentação oficial do dia;
   - como vai testar;
   - o que vai para `docs/`.

   Esperar o "ok" do Luiz.
3. **Implementar em passos pequenos.** Cada passo tem o seu commit (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`), como Luiz e sem push.
4. **Testar:**
   - testes automáticos das regras (pytest no backend, Vitest no frontend);
   - teste ponta a ponta quando houver tela (Playwright);
   - comandos reais (`docker compose ps`, contagens no banco).
5. **Mostrar a evidência** ao Luiz: saída dos testes, números, capturas.
6. **Documentar** em `docs/NN_etapa.md`:
   - data, máquina, versões;
   - o que foi feito e **o que falhou e por quê**;
   - os números;
   - as fontes novas em `referencias.md`;
   - as decisões em `03_decisoes.md`.

   Marcar o item em `02_etapas.md`.
7. **Revisar** no fim de cada grupo de tarefas com muito código: `/code-review` e `/simplify`, corrigindo o que for real.
8. **Parar** e esperar o Luiz antes da próxima etapa. Entre etapas, `/clear`.

**Quando usar subagentes** (eles começam do zero e gastam limite, então só com motivo):

| Situação | Subagente |
|---|---|
| Ler um repositório antigo e resumir as regras que serão adaptadas | `Explore` (só leitura) |
| Pesquisar versões atuais, boas práticas e estado da arte com fontes | `general-purpose`, com pedido de links e DOIs |
| Revisão independente de uma etapa grande | skill `/code-review` |
| Tarefas independentes em paralelo (ex.: escrever testes enquanto o código principal avança) | `general-purpose` com `isolation: worktree` |
| **Não usar** | jobs de GPU em paralelo (a A4000 é uma só) e decisões de método (ficam na conversa principal, com o Luiz) |

**Effort sugerido:**
- **médio:** etapas 2, 3, 9, 10 e 12;
- **alto:** etapas 4, 5, 7 e 8 (método, vira artigo) e 11.

---

## Etapa 2. Infraestrutura mínima

| ID | Tarefa | Pronto quando (evidência) |
|---|---|---|
| E2-01 | Estrutura do repositório: `api/` (FastAPI), `worker/` (Python 3.12, CUDA), `web/` (Vue 3 + Vite + TypeScript), `deploy/`, `tests/`, `media/` e `cache/` no `.gitignore` | `tree -L 2` e `git status` limpo |
| E2-02 | `compose.yaml` com `db` (imagem com pgvector), `api`, `web` e `worker` (perfil `gpu` com `gpus: all`; perfil `cpu` sem GPU), `extra_hosts: host.docker.internal:host-gateway` e healthchecks | `docker compose up -d` com tudo `healthy`; `nvidia-smi` dentro do worker; `curl` do worker ao Ollama |
| E2-03 | Configuração por `.env` com validação na subida (pydantic-settings). Sem `.env` válido, a subida falha com mensagem clara | teste: falta `POSTGRES_PASSWORD` → erro legível |
| E2-04 | Migrações (Alembic) dos esquemas `work` e `pub`, conforme `04_modelagem.md` §3a. Decidir como guardar embeddings de dimensões diferentes e registrar (D-nova) | `alembic upgrade head` e `downgrade base` sem erro; teste comparando as tabelas criadas com a lista do diagrama |
| E2-05 | Função de log (ação, métrica, tempo) compartilhada por API e worker (RNF12) | teste unitário e linha de log de exemplo |
| E2-06 | Fila de jobs no PostgreSQL (`FOR UPDATE SKIP LOCKED`), um por vez, com progresso, log, cancelamento e o mesmo job rodando pela CLI (`python -m worker run <kind>`) | teste: dois workers não pegam o mesmo job; job `noop` de exemplo indo de queued a done |
| E2-07 | Admin único a partir do `.env` (argon2), troca obrigatória de senha no primeiro login, sessão no banco com cookie `HttpOnly`/`Secure`/`SameSite=Strict`, limite de tentativas por IP | testes: login errado, bloqueio após N tentativas, senha de exemplo obriga a troca, rota `/admin/**` sem sessão leva ao login, API devolve 401 |
| E2-08 | Rotas públicas: `/dashboard`, `/dashboard/{sigla}` com 404 para sigla desconhecida ou sem versão publicada, e `/` levando para `/dashboard` | teste ponta a ponta das três rotas |
| E2-09 | T-UI-01 a T-UI-03 (`07_interface.md`): FUSE pela CLI, temas, i18n com `?lang=` e layout base para celular e computador | capturas 360/768/1280 × claro/escuro × PT/EN |
| E2-10 | T-UI-04: teste automático de capturas com Playwright (rotas × larguras + 240 px × temas × idiomas), reprovando erro de console e transbordo horizontal | relatório do teste passando |
| E2-11 | Validar os diagramas Mermaid de `docs/` com o mermaid-cli instalado no projeto (`web/`) | comando de validação sem erro; diagramas corrigidos se preciso |
| E2-12 | CI no GitHub Actions: lint (ruff, eslint), testes, build das imagens e validação dos diagramas | workflow passando localmente (`act` ou execução equivalente) |
| E2-13 | `docs/10_etapa2_infra.md` com versões, decisões e falhas | documento revisado pelo Luiz |

## Etapa 3. Programas, extração e carga

| ID | Tarefa | Pronto quando |
|---|---|---|
| E3-01 | `Explore` do `astas-minimal`: listar as regras de coleta, limpeza, nomes, deduplicação e datas, com o que pode melhorar | resumo em `docs/experimentos/E3-01_regras_minimal.md` |
| E3-02 | Coletor dos programas: confirma siglas, nomes, descrição, data de criação e site, guardando a fonte de cada um; confere as áreas do edital com o PDF | `config/programs.yaml` completo com fontes; diferenças registradas |
| E3-03 | Harvester OAI-PMH `xoai`, completo e incremental (`from=`), com cada página em cache para retomar | completo: 1116 registros = `completeListSize`; incremental logo depois: 0 novos |
| E3-04 | Conferência com as contagens da página web por coleção | tabela por coleção; diferença explicada item a item |
| E3-05 | Limpeza (nomes, idioma dos resumos, palavras-chave, URLs de arquivos), com cada correção no `audit_log` | contagens iguais às do Artigo 1 (Tabela 1), ou a diferença explicada |
| E3-06 | Pesquisadores: unificação em níveis e fila de revisão das fusões duvidosas (`review_item`) | 1915 pessoas (Artigo 1) ou diferença explicada; tela de revisão |
| E3-07 | Deduplicação (regras 1 e 2, limiares 0,90 e 0,80) e escolha do registro mantido | 31 pares, 23 no PPGNano; sensibilidade de 0,80 a 0,97 igual |
| E3-08 | Ano da defesa recuperado da capa e verificação de que o programa bate com a coleção | 10 de 12 no PPGNano; divergências em `review_item` |
| E3-09 | Carga em `work.paper` e tabelas ligadas, com os PDFs em `media/` a partir de `data/seed/`, checksums conferidos contra o TEDE | 1085 obras, 244 no PPGNano; checksums iguais ou divergência listada |
| E3-10 | Telas do admin: fonte, programas, coleta com progresso e revisão | capturas e teste ponta a ponta |
| E3-11 | `docs/11_etapa3_dados.md`, com cada melhoria em relação ao Artigo 1 | revisado |

## Etapa 4. Corpus e extração de PDF

| ID | Tarefa | Pronto quando |
|---|---|---|
| E4-01 | Pesquisa (subagente) das versões atuais de pymupdf4llm, Docling, MinerU2.5-Pro, Marker, PaddleOCR-VL-1.6 e GLM-OCR: licença, memória de GPU, instalação | tabela com fontes em `docs/experimentos/E4-01_extratores.md` |
| E4-02 | Amostra estratificada de cerca de 30 PDFs e a referência (arquivo TEXT do DSpace e leitura manual de 10) | lista e critérios registrados |
| E4-03 | Rodar cada extrator na amostra, um de cada vez na GPU | tabela: seções encontradas, similaridade com o TEXT, páginas/s, memória |
| E4-04 | Escolha e justificativa (D-nova) | decisão registrada, com os números bons e ruins |
| E4-05 | Extração do corpus inteiro: Markdown em `media/`, introdução, conclusão, corpo e trechos | introdução e conclusão em ≥ 238 de 244 obras (Artigo 2) ou diferença explicada |
| E4-06 | Tradução por LLM só do que falta, com origem e modelo (T-UI-05/06) | contagem por campo; amostra de 10 lida |
| E4-07 | Embeddings no pgvector: BGE-M3 dos resumos, dos trechos e combinado; SPECTER2 | contagens; teste de vizinhos de uma obra conhecida |
| E4-08 | `docs/12_etapa4_corpus.md` | revisado |

## Etapa 5. Modelo definitivo

| ID | Tarefa | Pronto quando |
|---|---|---|
| E5-01 | Reproduzir o NMF K=10 do Artigo 2 nos dados novos | AMI ≈ 1 com o `astas-topicmodel`, ou diferença explicada |
| E5-02 | Métricas (RF-A11) como funções testadas, globais e por tópico, gravadas em `metric` | testes com casos conhecidos; valores do Artigo 2 reproduzidos |
| E5-03 | Grade de candidatos: NMF, BERTopic k-means, vetores combinados, variante hierárquica | todas as execuções gravadas; tempo e GPU registrados |
| E5-04 | Resumo estruturado por LLM a partir do texto completo, como entrada nova; TopicGPT revisitado | comparação com os tópicos dos metadados originais (AMI e métricas) |
| E5-05 | Regra de escolha v2 e checagens independentes (texto completo, bootstrap, mesmas obras) | ranking e checagens em `docs/experimentos/` |
| E5-06 | Escolha do modelo padrão da fase 1 (não é congelamento) e tela de configuração no admin | decisão registrada; execução padrão reproduzível |
| E5-07 | `docs/13_etapa5_modelo.md`, com tudo que foi testado e descartado | revisado |

## Etapa 6. Rótulos e facetas

| ID | Tarefa | Pronto quando |
|---|---|---|
| E6-01 | Rótulos PT e EN por LLM local (até 15 títulos), editáveis | 10 rótulos lidos pelo Luiz |
| E6-02 | Reatribuição pelos rótulos com dois modelos (acurácia e kappa) | números comparados com o Artigo 2 |
| E6-03 | Facetas com evidência e concordância entre dois modelos | kappa por faceta; amostra de 30 conferida |
| E6-04 | Documento da etapa | revisado |

## Etapa 7. OpenAlex e tendências

| ID | Tarefa | Pronto quando |
|---|---|---|
| E7-01 | Hierarquia Domain/Field/Subfield/Topic carregada da OpenAlex | contagens iguais às da API |
| E7-02 | Classificador v2 local (8 bits) com a API como alternativa automática; top 3 com probabilidade | concordância ≥ 95% com as tags do Artigo 2 no tópico principal |
| E7-03 | Cruzamento nos 4 níveis, pegadas e AMI por nível | tabelas e figura |
| E7-04 | Séries anuais mundo e Brasil, com cache e uma chave só | contagens conferidas com 3 consultas manuais |
| E7-05 | Tendência por linha e análise de ausência com sensibilidade do limiar | figura e texto em `docs/notas/openalex_ausencia.md` |
| E7-06 | Fontes sobre a cobertura da OpenAlex por idioma e tipo de documento (subagente) | referências conferidas |
| E7-07 | Documento da etapa | revisado |

## Etapa 8. Literatura relacionada

| ID | Tarefa | Pronto quando |
|---|---|---|
| E8-01 | Pesquisa de boas práticas (busca híbrida, BM25 com embeddings, avaliação) com fontes | referências conferidas |
| E8-02 | Candidatos (pegada + busca textual) em cache, com resumos reconstruídos | contagem por tópico |
| E8-03 | Pontuação híbrida e explicação do motivo | teste com caso conhecido |
| E8-04 | Avaliação: precisão@10 contra as linhas de base (só texto, só semântica), com dois LLMs e uma amostra lida pelo Luiz | tabela comparativa |
| E8-05 | Documento da etapa, com o que não funcionou | revisado |

## Etapa 9. Relatórios e publicação

| ID | Tarefa | Pronto quando |
|---|---|---|
| E9-01 | Relatório por execução e por programa (RF-A12), com exportação em HTML, CSV, SVG e PNG | relatório do PPGNano gerado |
| E9-02 | Publicar, despublicar, voltar a uma versão anterior e travar (`locked`) | testes das quatro operações e da trava |
| E9-03 | Exportação do esquema `pub` e de `media/` e subida numa instância sem GPU | instância limpa renderiza igual (capturas) |
| E9-04 | Documento da etapa | revisado |

## Etapa 10. Dashboard pública

| ID | Tarefa | Pronto quando |
|---|---|---|
| E10-01 | Visão geral (RF-D02) | capturas e teste |
| E10-02 | Catálogo e página do tópico com "Local × Mundo" (RF-D03/D04) | capturas e teste |
| E10-03 | Mapa 2D e matriz ano × tópico (RF-D05) | capturas; toque abre a obra |
| E10-04 | Busca sem acento (RF-D06) | teste: "fulereno" e "fullerene" |
| E10-05 | Página do trabalho (RF-D07), com banca em texto e link para o TEDE | capturas |
| E10-06 | "Como foi feito" e botão do questionário (RF-D09/D10) | botão só aparece com o link |
| E10-07 | T-UI-08 a T-UI-12 | evidências de `07_interface.md` |
| E10-08 | Carga: 160 acessos, p95 < 1 s | relatório do teste |
| E10-09 | Documento da etapa | revisado |

## Etapa 11. Questionário e análise qualitativa

| ID | Tarefa | Pronto quando |
|---|---|---|
| E11-01 | Rascunho do formulário (blocos A a E, `05_verificacao.md`) a partir dos tópicos da fase 1 | rascunho revisado pelo Luiz |
| E11-02 | Painel RF-A16: importação do CSV (piloto ou coleta), estatísticas, gráficos e texto manual ou por LLM local | teste com CSV sintético; nada sai da instância local |
| E11-03 | Piloto (Luiz e orientador) e ajustes | registro do piloto |
| E11-04 | Congelamento (fase 3): versão publicada travada, formulário final, links | trava ativa; códigos T01..Tn iguais no formulário e na dashboard |
| E11-05 | Documento da etapa (e texto de emenda ao CEP, se a mudança for substancial) | revisado |

## Etapa 12. Repositório público

| ID | Tarefa | Pronto quando |
|---|---|---|
| E12-01 | README com tutorial do zero (clonar, `.env`, subir, gerar, publicar) testado numa máquina limpa | alguém segue o tutorial sem ajuda |
| E12-02 | CONTRIBUTING, modelos de issue e PR, licença escolhida pelo Luiz | arquivos presentes |
| E12-03 | Implantação na VPS (com o Luiz) | URL pública funcionando |

---

## Modelo de primeira mensagem para cada conversa

Os prompts prontos de cada conversa (S01 a S24) estão em `docs/09_roteiro_sessoes.md`.

Comece com o modo plano (Shift+Tab) e cole:

```
Leia o CLAUDE.md e os docs que ele indica, principalmente docs/08_backlog.md.
Fase atual: exploração e refinamento.
Tarefas desta conversa: <E2-01 a E2-04>.
Siga o protocolo do 08_backlog.md: plano primeiro (espere meu ok), passos pequenos com commit, testes, evidência, documentação, e pare ao final.
<Se a tarefa pedir: "Use subagente Explore para ler <repositório antigo>" ou "Use subagente para pesquisar <tema> com links e DOIs".>
```

**Comandos que o Luiz digita** (é o jeito garantido de acontecer):

| Quando | Comando |
|---|---|
| Código das tarefas terminado, antes do commit final | `/code-review high` (sem `--fix`, para ver os problemas primeiro) |
| Etapas com muito código (2, 3, 5, 10) | `/simplify` |
| Fim de etapa grande (antes do piloto) | `/code-review max` (gasta muito limite) |
| Fim da conversa | `/clear` |
