# 05 Ambiente

Situação em 2026-11-30.

| Item | Situação |
|---|---|
| Máquina | Intel Core i7-13700, NVIDIA RTX A4000 de 16 GB (driver 597.16, CUDA 13.2) |
| Sistema | WSL2, Ubuntu 26.04, 15 GB de RAM |
| Docker | Engine 29.10.1 dentro do WSL (não o Docker Desktop), Compose v5.8.1 |
| GPU em container | [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) 1.20.2, com [especificação CDI](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/cdi-support.html) gerada. `docker run --rm --gpus all ubuntu nvidia-smi` mostra a A4000 |
| Ollama | 0.33.3, escutando em `0.0.0.0:11434` (`OLLAMA_HOST`, ver [FAQ](https://docs.ollama.com/faq)). Sem `num_ctx`, o contexto padrão com menos de 24 GiB de VRAM é de 4K tokens ([Context length](https://docs.ollama.com/context-length)), por isso o projeto passa `num_ctx` explícito em toda chamada (padrão 16.384 do `.env`; a estratégia S4 usa 32.768). De dentro dos containers: `host.docker.internal:11434` (`extra_hosts: host-gateway`). Modelos: `qwen3:14b` e `gemma4:e4b` |
| Modelos em cache | [BGE-M3](https://huggingface.co/BAAI/bge-m3) e [SPECTER2](https://huggingface.co/allenai/specter2) no cache do Hugging Face. O classificador OpenAlex v2 está em `astas-topicmodel/external` (somente leitura) |
| Dados de partida | `data/seed/`: 282 PDFs com `pdf_sha256.txt` e os 244 Markdown do Artigo 2, fora do git |
| Disco | O WSL tem 843 GB livres. O C: tem 92 GB livres. O VHD esparso foi recusado pelo WSL (risco de corrupção) e não foi forçado |
| Node e Python | Node 26, npm 11. O worker usa Python 3.12 na imagem Docker |
