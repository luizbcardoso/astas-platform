# Guia: extração de texto dos PDFs para o contexto do LLM (E4-02 a E4-05)

Teste de 2026-12-01 nos 244 trabalhos do PPGNano (`data/seed/pdf`, 282 PDFs). O código de referência é o [`prototype.py`](prototype.py), e as versões escolhidas estão em [`versoes.md`](versoes.md). O agente porta isso para o worker, com testes, e não importa o protótipo.

## Resumo

- **Extração direta e cascata de reforço:** o texto sai direto do PDF, em Python e na CPU. Só as páginas que falham descem para um segundo leitor e, se ainda falharem, para OCR.
- **Estrutura pelo próprio trabalho:** as seções vêm da estrutura que o trabalho já traz (marcadores do PDF e sumário impresso) e não de um modelo de layout.
- **Resultado nos 244 trabalhos:**

| Item | Resultado |
|---|---|
| Introdução encontrada | **244 de 244** |
| Conclusão encontrada | **243 de 244** (a que falta é de versão parcial; ver abaixo) |
| Resumo / abstract | 242 / 236 |
| Tempo | 0,65 s por trabalho na CPU, 2 min 39 s para os 244 (Docling na GPU: cerca de 18 s por trabalho) |
| Páginas lidas pelo PyMuPDF | 23.341 |
| Páginas recuperadas pelo pypdf | 71, em 3 trabalhos |
| Páginas que pediriam OCR | 92, em 45 trabalhos, quase todas anexos e capas (ver "OCR") |
| Tamanho da introdução (versões completas) | mediana de 6,5 mil caracteres, de 2,1 mil a 23 mil |
| Tamanho da conclusão (versões completas) | mediana de 2,5 mil caracteres, de 0,6 mil a 19 mil |
| Contexto resumo + abstract + introdução + conclusão | mediana de 14,6 mil caracteres, p95 de 23 mil, máximo de 34 mil |

- **Tamanho do contexto:** com cerca de 3,5 a 4 caracteres por token em português (a medir com o tokenizador do Qwen3 no E4-04), o maior contexto fica perto de 9 mil tokens, e a mediana perto de 4 mil. Cabe nos 16K da estratégia S1 (D53) sem recuperação de trechos.
- **Por que não o Docling como base:** no teste (`../docling_docker.md`), ele errou títulos de seção em parte dos trabalhos e é cerca de 30 vezes mais lento. Ele continua disponível para tabelas e figuras, se algum dia forem necessárias.

## Escolha da versão (antes de extrair)

O TEDE pode ter mais de um PDF por trabalho no pacote `ORIGINAL` do xoai. No PPGNano são 38 registros com dois arquivos. A regra:

1. **Bloqueado:** o arquivo que não vem como PDF (o TEDE devolve a página de login) é a versão sob embargo, com `dc.rights = "Acesso Embargado"` no xoai. Ele fica registrado e não é usado.
2. **Parcial pelo nome:** é parcial o arquivo com `parcial`, `incomplet` ou `_vp` no nome. O `_vi`/`_via` é a versão integral.
3. **Um único não parcial:** é o escolhido.
4. **Vários não parciais:** fica o que tem introdução e conclusão encontradas e mais texto. O caso 1217 tem `_TEDE.pdf` com 41 páginas e `_SemAssinaturas.pdf` com 59; ficou o segundo.
5. **Só parcial:** usa a parcial e marca o trabalho como `partial_only`. São 12: em 9 a completa está sob embargo, e em 3 o TEDE só tem a parcial.
6. **Conferência:** se outro arquivo tiver 15% a mais de texto que o escolhido, o caso vai para a revisão do admin.

**Resultado:**
- 231 trabalhos com uma única versão não parcial;
- 1 com duas versões não parciais;
- 12 só com a parcial.

**Atenção às versões parciais:** elas mantêm os títulos e deixam as páginas em branco. Por isso a seção aparece, mas vazia (casos 1447, 1456, 1468). Nesses trabalhos a seção vazia é registrada como `omitted`, e não como erro, e o contexto usa o resumo, o abstract e a introdução.

O TEDE também guarda o texto que o DSpace extraiu de cada PDF (pacote `TEXT` do xoai, arquivo `.pdf.txt`). Ele serve de conferência extra e de terceiro leitor, sem custo.

## O algoritmo

### 1. Texto de cada página, em camadas

| Camada | Quando | Ferramenta |
|---|---|---|
| 1 | Sempre | [PyMuPDF](https://pymupdf.readthedocs.io/) `page.get_text()` |
| 2 | Página com menos de 30 caracteres ou mais de 2% de caracteres inválidos (`�`, controle) | [pypdf](https://pypdf.readthedocs.io/) `page.extract_text()`, outro leitor |
| 3 | A camada 2 também falhou e a página tem tinta (mais de 1% de pixels escuros a 30 dpi) | marcada como `ocr_needed` |
| — | Sem texto e sem tinta | `blank` |

A [FAQ do PyMuPDF](https://pymupdf.readthedocs.io/en/latest/faq/index.html) recomenda esse padrão: OCR só onde o texto falha. Ela também avisa que um filtro só por tamanho do texto não basta, por isso há o teste de tinta.

**Correções de texto**, aplicadas a todas as páginas:
- ligaduras (`ﬁ` → `fi`) por NFKC;
- caracteres invisíveis (zero-width e hífen discreto) removidos;
- acentos soltos de LaTeX antigo (`Introdu¸c˜ao` → `Introdução`): só quando o documento tem mais de 20 ocorrências, e **antes** do NFKC, porque o NFKC troca `´` por espaço mais acento combinante.

### 2. Seções, da fonte mais confiável para a menos

| Fonte | Trabalhos (introdução) | Como |
|---|---|---|
| Marcadores do PDF (outline) | 17 | `doc.get_toc()` com 3 entradas ou mais |
| Sumário impresso | 215 | Página com "SUMÁRIO", "ÍNDICE" ou "CONTENTS" nas 30 primeiras; leitura das linhas "título … página"; cada título é procurado no corpo |
| Padrões de título | 12 | Linhas curtas, numeradas ou em maiúsculas, que batem com os tipos de seção |
| Antes do sumário | 242 (resumo) | "RESUMO" e "ABSTRACT" no topo de uma das 25 primeiras páginas |

**Regras que fizeram a diferença:**
- **Deslocamento de página:** o número impresso no sumário vira página do PDF por um deslocamento, que é a mediana dos títulos achados. Os títulos não achados ainda servem de limite da seção anterior.
- **Comparação de títulos:** sem acento, sem numeração e, se preciso, só com as letras ("INTRODUÇ ÃO" = "INTRODUÇÃO").
- **Título em duas linhas** ("CAPÍTULO 1" / "Introdução", "1" / "INTRODUÇÃO"): a seção começa depois da segunda linha.
- **Página de capa de capítulo** (só "Introdução" na página): é usada só se o título real não for achado.
- **Conclusão geral:** entre várias, fica a de nível mais alto ("5 CONCLUSÕES" ganha de "5.10 Conclusões específicas").
- **Fim da seção:**
  - no próximo título de mesmo nível ou superior;
  - num título de capítulo de qualquer tipo ("2 REVISÃO BIBLIOGRÁFICA");
  - ou num título de referências ou apêndice dentro do texto.
- **Números de página soltos** saem do texto da seção.

### 3. Saída por trabalho

Para cada seção (resumo, abstract, introdução, objetivos, métodos, resultados, artigos, conclusão, referências), a saída registra:
- o título encontrado;
- as páginas de início e fim;
- a fonte (`outline`, `toc`, `pattern` ou `front`);
- o texto.

Para o trabalho, registra ainda:
- a contagem de páginas por camada (`pymupdf`, `pypdf`, `ocr_needed`, `blank`);
- o motivo da escolha da versão;
- o tempo.

**Faixas para conferência automática:** introdução entre 1,5 mil e 40 mil caracteres, conclusão entre 300 e 20 mil. O que sai da faixa vai para a revisão.

## Catálogo de casos

Encontrados nos 282 PDFs. Os números são os trabalhos (handles) de exemplo.

| Grupo | Quantos | Exemplo | Tratamento |
|---|---|---|---|
| Normal: sumário com pontilhado e títulos numerados | maioria (215) | 283, 998 | Sumário |
| Marcadores no PDF | 17 | 1470, 1491 | Outline |
| Sumário sem pontilhado ou com a página colada ao título ("1.1 JUSTIFICATIVA23") | poucos | 945 | Leitura tolerante do sumário; limites pelos títulos de capítulo |
| Número da página na linha seguinte do sumário | vários | 321 | Junta as duas linhas |
| Numeração variada: "1-", "1.", "1)", "1–", "1INTRODUÇÃO", "Capítulo 1:" | vários | 306, 308, 332, 945, 321 | Expressão de numeração tolerante |
| Caracteres invisíveis nos títulos | 5 | 1470 | Removidos |
| Ligaduras | 9 | 292 | NFKC |
| Acentos soltos de LaTeX antigo | 4 | 292, 320, 353, 570 | Reparo antes do NFKC |
| Texto que o PyMuPDF não lê, mas existe | 1 (62 páginas) | 1202 | pypdf recupera tudo, sem OCR |
| Página de capa de capítulo | vários | 282, 321, 475 | Ignorada se o título real existir |
| Tese por artigos | 30 | 1105, 1394 | Tipo `articles`; introdução e conclusão gerais continuam sendo achadas |
| Trabalho em inglês | alguns | 1165 | Títulos em inglês nos tipos de seção |
| Só versão parcial (embargo) | 12 | 1393, 1447, 1498 | `partial_only`; seções vazias como `omitted` |
| Duas versões não parciais | 1 | 1217 | Mais completa |
| Páginas só com imagem | 92 páginas, 45 trabalhos | 281, 327, 477 | Anexos escaneados (laudos, artigos colados como imagem) e capas; OCR só se caírem numa seção de contexto |

## OCR: quando e qual

- **Quando:** nenhum dos 244 trabalhos é escaneado por inteiro (o menor tem 626 caracteres por página). **Nenhuma** das 92 páginas sem texto cai em resumo, abstract, introdução ou conclusão: são anexos e capas. Por isso o OCR fica como camada 3, pronta para outros acervos, e roda só para as páginas `ocr_needed` dentro das seções de contexto. No PPGNano, hoje, não roda.
- **Qual:** a área muda rápido. No [ranking do OmniDocBench](https://github.com/opendatalab/OmniDocBench) de 26/11/2026, os primeiros lugares são de modelos pequenos, de 0,8 a 1,3B:

| Modelo | Tamanho | Nota | Licença |
|---|---|---|---|
| Sangfor-OCR, Youtu-Parsing-Omni, OXR-1.0, TeleOCR | 1,2 a 5B | 97,1 a 96,9 | a conferir |
| [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) | 0,9B | 96,3 | Apache-2.0, multilíngue |
| [MinerU2.5-Pro](https://huggingface.co/opendatalab/MinerU2.5-Pro-2604-1.2B) | 1,2B | 95,8 | Apache-2.0 |
| [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | 0,9B | 95,2 | MIT |
| [DeepSeek-OCR 2](https://huggingface.co/deepseek-ai/DeepSeek-OCR-2) | 3B | 90,3 | Apache-2.0 |
| Qwen3-VL-235B | 235B | 89,8 | — |
| Marker | — | 78,4 | — |

- **Recomendação:**
  - **PaddleOCR-VL-1.6** é o principal: é pequeno, está entre os primeiros, tem licença aberta, é multilíngue e tem um ecossistema maduro;
  - **GLM-OCR** é a alternativa;
  - os primeiros do ranking são recentes e ainda sem licença conferida.

  O DeepSeek-OCR 2 ([artigo](https://arxiv.org/abs/2601.20552)) e o Qwen3-VL ficam abaixo no ranking e são maiores. O modelo roda na GPU, um job por vez (D57).
- **Como conferir, se for ligado:** OCR de 10 páginas com texto conhecido, comparando com o texto do PDF, e de algumas páginas `ocr_needed`, lidas a olho.

## Dicas para o agente

- **Versão:** escolher a versão **antes** de extrair, pela regra acima. Guardar o motivo no banco (`PaperFile`) e mostrar os casos de conferência no admin.
- **Tempo:** a extração roda na CPU, em paralelo por trabalho. Não precisa de GPU nem do Docling.
- **Proveniência:** guardar a fonte de cada página e de cada seção, para a dissertação e para depurar.
- **Faixas de tamanho:** usar como teste automático. A amostra de 30 trabalhos (E4-03) é conferida a olho: começo e fim de cada seção.
- **Ao portar:** trocar os limites fixos (30 caracteres, 2%, 1% de tinta, 20 ocorrências de LaTeX) por constantes nomeadas e registrar no log quantas páginas caíram em cada camada.
- **Outros programas:** são outro acervo. Rodar o catálogo de casos de novo antes de confiar nos números.
- **Limites conhecidos:**
  - "objetivos" só é achado como seção própria em 178 trabalhos; nos outros, fica dentro da introdução, o que não atrapalha;
  - o tipo `results` às vezes pega o "Resultados e discussão" de um artigo dentro da tese.

## Ao portar o protótipo (revisão de engenharia)

O `prototype.py` foi feito para medir, não para produção. Ao portar para o worker:
- trocar o `redirect_stderr` (global no processo, ruim com threads) por `logging.getLogger("pypdf").setLevel(...)`, e capturar só os erros do pypdf (`pypdf.errors.PdfReadError` e afins), registrando a página;
- abrir os PDFs com `with pymupdf.open(path) as document:`;
- zerar o texto das páginas `ocr_needed` e `blank`, para lixo não entrar nas seções;
- gravar os estados `partial_only` (no trabalho), `omitted` e `out_of_range` (na seção), e a fonte de cada página, em `paper_section` e `PaperFile.page_sources`;
- ler também o `.pdf.txt` do pacote `TEXT` do TEDE, como conferência;
- dar nome às constantes (30 caracteres, 2%, 1% de tinta, 30 dpi, 20 acentos de LaTeX nas 30 primeiras páginas, 15% para conferência, janelas de 25, 30 e 6 páginas);
- abrir arquivos de texto com `encoding="utf-8"`;
- restringir `NUMBERING` a maiúsculas no início da linha ("2D materials" não é numeração) e `PAGE_NUMBER` a números (o romano sozinho "I" ou "V" pode ser texto), com testes do catálogo;
- tirar a duplicação entre `cut_sections` e `join_body`;
- na regra dos 15%, comparar só com os outros arquivos não parciais.

## Como repetir

```bash
uv run --with pymupdf==2.2 --with pypdf==7.2.0 python prototype.py <astas-platform>/data/seed <pasta de saída>
```

Versões do teste: Python 3.12, PyMuPDF 2.2, pypdf 7.2.0. Máquina: i7-13700 no WSL2. A saída traz `version_decisions.csv` e `extraction.json`.
