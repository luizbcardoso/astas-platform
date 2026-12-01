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
| E2-09 | FUSE, tema, i18n e layout base (`04_interface.md`) | capturas 360/768/1280 × claro/escuro × PT/EN |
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
| E4-01 | Docling na GPU no container do worker | `AcceleratorDevice.CUDA` ativo; páginas por segundo na A4000 |
| E4-02 | Amostra de cerca de 30 PDFs e referência | amostra aprovada |
| E4-03 | Docling contra o pymupdf4llm na amostra; os outros extratores só se o Docling falhar | tabela comparativa (`03_metodo.md`) |
| E4-04 | Confirmação do extrator e contagem de tokens por seção (tokenizador do Qwen3) | decisão com números; distribuição de tokens de 1/5 do trabalho |
| E4-05 | Extração do corpus inteiro | introdução e conclusão em pelo menos 238 de 244 |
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

### Etapa 7b. ODS (adicional, depois dos tópicos)

O modelo vem pronto do OpenAlex; o trabalho é validar (`notas/ods.md`, RF-A17).

| ID | Tarefa | Evidência |
|---|---|---|
| E7b-01 | V1: instalar o `openalex-sdgs` e reproduzir o benchmark do comitê | F1 0,702 reproduzido |
| E7b-02 | V2: rota local contra a API numa amostra da pegada; decisão sobre o `Venue` | concordância por objetivo |
| E7b-03 | V3: amostra estratificada dos 244 trabalhos julgada pela rubrica do OpenAlex por um LLM local e por duas pessoas, sem ver o score | precisão, revocação e F1 por objetivo; kappa; comparação com os números publicados |
| E7b-04 | V4: limiar da dashboard pela precisão por faixa de score | limiar com o motivo |
| E7b-05 | V5: ODS por tópico e período e comparação com o mundo e o Brasil | tabelas e figura |
| E7b-06 | V6: bloco F do questionário (depois da coleta) contra o V3 | precisão e revocação por objetivo nas duas fontes |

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

### Etapa 10. Dashboard

| ID | Tarefa | Evidência |
|---|---|---|
| E10-01 | Visão geral (RF-D02) | capturas |
| E10-02 | Tópicos e página do tópico (RF-D03/D04) | capturas |
| E10-03 | Mapa e matriz (RF-D05) | tocar num ponto abre o trabalho |
| E10-04 | Busca (RF-D06) | "fulereno" e "fullerene" dão o mesmo resultado |
| E10-05 | Trabalho, método e botão do questionário (RF-D07 a D09) | capturas |
| E10-06 | Selos de IA, paleta validada, animação, 240 px | capturas |
| E10-08 | ODS no trabalho, no tópico, no Início e no Mundo (RF-D11), com os ícones oficiais conferidos pelas diretrizes da ONU (`notas/ods.md`) | capturas; lista de conferência dos ícones |
| E10-07 | Carga | p95 < 1 s com 160 acessos |

### Etapa 11. Questionário

| ID | Tarefa | Evidência |
|---|---|---|
| E11-01 | Elaborar o questionário a partir de `03_metodo.md`, no formato do Google Forms, com o bloco F (ODS e OpenAlex de um trabalho) | questionário revisado |
| E11-02 | Painel qualitativo (RF-A16), que lê o CSV no formato que o Forms exporta | testes de cálculo com valores conhecidos |
| E11-02b | Dados fictícios no formato do Forms, gerados na hora para mostrar o painel no admin e depois apagados; nem os dados nem o gerador entram no git | painel revisado pelo Luiz |
| E11-02c | CSV real exportado do Forms importado e calculado na hora | resultado igual ao conferido à mão numa amostra |
| E11-03 | Piloto e ajustes | registro do piloto |
| E11-04 | Congelamento e links (depois do parecer) | `frozen_at` preenchido; códigos iguais no formulário e na dashboard |

### Etapa 12. Publicação do repositório

| ID | Tarefa | Evidência |
|---|---|---|
| E12-01 | README com tutorial do zero | seguido numa pasta limpa |
| E12-02 | CONTRIBUTING e licença | arquivos presentes |
| E12-03 | Implantação na VPS | URL pública |
