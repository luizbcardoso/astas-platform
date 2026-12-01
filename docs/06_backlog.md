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
| E2-04 | Migrações dos esquemas `work` e `pub` (`02_arquitetura.md`), com as extensões `vector` e `unaccent` na primeira | `upgrade` e `downgrade` sem erro; tabelas conferidas por teste |
| E2-05 | Função de log comum (JSON por linha) | teste |
| E2-06 | Fila de jobs no PostgreSQL (`SKIP LOCKED`, sinal de vida, cancelamento), também pela linha de comando (RF-A13) | dois workers não pegam o mesmo job; job parado volta para a fila; job de exemplo vai de queued a done |
| E2-07 | Configuração na primeira visita com `ADMIN_SETUP_TOKEN`, login, sessão no banco e troca de senha (RF-A01, D55) | testes: configuração só sem usuário e com o código certo, senha curta recusada, senha errada, bloqueio após 10 erros, expiração, troca de senha, 401 sem sessão |
| E2-08 | Rotas públicas (RF-D01) | teste: lista, programa e 404 |
| E2-09 | O agente instala o FUSE e escolhe os componentes (D68); tema, `config/palette.yaml` validado, i18n e layout base com a acessibilidade da navegação (`04_interface.md`) | capturas do E2-10 sem erro, aprovadas pelo Luiz |
| E2-10 | Teste automático de capturas (Playwright), com 240 px | reprova erro de console e transbordo horizontal |
| E2-11 | Validação dos diagramas Mermaid no projeto | sem erro |
| E2-13 | Protótipo navegável: as 4 seções e as páginas de tópico e trabalho (`04_interface.md`), com dados do Artigo 2 exportados uma vez para arquivos JSON em `data/fixtures/` | navegação revisada no celular e no computador; ajustes registrados antes da etapa 3 |
| E2-12 | CI local (`make ci`: lint, testes, build e diagramas) e workflow do GitHub equivalente, para quando houver push | `make ci` passando |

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
| E3-10 | Telas do admin: Programas, Coleta, Limpeza e revisão (`04_interface.md`, Admin) | teste de ponta a ponta |

### Etapa 4. Corpus

| ID | Tarefa | Evidência |
|---|---|---|
| E4-01 | Portar a escolha da versão (D71) para a carga, com o motivo no banco e os casos de conferência no admin | `versoes.md` reproduzido; 12 parciais marcadas |
| E4-02 | Portar a extração em camadas e o corte de seções (`guias/extracao_pdf/`), com testes nos casos do catálogo | testes por grupo do catálogo; 244 e 243 de 244 |
| E4-03 | Amostra de 30 trabalhos conferida a olho (começo e fim de cada seção), estratificada pelos grupos do catálogo | amostra aprovada |
| E4-04 | Tokens por seção com o tokenizador do Qwen3; confirmação de que o contexto cabe na estratégia S1 | distribuição de tokens |
| E4-05 | Extração do corpus inteiro; OCR (PaddleOCR-VL-1.6) só se alguma página de contexto pedir; Docling só para tabelas, se necessário | introdução e conclusão em pelo menos 242 de 244 |
| E4-06 | Tradução do que falta, **depois** da calibração do LLM (E5-04a) | contagem por campo; 20 traduções lidas pelo Luiz |
| E4-07 | Embeddings no pgvector | teste de vizinhos de um trabalho conhecido |
| E4-08 | Tela Textos no admin | teste de ponta a ponta |

### Etapa 5. Modelo

| ID | Tarefa | Evidência |
|---|---|---|
| E5-01 | Reproduzir o NMF K=10 do Artigo 2 | AMI ≥ 0,95 contra as atribuições do Artigo 2, ou diferença explicada |
| E5-02 | Métricas com testes (RF-A11) | valores do Artigo 2 reproduzidos |
| E5-03 | Grade de candidatos | execuções gravadas |
| E5-04a | Configuração do LLM: C1, C2 e C3 na amostra de calibração | tabela com JSON válido, evidência, concordância, estabilidade e tempo |
| E5-04b | Estratégias de contexto S1 a S5 na mesma amostra | tabela com evidência, campos, concordância com S5, tempo e memória; RAG mantido ou retirado com o motivo |
| E5-04c | Perfil por LLM (entrada C) no corpus e comparação com as entradas A e B | tabela de métricas e AMI |
| E5-05 | Regra de escolha e checagens independentes | ranking documentado |
| E5-06 | Modelo padrão da fase 1 e configuração no admin | execução padrão reproduzível |
| E5-07 | Telas Modelagem e Rótulos no admin; parecidos e projeção 2D por execução (RF-A18) | teste de ponta a ponta |

### Etapa 6. Rótulos e facetas

| ID | Tarefa | Evidência |
|---|---|---|
| E6-01 | Rótulos PT e EN, editáveis, com os códigos em ordem de tamanho | rótulos aprovados pelo Luiz, registro em `etapa6.md` |
| E6-02 | Reatribuição pelos rótulos com 2 modelos | acurácia e kappa comparados ao Artigo 2 |
| E6-03 | Facetas com evidência e concordância | kappa; amostra de 30 conferida |

### Etapa 7. OpenAlex

| ID | Tarefa | Evidência |
|---|---|---|
| E7-01 | Taxonomia do OpenAlex carregada | contagens iguais às da API |
| E7-02 | Classificador local com a API como alternativa | concordância ≥ 95% com o Artigo 2 no tópico principal |
| E7-03 | Cruzamento nos 4 níveis | tabelas e figura |
| E7-04 | Séries anuais mundo e Brasil | 3 contagens conferidas à mão |
| E7-05 | Tendência e ausência com sensibilidade | `notas/openalex_ausencia.md` com os números da execução |
| E7-06 | Fontes sobre a cobertura do OpenAlex | referências conferidas |
| E7-07 | ODS (RF-A17): instalar o `openalex-sdgs` e conferir os scores publicados (`--check`) | igual ao publicado |
| E7-08 | ODS dos 244 trabalhos em 3 execuções, com a média; consistência, disponibilidade e diversidade (`notas/ods.md`) | tabela das métricas |
| E7-09 | ODS: 30 trabalhos julgados por um LLM local com a rubrica do OpenAlex | precisão, revocação, F1 e kappa ao lado dos números publicados |
| E7-10 | Tela OpenAlex e ODS no admin | teste de ponta a ponta |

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
| E9-02 | Publicar, despublicar, voltar e congelar (RF-A15), com `pub.active_snapshot` | testes, inclusive o bloqueio de edição na versão congelada |
| E9-03 | Telas Relatórios, Publicação e Jobs no admin | teste de ponta a ponta |

### Etapa 10. Dashboard

| ID | Tarefa | Evidência |
|---|---|---|
| E10-01 | Início (RF-D02) | capturas do E2-10 aprovadas pelo Luiz |
| E10-02 | Tópicos e página do tópico (RF-D03/D04), com o convite ao questionário | capturas do E2-10 aprovadas pelo Luiz |
| E10-03 | Mapa e matriz (RF-D05) | escolher um tópico destaca os pontos e lista os trabalhos; cartões no celular |
| E10-04 | Busca em Início, Tópicos e Trabalhos, com o resumo por tópico (RF-D06) | "nanopartícula" e "nanoparticula" dão o mesmo resultado; termo em inglês acha pelo `title_en` e pelo `abstract_en`; frase com palavras vazias acha resultados parciais |
| E10-05 | Trabalho, Como foi feito e convites ao questionário (RF-D07 a D09) | capturas do E2-10 aprovadas pelo Luiz |
| E10-09 | Mundo (RF-A10 na tela) | capturas; aviso de cobertura visível |
| E10-06 | Selos de IA, paleta validada, animação, 240 px | capturas |
| E10-08 | ODS como etiquetas no trabalho, distribuição no tópico, cartão no Início e filtro na busca (RF-D11) | capturas, com o contraste das etiquetas conferido |
| E10-07 | Carga com o k6 na máquina local | p95 < 1 s com 160 acessos |

### Etapa 11. Questionário

| ID | Tarefa | Evidência |
|---|---|---|
| E11-01 | (Luiz) Montar no Google Forms o rascunho de `questionario.md` (uma pergunta de múltipla escolha por afirmação, com "Não sei avaliar") | formulário montado e bloqueado |
| E11-02 | Página do questionário no admin (RF-A16, `questionario.md`): leitura do CSV pelo livro de códigos, gráficos, relatório e impressão em PDF | testes com CSV de valores conhecidos |
| E11-03 | Teste: o Luiz e o orientador respondem; o agente junta respostas aleatórias num arquivo temporário fora do repositório, gera o relatório e apaga o arquivo (D60) | PDF do relatório revisado pelo Luiz |
| E11-04 | Ajustes das perguntas e da página com o retorno do teste | `questionario.md` e `config/questionario.yaml` atualizados |
| E11-05 | Depois do parecer: versão congelada, T01…Tn no formulário, TCLE aprovado, link no admin | `frozen_at` preenchido; códigos iguais no formulário e na dashboard |
| E11-06 | CSV real exportado ao fim da coleta e lido na página | resultado igual ao conferido à mão numa amostra |

### Etapa 12. Publicação do repositório

| ID | Tarefa | Evidência |
|---|---|---|
| E12-01 | README com tutorial do zero | seguido numa pasta limpa |
| E12-02 | CONTRIBUTING e licença | arquivos presentes |
