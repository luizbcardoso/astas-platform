# Guia: Docling na GPU dentro do Docker (referência)

O Docling não é a base da extração (D70, `extracao_pdf/`). Ele fica disponível para tabelas e figuras, se forem necessárias.

Teste de 2026-12-01, feito antes do código da plataforma para deixar o caminho pronto para o agente. **Resultado: funciona.** O Docling usou a GPU dentro do container, sem nenhum ajuste além do descrito aqui.

## Ambiente do teste

| Item | Valor |
|---|---|
| Máquina | Intel i7-13700 (24 threads), 16 GB de RAM no WSL2 |
| GPU | NVIDIA RTX A4000, 16 GB, driver 597.16, CUDA 13.2 no host |
| Docker | 29.10.1, Compose v5.8.1, runtime `nvidia` e CDI `nvidia.com/gpu=all` já configurados |
| Imagem | `python:3.12-slim` |
| Bibliotecas | [docling](https://pypi.org/project/docling/) 2.155.0, docling-ibm-models 4.0.5, [torch](https://pytorch.org/get-started/locally/) 2.14.1+cu130, torchvision 0.29.1+cu130, transformers 5.24.1, rapidocr 3.10.0 |
| PDFs | 3 trabalhos do PPGNano em `data/seed/pdf/`: 34, 61 e 90 páginas (185 no total) |
| Opções | `do_ocr=False`, `do_table_structure=True`, demais no padrão |

## Dockerfile que funcionou

```dockerfile
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 UV_SYSTEM_PYTHON=1 HF_HOME=/cache/hf
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.9.5 /uv /usr/local/bin/uv
RUN uv pip install --index-url https://download.pytorch.org/whl/cu130 torch==2.14.1 torchvision
RUN uv pip install docling==2.155.0
```

**Pontos que fazem funcionar:**
- **Ordem da instalação:** o PyTorch da [página de CUDA 13.0](https://download.pytorch.org/whl/cu130) entra **antes** do Docling. Assim o `uv` mantém a versão `+cu130` e não troca por outra do PyPI. Conferir com `uv pip list | grep torch`.
- **Base:** não precisa de imagem `nvidia/cuda`. As rodas do PyTorch trazem as bibliotecas de CUDA, e o driver vem do host pelo runtime `nvidia`.
- **Compatibilidade:** CUDA 13.0 no PyTorch com o driver de CUDA 13.2 do host funciona, porque o driver aceita versões iguais ou anteriores ([compatibilidade do CUDA](https://docs.nvidia.com/deploy/cuda-compatibility/)).
- **Bibliotecas de sistema:** `libgl1` e `libglib2.0-0` são as que o OpenCV usa por dentro.

**No Compose**, a GPU entra pelo [`deploy.resources.reservations.devices`](https://docs.docker.com/compose/how-tos/gpu-support/) (driver `nvidia`, `capabilities: [gpu]`). No teste foi usado `docker run --gpus all`, que é o equivalente.

## Código mínimo

Da [página de GPU do Docling](https://docling-project.github.io/docling/usage/gpu/):

```python
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

options = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
options.accelerator_options = AcceleratorOptions(device=AcceleratorDevice.CUDA)
converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
markdown = converter.convert("trabalho.pdf").document.export_to_markdown()
```

**Prova de que usou a GPU:** o log mostra `docling.utils.accelerator_utils: Accelerator device: 'cuda:0'`. O worker registra essa linha junto com as métricas do job.

## Resultados

| Execução | Páginas | Tempo | Páginas/s | Memória |
|---|---|---|---|---|
| GPU, primeira vez (baixa os modelos, cerca de 9 s) | 185 | 48,7 s | 3,8 | — |
| **GPU, modelos em cache** | 185 | 33,3 s | **5,6** | 1,4 GiB no PyTorch; cerca de 2 GiB a mais na placa, com picos de 93% de uso |
| CPU, modelos em cache | 185 | 167,8 s | 1,1 | — |

- **GPU contra CPU:** a GPU foi 5 vezes mais rápida. A [página oficial](https://docling-project.github.io/docling/usage/gpu/) relata 4,2 p/s numa RTX 5070 sem OCR.
- **Variação por trabalho:** de 2,4 p/s a 16 p/s. Os trabalhos com muitas tabelas são os mais lentos.
- **Estimativa para o corpus:** 244 trabalhos de cerca de 100 páginas dão 24 mil páginas, ou cerca de 75 minutos na GPU contra 6 horas na CPU.
- **Convivência na GPU:** 1,4 GiB de memória cabe ao lado de outros jobs, mas o worker continua rodando um job de GPU por vez (D57).

## Atenção

1. **Títulos de seção nem sempre são detectados.**
   - Num dos 3 trabalhos, "1 INTRODUÇÃO" ficou colado no parágrafo, sem `##`.
   - Em outros, legendas ("Figura 6 - …", "Fonte: …") e até uma frase longa viraram título.
   - Também faltou o título da conclusão em 2 dos 3 trabalhos.
   - Por isso a extração de introdução e conclusão (E4-02) não pode depender só dos `##` do Markdown. Usar também:
     - o **sumário** do próprio trabalho (o Docling o exporta, com as páginas);
     - a busca por títulos numerados no texto (`1 INTRODUÇÃO`, `5 CONCLUSÃO`, `CONSIDERAÇÕES FINAIS`), em português e em inglês, porque há trabalhos escritos em inglês (`1 INTRODUCTION`).
   - Medir a taxa de acerto na amostra do E4-03.
2. **Tabelas grandes:** algumas passam do limite de decodificação. O Docling avisa (`hit the 1024-step decode limit`) e guarda o texto da tabela numa célula só. Para os tópicos isso não atrapalha, e não precisa de correção.
3. **Modelos:**
   - os modelos (cerca de 9 s para baixar) ficam num volume (`HF_HOME=/cache/hf`), e não dentro da imagem;
   - depois da primeira vez, rodar com `HF_HUB_OFFLINE=1`, que funcionou no teste e evita chamadas à rede.
4. **Tamanho da imagem:** 10,1 GB, quase tudo do PyTorch com CUDA. Fica só no perfil `gpu` do worker.
5. **Primeira conversão mais lenta:** carregar os modelos leva alguns segundos. O worker cria o `DocumentConverter` uma vez e o reutiliza no lote inteiro.
6. **Duas versões do mesmo trabalho:** há PDFs "SemAssinaturas" e "VersaoParcial" (49 PDFs parciais em `data/seed/pdf/`). A versão é escolhida antes de extrair (D71, `extracao_pdf/versoes.md`).
7. **OCR desligado:** os PDFs do TEDE têm texto. Se algum vier só como imagem, ligar o OCR só para ele, com o RapidOCR na GPU (`docling[onnxruntime]`), como descrito na página oficial.

## Como repetir

Os arquivos do teste ficaram fora do repositório. Para refazer:
1. construir a imagem com o Dockerfile acima;
2. montar uma pasta `in/` com os PDFs e um volume para `/cache/hf`;
3. rodar o código mínimo com `--gpus all`;
4. comparar o log e a tabela de resultados.
