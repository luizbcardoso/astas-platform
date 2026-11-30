# 05 Ambiente

Situação em 2026-11-30.

| Item | Situação |
|---|---|
| Máquina | Intel Core i7-13700, NVIDIA RTX A4000 de 16 GB (driver 597.16, CUDA 13.2) |
| Sistema | WSL2, Ubuntu 26.04, 15 GB de RAM |
| Docker | Engine 29.10.1 dentro do WSL (não o Docker Desktop), Compose v5.8.1 |
| GPU em container | NVIDIA Container Toolkit 1.20.2, com especificação CDI gerada. `docker run --rm --gpus all ubuntu nvidia-smi` mostra a A4000 |
| Ollama | 0.33.3, escutando em `0.0.0.0:11434`. De dentro dos containers: `host.docker.internal:11434` (`extra_hosts: host-gateway`). Modelos: `qwen3:14b` e `gemma4:e4b` |
| Modelos em cache | BGE-M3 e SPECTER2 no cache do Hugging Face. O classificador OpenAlex v2 está em `astas-topicmodel/external` (somente leitura) |
| Dados de partida | `data/seed/`: 282 PDFs com `pdf_sha256.txt` e os 244 Markdown do Artigo 2, fora do git |
| Disco | O WSL tem 843 GB livres. O C: tem 92 GB livres. O VHD esparso foi recusado pelo WSL (risco de corrupção) e não foi forçado |
| Node e Python | Node 26, npm 11. O worker usa Python 3.12 na imagem Docker |
