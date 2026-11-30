# Pendências

Atualizado em 2026-11-30 (segunda revisão).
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
  - Docling na GPU como extrator padrão;
  - contexto e configuração do LLM decididos por experimento (D53), com a recuperação de trechos como uma das estratégias;
  - sem LangChain e sem ChromaDB.
- **Questionário:**
  - blocos A a E, com o catálogo T01…Tn (T01 é o maior tópico) e a opção "nenhum representa";
  - áreas de formação tiradas do edital;
  - análise só na instância local;
  - fases: exploração (atual) → piloto → congelamento → coleta → análise.
- **Interface:**
  - 4 seções (Início, Tópicos, Trabalhos, Mundo) com barra inferior no celular;
  - rede do trabalho com uma biblioteca de grafo dedicada;
  - logos dos programas, da UFN e da Overclock, com versões para fundo claro e escuro;
  - nome AI-Driven Scientific Trend Analysis System, com logo próprio (proposta) e explicação na página "Como foi feito";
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

Conferidos depois, no mesmo dia: edições de Pressman e Sommerville, normas ISO, Munzner (`referencias.md`); endpoint `group_by` do OpenAlex (testado com ODS).

### Técnico (antes de implementar)

| Item | Onde é usado |
|---|---|
| Cytoscape.js (3.35.0, MIT, sem dependências): tamanho no bundle, toque e acessibilidade (texto alternativo da rede) | E2-13 |
| FUSE depois do `add`: biblioteca dos gráficos (provável Unovis), evento de clique no Scatter Chart, animação própria dos gráficos | E2-09, E2-13 |
| Biblioteca de sessão no servidor para o FastAPI (o hash fica com o argon2-cffi) | E2-07 |
| Fixar as versões de cada ferramenta ao instalar, com a tag da imagem `pgvector/pgvector` e da imagem CUDA | E2 |
| Docling com CUDA dentro do container do worker | E4-01 |
| Contexto do GLM-5.3-Flash e do GLM-4.7-Flash na documentação oficial da Z.ai (terceiros dizem 200K e 1M) | E5-04b |
| Classificador OpenAlex v2 em 8 bits dentro do container | E7-02 |
| Checksums de `data/seed` contra o TEDE | E3 |
| Siglas e dados dos programas no site da UFN; áreas do edital contra o PDF | E3-02 |

### Marca

| Item | Situação |
|---|---|
| Logo do ASTAS (proposta, D51) | aprovar; depois, converter o texto em curvas ou deixar o nome no HTML |
| Versões derivadas dos logos (PPGNano para fundo claro, UFN para fundo escuro) | aceite da coordenação do PPGNano e da UFN antes da versão publicada |

### Referências ainda marcadas "a conferir" em `referencias.md`

- Marker, GLM-OCR e olmOCR (só se o Docling falhar);
- estudos sobre a cobertura do OpenAlex por idioma e por tipo de documento (etapa 7).

### Bônus

- ODS dos trabalhos do programa (`notas/ods.md`): ver se o classificador de ODS do OpenAlex é aberto; se não for, usar um LLM local.

### Fora do código

- Parecer do CEP (reunião prevista para 15/12), que libera o piloto com participantes e a coleta.
- Domínio e VPS da versão pública (hoje o `astas-interface` está em astas.overclk.tech, D08).
- Repositório remoto: o projeto está só local, sem push.

## Medido na execução

Critérios em `03_metodo.md` e evidências em `06_backlog.md`:
- extrator de PDF;
- calibração do LLM (local ou API);
- modelo padrão e K;
- pesos da literatura relacionada;
- limiar da análise de ausência;
- texto final do questionário (depois do piloto e do parecer do CEP).
