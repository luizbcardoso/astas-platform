# Guide: Docling on the GPU inside Docker (reference)

Docling is not the extraction base (D70, `pdf_extraction/`); it stays available for tables and figures. Tested 2026-12-01 before any platform code. **Result: it works**; Docling used the GPU inside the container with nothing beyond what is below.

## Test environment

| Item | Value |
|---|---|
| Machine | Intel i7-13700 (24 threads), 16 GB RAM in WSL2 |
| GPU | RTX A4000 16 GB, driver 597.16, CUDA 13.2 on the host |
| Docker | 29.10.1, Compose v5.8.1, `nvidia` runtime and CDI `nvidia.com/gpu=all` |
| Image | `python:3.12-slim` |
| Libraries | [docling](https://pypi.org/project/docling/) 2.155.0, docling-ibm-models 4.0.5, [torch](https://pytorch.org/get-started/locally/) 2.14.1+cu130, torchvision 0.29.1+cu130, transformers 5.24.1, rapidocr 3.10.0 |
| PDFs | 3 PPGNano works (34, 61, 90 pages; 185 total) |
| Options | `do_ocr=False`, `do_table_structure=True` |

## Working Dockerfile

```dockerfile
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 UV_SYSTEM_PYTHON=1 HF_HOME=/cache/hf
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.9.5 /uv /usr/local/bin/uv
RUN uv pip install --index-url https://download.pytorch.org/whl/cu130 torch==2.14.1 torchvision
RUN uv pip install docling==2.155.0
```

- Install PyTorch from the [CUDA 13.0 index](https://download.pytorch.org/whl/cu130) **before** Docling, so `uv` keeps the `+cu130` build (`uv pip list | grep torch`).
- No `nvidia/cuda` base needed: the wheels carry the CUDA libraries; the driver comes from the host. CUDA 13.0 wheels run on the 13.2 driver ([CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/)).
- `libgl1` and `libglib2.0-0` are needed by OpenCV.
- In Compose the GPU goes in [`deploy.resources.reservations.devices`](https://docs.docker.com/compose/how-tos/gpu-support/) (`nvidia`, `capabilities: [gpu]`); the test used the equivalent `docker run --gpus all`.

## Minimal code ([Docling GPU page](https://docling-project.github.io/docling/usage/gpu/))

```python
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

options = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
options.accelerator_options = AcceleratorOptions(device=AcceleratorDevice.CUDA)
converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
markdown = converter.convert("work.pdf").document.export_to_markdown()
```

Proof of GPU use: the log shows `Accelerator device: 'cuda:0'`.

## Results

| Run | Pages | Time | Pages/s | Memory |
|---|---|---|---|---|
| GPU, first run (downloads models, ~9 s) | 185 | 48.7 s | 3.8 | — |
| **GPU, cached models** | 185 | 33.3 s | **5.6** | 1.4 GiB in PyTorch; ~2 GiB more on the card, peaks of 93% use |
| CPU, cached models | 185 | 167.8 s | 1.1 | — |

GPU 5× faster than CPU (the official page reports 4.2 p/s on an RTX 5070 without OCR); 2.4 to 16 p/s per work, table-heavy works slowest; the whole corpus (~24k pages) ≈ 75 min on GPU vs 6 h on CPU.

## Watch out

1. **Section headings are unreliable:** "1 INTRODUÇÃO" glued to the paragraph in one work; captions ("Figura 6 - …", "Fonte: …") and even a long sentence became headings; the conclusion heading missing in 2 of 3. This is why the extraction base became the table of contents and numbered headings (`pdf_extraction/`).
2. **Large tables** may hit the decode limit (`hit the 1024-step decode limit`); the text is kept in a single cell. Harmless for topics.
3. **Models** go in a volume (`HF_HOME=/cache/hf`); after the first run use `HF_HUB_OFFLINE=1`.
4. **Image size** 10.1 GB, almost all PyTorch with CUDA; only in the worker's `gpu` profile.
5. **First conversion is slower** (model load): create the `DocumentConverter` once per batch.
6. **OCR off:** TEDE PDFs have text. If ever needed, RapidOCR on the GPU (`docling[onnxruntime]`).

## How to repeat

Build the image above, mount an `in/` folder with PDFs and a volume for `/cache/hf`, run the minimal code with `--gpus all`, compare the log and the table.
