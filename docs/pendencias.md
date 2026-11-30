# Pendências

Atualizado em 2026-11-30.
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
  - o LLM recebe seções do PDF, nunca o PDF inteiro, com contexto de 16K tokens;
  - sem LangChain, sem ChromaDB e sem RAG na geração dos perfis.
- **Questionário:**
  - blocos A a E, com o catálogo T01…Tn (T01 é o maior tópico) e a opção "nenhum representa";
  - áreas de formação tiradas do edital;
  - análise só na instância local;
  - fases: exploração (atual) → piloto → congelamento → coleta → análise.
- **Outros:**
  - períodos do Artigo 2 no PPGNano;
  - licença MIT;
  - documentação enxuta (D32).

## Em discussão (interface)

1. **Rede do trabalho:** o FUSE não tem componente de grafo. Opções: biblioteca dedicada só para isso, com as cores dos tokens do FUSE, ou substituir pela lista de parecidos com o mapa 2D destacado.
2. **Navegação inferior no celular:** o FUSE não tem barra inferior. Opções: montar a barra com componentes do FUSE (Button, ícones) num contêiner fixo, ou ficar com Navbar e Sheet.
3. **Protótipo antes do pipeline:** montar as 4 seções com os dados do Artigo 2 (já disponíveis) para validar a navegação cedo.

## A conferir

### Técnico (antes de implementar)

| Item | Onde é usado |
|---|---|
| Versões atuais de FastAPI, SQLAlchemy, Alembic, Vue, Vite, vue-i18n, PostgreSQL com pgvector, imagem CUDA e FUSE UI (CLI) | E2 |
| pgvector: vetores de tamanhos diferentes numa coluna, com índice parcial por modelo | E2-04 |
| Biblioteca de hash Argon2id e de sessão para FastAPI (consolidadas e mantidas) | E2-07 |
| FUSE: Login, Settings Section e Form para a conta; Confusion Matrix para matriz não quadrada; gráficos com valores visíveis sem tooltip | E2-09, E10 |
| Ollama: saída estruturada por esquema JSON e `num_ctx` padrão da versão instalada | E5 |
| API externa compatível com OpenAI (endereço, nome do modelo, preço e limites) | calibração D43 |
| Nome atual do modelo Gemini Flash | alternativa |
| BERTopic: API de representação de tópicos com LLM e de embeddings já prontos | E5 |
| Modelo de embedding com instrução que caiba na A4000 | E5 |
| OpenAlex: limites e custo com chave; endpoints de contagem por ano e da taxonomia | E7 |
| Classificador OpenAlex v2 em 8 bits dentro do container | E7-02 |
| Extratores: licenças (Marker e MinerU têm limites comerciais) e memória de GPU | E4-01 |
| Endpoint OAI-PMH do TEDE ainda ativo; checksums de `data/seed` contra o TEDE | E3 |
| Siglas e dados dos programas no site da UFN; áreas do edital contra o PDF | E3-02 |

### Referências (marcadas "a conferir" em `referencias.md`)

- **Engenharia de software e interface:**
  - Pressman e Maxim; Sommerville (edição e ano);
  - ISO/IEC/IEEE 29148 e ISO/IEC 25010;
  - Bangor et al. (2008) sobre o SUS;
  - Munzner (2014); heurísticas de Nielsen; WCAG 2.2.
- **Extração de PDF:**
  - OmniDocBench (autores e DOI) e READoc;
  - Marker, PaddleOCR-VL-1.6, MinerU2.5-Pro, PaddleOCR-VL-1.5, GLM-OCR e olmOCR-2;
  - comparação da Needl.ai.
- **Busca e avaliação:** Robertson e Zaragoza (BM25); Karpukhin et al. (DPR); Järvelin e Kekäläinen (nDCG).
- **Modelagem com LLM:**
  - Petukhova et al. (2025); El Ghalayini et al. (2025);
  - Controllable Clustering (EMNLP 2025); Perspectives;
  - QualIT, k-LLMmeans, ClusterLLM, GoalEx, SciTopic.
- **OpenAlex:** estudos sobre a cobertura por idioma e por tipo de documento (ainda por buscar).
- **Ferramentas:** vue-i18n.

## Medido na execução

Critérios em `03_metodo.md` e evidências em `06_backlog.md`:
- extrator de PDF;
- calibração do LLM (local ou API);
- modelo padrão e K;
- pesos da literatura relacionada;
- limiar da análise de ausência;
- se a Confusion Matrix do FUSE serve;
- texto final do questionário (depois do piloto e do parecer do CEP).
