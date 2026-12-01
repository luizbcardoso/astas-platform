# Pendências

Atualizado em 2026-12-01 (quarta revisão).
- **Decidido:** resumo abaixo; o detalhe e o motivo de cada item estão em `decisoes.md`.
- **A conferir:** itens que precisam ser checados na fonte antes de usar ou citar.
- **Medido na execução:** decisões que dependem de dados, com o critério já fixado em `03_metodo.md` e `06_backlog.md`.

## Decidido

- **Plataforma:** admin em `/admin`, com conta criada na primeira visita, Argon2id, sessão de 7 dias e bloqueio de 15 min depois de 10 erros. Dashboard em `/dashboard/{sigla}`, com as siglas `ppgnano`, `ppgecimat`, `ppgcsv`, `ppgsmi` e `ppgehl`.
- **Stack:** Vue 3 com FUSE UI, FastAPI, PostgreSQL com pgvector como único banco, `uv` e `npm` com lockfile, Docker com perfis `gpu` e `cpu`.
- **Dados:**
  - coleta do TEDE inteiro, incremental;
  - só o PPGNano é validado; os outros 4 programas são opcionais e mostram o aviso de não validados;
  - banca como texto, palavras-chave como listas, sem página de pesquisador;
  - todos os embeddings ficam no pgvector;
  - a hierarquia do OpenAlex fica numa tabela só;
  - até 3 tópicos do OpenAlex por trabalho.
- **Método:**
  - três entradas para a modelagem: A (metadados EN), B (texto completo PT) e C (perfil por aspecto gerado por LLM, com evidência literal);
  - NMF K=10 como linha de base;
  - escolha do modelo só por critérios internos; OpenAlex, tendência e questionário são validação externa;
  - LLM local como principal, com API externa como alternativa decidida por calibração;
  - extração direta em camadas, com OCR só onde falta e versão final escolhida antes (D70, D71);
  - ODS de cada trabalho pelo classificador aberto do OpenAlex, local, junto com a classificação do OpenAlex, com os testes dos outros algoritmos e etiquetas sem ícones (RF-A17, D65);
  - GPU com um job por vez e o Ollama descarregado antes (D57);
  - contexto e configuração do LLM decididos por experimento (D53), com a recuperação de trechos como uma das estratégias;
  - sem LangChain e sem ChromaDB.
- **Questionário:**
  - só para validar os tópicos: função, área de formação, um tópico conhecido (ou "sem área definida"), afirmações em perguntas de múltipla escolha separadas, com "Não sei avaliar / não vi", 2 sobre ODS e um comentário livre (D64);
  - áreas de formação tiradas do edital;
  - CSV lido em memória no admin, sem guardar (D74);
  - fases: exploração (atual) → piloto → congelamento → coleta → análise.
- **Interface:**
  - 4 seções (Início, Tópicos, Trabalhos, Mundo) com barra inferior no celular;
  - rede do trabalho com uma biblioteca de grafo dedicada;
  - logos dos programas, da UFN e da Overclock, com versões para fundo claro e escuro;
  - nome AI-Driven Scientific Trend Analysis System, logo provisório até o designer, e a página "Como foi feito" explicando o nome e os ODS do ASTAS;
  - FUSE primeiro, sem React; Cytoscape.js para a rede (D54);
  - login com sessão no banco, sem framework (D55);
  - PDFs conferidos pelo MD5 do TEDE (D58);
  - servidor público fora do escopo, configurado pelo Luiz (D73);
  - questionário feito aqui e painel testado com dados fictícios fora do git (D60);
  - animação com os presets do FUSE e `v-in-view`, sem contagem animada e respeitando o movimento reduzido;
  - protótipo com os dados do Artigo 2 na etapa 2.
- **Outros:**
  - períodos do Artigo 2 no PPGNano;
  - licença MIT;
  - documentação enxuta (D32).

## A conferir

Conferidos em 2026-11-30 e retirados da lista, com o resultado registrado:
- versões atuais das bibliotecas (`referencias.md`, tabela de documentação técnica);
- coluna `vector` com tamanhos diferentes e índice parcial por modelo (`02_arquitetura.md`);
- saída estruturada do Ollama e contexto padrão de 4K abaixo de 24 GiB de VRAM (`03_metodo.md`, `05_ambiente.md`);
- nome do Gemini Flash (`referencias.md`);
- BERTopic com LLM pelo Ollama (`notas/modelagem_com_llm.md`);
- modelo de embedding com instrução: multilingual-e5-large-instruct (`notas/modelagem_com_llm.md`);
- custos e limites da API do OpenAlex (`03_metodo.md`);
- FUSE: Login, Settings Section e Form existem; a Confusion Matrix é só quadrada; os gráficos mostram valores só no tooltip; animação por presets e `v-in-view` (`04_interface.md`);
- endpoint OAI-PMH do TEDE respondendo ao `Identify`;
- referências de busca, SUS, WCAG, Nielsen, extração de PDF e modelagem com LLM (`referencias.md`).

Conferidos depois, no mesmo dia:
- edições de Pressman e Sommerville, normas ISO e Munzner (`referencias.md`);
- endpoint `group_by` do OpenAlex (testado com ODS);
- MD5 dos PDFs no xoai do TEDE;
- classificador de ODS aberto e local;
- opções do Cytoscape.js;
- Docling com CUDA, testado de fato no Docker em 2026-12-01 (`guias/docling_docker.md`);
- regras de marca da Overclock;
- repositório remoto (`origin` no GitHub).

Conferidos em 2026-12-01:
- extração e versões dos 244 trabalhos (D70, D71, `guias/extracao_pdf/`);
- revisão geral: telas do admin descritas, convite ao questionário sem interromper, filtro por ODS, `config/sdgs.yaml` e `config/questionario.yaml` criados;
- Docling na GPU dentro do Docker (D69);
- endereço final astas.overclk.tech (D67);
- origem do "acerta 7 em 10" dos ODS: gabarito de dois LLMs em 2.000 trabalhos gerais, mais a avaliação humana do Aurora survey (`notas/ods.md`);
- diretrizes da ONU para os ícones e as cores dos ODS, versão de 2023 (`notas/ods.md`); os ícones não serão usados;
- nomes dos ODS no Ipea e no OpenAlex;
- exportação do Google Forms: CSV oficial, lido por um livro de códigos (D66);
- métodos de análise de itens de escala e referências.

### Técnico (conferido na implementação)

| Item | Onde é usado |
|---|---|
| Rede do trabalho: o agente decide no protótipo se a rede acrescenta algo à lista "Trabalhos parecidos". Se ficar, o limite é o da seção "Rede do trabalho" de `04_interface.md`: a página do trabalho dentro das metas do Core Web Vitals | E2-13 |
| Fixar as versões de cada ferramenta ao instalar, com as tags das imagens `pgvector/pgvector` e CUDA | E2 |
| Classificador de tópicos v2 em 8 bits dentro do container (no Artigo 2 rodou fora dele) | E7-02 |
| Siglas e dados dos programas no site da UFN; áreas do edital contra o PDF | E3-02 |

Só se a calibração mostrar que o Qwen3 não é confiável: o contexto oficial do GLM (decidido junto com o Luiz na hora).

### Marca

| Item | Situação |
|---|---|
| Logo do ASTAS | provisório até o designer; trocar os arquivos mantendo os nomes |

### Referências ainda marcadas "a conferir" em `referencias.md`

- licenças dos primeiros do OmniDocBench (Sangfor-OCR, Youtu-Parsing-Omni, OXR-1.0, TeleOCR), se o OCR for ligado;
- estudos sobre a cobertura do OpenAlex por idioma e por tipo de documento (etapa 7).

### Fora do código

- Parecer do CEP: o TCLE está em revisão. O formulário (`questionario.md`) é testado pelo Luiz e pelo orientador e só é enviado depois da aprovação.

### Ferramentas que podem sair

Só estas ainda não estão garantidas. Cada uma fica se mostrar valor no teste indicado.

| Ferramenta | Para quê | Fica se |
|---|---|---|
| Cytoscape.js | Rede do trabalho | A rede mostrar algo que a lista "Trabalhos parecidos" não mostra, dentro das metas do Core Web Vitals (E2-13) |
| Docling | Tabelas e figuras dos PDFs | Alguma análise precisar de tabelas (hoje nenhuma) |
| PaddleOCR-VL-1.6 | OCR das páginas sem texto | Alguma página de contexto não tiver texto (hoje nenhuma no PPGNano) |
| Recuperação de trechos (RAG) | Contexto do LLM | Ganhar das outras estratégias de contexto (E5-04b) |
| API do GLM | Teto de comparação do LLM | O Qwen3 local não for confiável na calibração (decisão do Luiz) |

## Medido na execução

Critérios em `03_metodo.md` e evidências em `06_backlog.md`:
- extrator de PDF;
- calibração do LLM (local ou API);
- modelo padrão e K;
- pesos da literatura relacionada;
- limiar da análise de ausência;
- texto final do questionário (depois do piloto e do parecer do CEP).
