# 06 Backlog

## Fases

| Fase | O que acontece |
|---|---|
| **1. Exploração e refinamento (atual)** | Construir a plataforma e testar os métodos. Os tópicos podem mudar |
| 2. Piloto | A equipe da pesquisa usa a dashboard e o rascunho do formulário |
| 3. Congelamento | Depois do piloto e do parecer do CEP: formulário final e versão congelada (T01…Tn fixos) |
| 4. Coleta | Links enviados; a versão não muda até o fim |
| 5. Análise | Painel qualitativo, cruzamento com as métricas, escrita |

## Etapas e tarefas

O fluxo inteiro, com os portões entre as fases, está em `07_fluxo.md`.

Cada tarefa só fica pronta com a evidência indicada. Ao fim de cada etapa, um documento `docs/etapaN.md` registra versões, números, o que deu certo e o que falhou.

### Etapa 0 e 1. Planejamento: concluídas

Requisitos, arquitetura, método, interface, ambiente, decisões, referências e dados de partida em `data/seed/`.

### Etapa 2. Infraestrutura

| ID | Tarefa | Evidência |
|---|---|---|
| E2-01 | Estrutura `api/`, `worker/`, `web/`, `deploy/`, `tests/` e `.gitignore` | `git status` limpo |
| E2-02 | Compose: `db` (pgvector), `api`, `web`, `worker` (perfis `gpu` e `cpu`), healthchecks e `extra_hosts` | todos os serviços saudáveis; `nvidia-smi` no worker; o worker alcança o Ollama |
| E2-03 | Configuração validada a partir do `.env` | falta de variável gera erro legível |
| E2-04 | Migrações dos esquemas `work` e `pub` (`02_arquitetura.md`) | `upgrade` e `downgrade` sem erro; tabelas conferidas por teste |
| E2-05 | Função de log comum | teste |
| E2-06 | Fila de jobs no PostgreSQL, também pela linha de comando | dois workers não pegam o mesmo job; job de exemplo vai de queued a done |
| E2-07 | Configuração na primeira visita, login, sessão no banco e troca de senha (RF-A01, D55) | testes: configuração só sem usuário, senha errada, bloqueio após 10 erros, expiração, troca de senha, 401 sem sessão |
| E2-08 | Rotas públicas (RF-D01) | teste: lista, programa e 404 |
| E2-09 | O agente instala o FUSE e escolhe os componentes (D68); tema, i18n e layout base (`04_interface.md`) | capturas 360/768/1280 × claro/escuro × PT/EN |
| E2-10 | Teste automático de capturas (Playwright), com 240 px | reprova erro de console e transbordo horizontal |
| E2-11 | Validação dos diagramas Mermaid no projeto | sem erro |
| E2-13 | Protótipo navegável: as 4 seções e as páginas de tópico e trabalho (`04_interface.md`), com dados do Artigo 2 exportados uma vez para arquivos JSON em `data/fixtures/` | navegação revisada no celular e no computador; ajustes registrados antes da etapa 3 |
| E2-12 | CI: lint, testes, build e diagramas | workflow passando |

### Etapa 3. Dados

| ID | Tarefa | Evidência |
|---|---|---|
| E3-01 | Levantar as regras do `astas-minimal` e o que melhorar | resumo em `docs/` |
| E3-02 | Confirmar siglas, descrições e datas dos programas, e as áreas do edital, com fontes | `config/programs.yaml` com fontes |
| E3-03 | Coleta OAI-PMH completa e incremental (RF-A03) | 1116 registros = `completeListSize`; incremental logo depois sem novos |
| E3-04 | Conferência por coleção com a página web | diferenças explicadas |
| E3-05 | Limpeza com auditoria (RF-A04) | contagens do Artigo 1 ou diferença explicada |
| E3-06 | Pesquisadores: unificação e revisão | 1915 pessoas ou diferença explicada |
| E3-07 | Deduplicação | 31 pares (23 no PPGNano); igual de 0,80 a 0,97 |
| E3-08 | Ano pela capa e programa × coleção | 10 de 12 no PPGNano; divergências na revisão |
| E3-09 | Carga e arquivos em `media/`, conferidos pelo MD5 do TEDE (D58): falta baixa, diferente sobrescreve, igual mantém | 1085 trabalhos, 244 no PPGNano |
| E3-10 | Telas do admin: programas, coleta, revisão | teste de ponta a ponta |

### Etapa 4. Corpus

| ID | Tarefa | Evidência |
|---|---|---|
| E4-01 | Portar a escolha da versão (D71) para a carga, com o motivo no banco e os casos de conferência no admin | `versoes.md` reproduzido; 12 parciais marcadas |
| E4-02 | Portar a extração em camadas e o corte de seções (`guias/extracao_pdf/`), com testes nos casos do catálogo | testes por grupo do catálogo; 244 e 243 de 244 |
| E4-03 | Amostra de 30 trabalhos conferida a olho (começo e fim de cada seção), estratificada pelos grupos do catálogo | amostra aprovada |
| E4-04 | Tokens por seção com o tokenizador do Qwen3; confirmação de que o contexto cabe na estratégia S1 | distribuição de tokens |
| E4-05 | Extração do corpus inteiro; OCR (PaddleOCR-VL-1.6) só se alguma página de contexto pedir; Docling só para tabelas, se necessário | introdução e conclusão em pelo menos 242 de 244 |
| E4-06 | Tradução do que falta | contagem por campo; amostra lida |
| E4-07 | Embeddings no pgvector | teste de vizinhos de um trabalho conhecido |

### Etapa 5. Modelo

| ID | Tarefa | Evidência |
|---|---|---|
| E5-01 | Reproduzir o NMF K=10 do Artigo 2 | AMI ≈ 1 ou diferença explicada |
| E5-02 | Métricas com testes (RF-A11) | valores do Artigo 2 reproduzidos |
| E5-03 | Grade de candidatos | execuções gravadas |
| E5-04a | Configuração do LLM: C1, C2 e C3 na amostra de calibração | tabela com JSON válido, evidência, concordância, estabilidade e tempo |
| E5-04b | Estratégias de contexto S1 a S5 na mesma amostra | tabela com evidência, campos, concordância com S5, tempo e memória; RAG mantido ou retirado com o motivo |
| E5-04c | Perfil por LLM (entrada C) no corpus e comparação com as entradas A e B | tabela de métricas e AMI |
| E5-05 | Regra de escolha e checagens independentes | ranking documentado |
| E5-06 | Modelo padrão da fase 1 e configuração no admin | execução padrão reproduzível |

### Etapa 6. Rótulos e facetas

| ID | Tarefa | Evidência |
|---|---|---|
| E6-01 | Rótulos PT e EN, editáveis | rótulos revisados |
| E6-02 | Reatribuição pelos rótulos com 2 modelos | acurácia e kappa comparados ao Artigo 2 |
| E6-03 | Facetas com evidência e concordância | kappa; amostra de 30 conferida |

### Etapa 7. OpenAlex

| ID | Tarefa | Evidência |
|---|---|---|
| E7-01 | Taxonomia do OpenAlex carregada | contagens iguais às da API |
| E7-02 | Classificador local com a API como alternativa | concordância ≥ 95% com o Artigo 2 no tópico principal |
| E7-03 | Cruzamento nos 4 níveis | tabelas e figura |
| E7-04 | Séries anuais mundo e Brasil | 3 contagens conferidas à mão |
| E7-05 | Tendência e ausência com sensibilidade | nota atualizada |
| E7-06 | Fontes sobre a cobertura do OpenAlex | referências conferidas |
| E7-07 | ODS (RF-A17): instalar o `openalex-sdgs` e conferir os scores publicados (`--check`) | igual ao publicado |
| E7-08 | ODS dos 244 trabalhos em 3 execuções, com a média; consistência, disponibilidade e diversidade (`notas/ods.md`) | tabela das métricas |
| E7-09 | ODS: 30 trabalhos julgados por um LLM local com a rubrica do OpenAlex | precisão, revocação, F1 e kappa ao lado dos números publicados |

### Etapa 8. Literatura relacionada

| ID | Tarefa | Evidência |
|---|---|---|
| E8-01 | Fontes de boas práticas | referências conferidas |
| E8-02 | Candidatos em cache | contagem por tópico |
| E8-03 | Pontuação e motivo da escolha | teste com caso conhecido |
| E8-04 | Avaliação contra as linhas de base | precisão@10 |

### Etapa 9. Relatórios e publicação

| ID | Tarefa | Evidência |
|---|---|---|
| E9-01 | Relatório exportável (RF-A12) | relatório do PPGNano |
| E9-02 | Publicar, despublicar, voltar e congelar (RF-A15) | testes |
| E9-03 | Exportação para uma instância sem GPU | renderização igual |
| E9-04 | Implantação na VPS em astas.overclk.tech, substituindo o `astas-interface` (D08), **antes da coleta**; conferir que nem o servidor nem o túnel ou proxy guardam log de acesso | URL pública com capturas e carga; configuração de log registrada |

### Etapa 10. Dashboard

| ID | Tarefa | Evidência |
|---|---|---|
| E10-01 | Visão geral (RF-D02) | capturas |
| E10-02 | Tópicos e página do tópico (RF-D03/D04) | capturas |
| E10-03 | Mapa e matriz (RF-D05) | tocar num ponto abre o trabalho |
| E10-04 | Busca (RF-D06) | "fulereno" e "fullerene" dão o mesmo resultado |
| E10-05 | Trabalho, método e botão do questionário (RF-D07 a D09) | capturas |
| E10-06 | Selos de IA, paleta validada, animação, 240 px | capturas |
| E10-08 | ODS como etiquetas no trabalho, distribuição no tópico, cartão no Início e filtro na busca (RF-D11) | capturas, com o contraste das etiquetas conferido |
| E10-07 | Carga | p95 < 1 s com 160 acessos |

### Etapa 11. Questionário

| ID | Tarefa | Evidência |
|---|---|---|
| E11-01 | Montar no Google Forms o rascunho de `questionario.md` (uma pergunta de múltipla escolha por afirmação, com "Não sei avaliar"); teste do Luiz e do orientador e ajustes | questionário revisado; cerca de 5 minutos no teste |
| E11-02 | Painel qualitativo (RF-A16), que lê o CSV do Forms pelo livro de códigos `config/questionario.yaml` (D66): mediana, intervalo interquartil, parte de concordância, "Não sei" à parte e barras divergentes por item, tópico e perfil | testes de cálculo com valores conhecidos |
| E11-02b | Dados fictícios no formato do Forms, gerados na hora para mostrar o painel no admin e depois apagados; nem os dados nem o gerador entram no git | painel revisado pelo Luiz |
| E11-02c | CSV real exportado do Forms importado e calculado na hora | resultado igual ao conferido à mão numa amostra |
| E11-03 | Piloto e ajustes | registro do piloto |
| E11-04 | Congelamento e links (depois do parecer e do E9-04): versão congelada, `pg_dump` guardado com o manifesto, T01…Tn no formulário, TCLE aprovado, link no admin, resposta de teste lida e apagada | `frozen_at` preenchido; códigos iguais no formulário e na dashboard |

### Etapa 12. Publicação do repositório

| ID | Tarefa | Evidência |
|---|---|---|
| E12-01 | README com tutorial do zero | seguido numa pasta limpa |
| E12-02 | CONTRIBUTING e licença | arquivos presentes |
| E12-03 | Tutorial de implantação conferido contra a VPS em uso | tutorial seguido |
