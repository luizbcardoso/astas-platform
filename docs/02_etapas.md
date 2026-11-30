# 02 Etapas

Versão 2, de 2026-11-29, que segue o plano aprovado (`docs/plano_aprovado_2026-11-29.md`).

As etapas são feitas na ordem, uma de cada vez, e o Luiz revisa cada uma antes da seguinte. Cada etapa fecha com:
- um commit;
- um `docs/NN_etapa.md` com data, versões, máquina, decisões, falhas e soluções;
- uma entrada em `docs/03_decisoes.md`;
- as fontes novas em `docs/referencias.md`.

Os experimentos, bons e ruins, ficam em `docs/experimentos/`.

## Fases do projeto (leia antes de qualquer etapa)

| Fase | Situação | O que acontece |
|---|---|---|
| **1. Exploração e refinamento** | **atual** | Construir a plataforma e explorar os métodos (extração, modelos de tópicos, OpenAlex, literatura relacionada). O modelo e os tópicos **podem mudar** a cada execução: nada está congelado e nenhum questionário está aberto |
| 2. Piloto | depois que o modelo estiver bom | O Luiz e o orientador usam a dashboard e um rascunho do formulário. Os ajustes voltam para a fase 1, se for preciso |
| 3. Congelamento | depois do piloto e do parecer do CEP | Criar o formulário final, publicar a versão com os códigos T01..Tn fixos e travá-la (RF-A15) |
| 4. Coleta | depois do congelamento | Enviar os links. A versão publicada não muda até o fim da coleta |
| 5. Análise | depois da coleta | Painel qualitativo (RF-A16), cruzamento com as métricas, escrita |

Os tópicos que a modelagem encontrar na fase 1 são a base do questionário, mas só viram o questionário na fase 3.

As tarefas detalhadas de cada etapa, com o critério de pronto, estão em `docs/08_backlog.md`.

**Caminho crítico para a coleta:** etapas 2, 3, 4, 5, 6, 7, 9 e 10.

## Etapa 0. Fundação
- [x] Visão, requisitos v1, plano, decisões, nota sobre ausência no OpenAlex, `.env.example` e dicionário dos programas (rascunho).

## Etapa 1. Requisitos e modelagem
- [x] 1.1 Requisitos v2 nas duas visões (`docs/01_requisitos.md`).
- [x] 1.2 Diagramas: casos de uso, domínio, banco, atividade, sequência, implantação, estudo do modelo, ponte com a OpenAlex e questionário (`docs/04_modelagem.md`).
- [x] 1.3 Método das duas frentes de verificação e algoritmo da literatura relacionada (`docs/05_verificacao.md`).
- [x] 1.4 Lista de referências com a situação de cada uma (`docs/referencias.md`).

## Etapa 2. Infraestrutura mínima
- [x] Docker Engine 29.10.1 e Compose v5.8.1 instalados no WSL (2026-11-29).
- [x] NVIDIA Container Toolkit 1.20.2: GPU visível no container e Ollama alcançável pelo host (2026-11-30, `docs/06_infra_gpu.md`).
- [ ] Compose com PostgreSQL, API (FastAPI), web (Vue 3 com FUSE UI pela CLI) e worker com perfil GPU.
- [ ] Migrações dos esquemas `work` e `pub`, fila de jobs, login do administrador em `/admin` e comando que cria o primeiro usuário.
- [ ] Interface base: T-UI-01 a T-UI-04 (`docs/07_interface.md`).
- [ ] CI com lint, testes e build.

## Etapa 3. Programas, extração e carga (RF-A02 a A04, A14)
- [ ] Coletor das páginas da UFN e do TEDE: dicionário dos 5 programas e lista de áreas de formação do edital do PPGNano.
- [ ] Adaptação do pipeline do `astas-minimal` (não é um porte: o que der para melhorar é melhorado e registrado em `docs/03_decisoes.md`), com coleta completa e incremental. Os metadados brutos são coletados de novo a cada teste.
- [ ] Conferência dos totais: 1085 obras no geral e 244 no PPGNano.

## Etapa 4. Corpus (RF-A05)
- [x] Cópia de semente feita em 2026-11-30, em `data/seed/` (fora do git): 282 PDFs com `pdf_sha256.txt`, os 244 Markdown do Artigo 2 como linha de base de comparação e `pdf_downloads.csv`.
- [ ] Dados estáticos: os PDFs não mudam depois do depósito. Os 282 PDFs já baixados (`astas-topicmodel/data/pdf`, 960 MB) entram como cache de desenvolvimento, com checksum conferido contra o TEDE; o download pelo sistema continua obrigatório para quem clona.
- [ ] Banco de teste de extração: amostra estratificada de cerca de 30 PDFs (lote migrado de 2018, depósitos recentes, com e sem páginas de assinatura, teses longas com artigos anexados e algum escaneado, se houver).
- [ ] Candidatos:
  - pymupdf4llm 2.1, a linha de base do Artigo 2;
  - Docling, de pipeline;
  - MinerU 2.5, de pipeline e com VLM;
  - Marker;
  - um VLM de OCR pequeno que caiba na A4000 (PaddleOCR-VL-1.6 com 0,9B, MinerU2.5-Pro com 1,2B ou GLM-OCR com 0,9B, os primeiros do OmniDocBench v1.6; o DeepSeek-OCR saiu por ter nota bem menor).
- [ ] Métricas:
  - parte das obras em que introdução e conclusão são encontradas (o Artigo 2 chegou a 238 de 244);
  - similaridade com o arquivo TEXT que o próprio DSpace extrai;
  - páginas por segundo e memória de GPU;
  - leitura manual de 10 documentos.
- [ ] Ver a licença de cada ferramenta: a do Marker tem limite de receita para uso gratuito.
- [ ] Escolher a ferramenta, extrair introdução, conclusão e corpo e traduzir o inglês que falta.
- [ ] Gerar os embeddings em cache: BGE-M3 dos resumos e dos trechos do texto completo, e SPECTER2.
- [ ] RAG não entra na extração. Serve para recuperar trechos e responder perguntas sobre os textos. Aqui pode ajudar nas etapas 5 e 6, dando trechos do texto completo ao LLM que resume ou rotula, e isso é testado lá.

## Etapa 5. Modelo definitivo (RF-A06, A11)
- [ ] Reproduzir o NMF K=10 do Artigo 2.
- [ ] Testar os candidatos: BERTopic k-means, vetores combinados de resumo e texto completo, e variante hierárquica.
- [ ] Modelagem assistida por LLM com o texto completo:
  - entrada nova: um resumo estruturado (objetivo, nanossistema, método, aplicação, resultado) escrito pelo Qwen3 local a partir das seções extraídas;
  - TopicGPT revisitado com essa entrada;
  - os tópicos resultantes comparados com os que vêm dos metadados originais (resumos e palavras-chave do autor), pelas mesmas métricas e pela AMI.

  O Artigo 2 já testou TopicGPT, rótulos, validação e facetas só com título e resumo; o texto completo ficou como trabalho futuro.
- [ ] Aplicar a regra v2, as checagens independentes e congelar o modelo.

## Etapa 6. Rótulos e facetas (RF-A07)

## Etapa 7. OpenAlex e tendências (RF-A08, A10)

## Etapa 8. Literatura relacionada (RF-A09)

## Etapa 9. Relatórios e publicação (RF-A12, A15)

## Etapa 10. Dashboard pública (RF-D01 a D11)
- [ ] Telas e T-UI-08 a T-UI-12 (`docs/07_interface.md`).

## Etapa 11. Questionário v2
- [ ] Formulário.
- [ ] Painel de análise qualitativa no admin (RF-A16), com gráficos e texto manual ou por LLM local.
- [ ] Piloto com o Luiz e o orientador; versão final do questionário depois do piloto e do parecer do CEP.
- [ ] Texto de emenda ao CEP, se a mudança for substancial.

## Etapa 12. Exportação para a VPS e repositório público
- [ ] README com tutorial, CONTRIBUTING e licença.
