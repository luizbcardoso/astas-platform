# 06 Infraestrutura: Docker e GPU

Data: 2026-11-29. Máquina: i7-13700, RTX A4000 com 16 GB (driver 597.16), WSL2 Ubuntu 26.04.

## Situação em 2026-11-29

| Item | Situação |
|---|---|
| Docker Engine | 29.10.1 (`docker-ce`), serviço ativo dentro do WSL |
| Docker Compose | v5.8.1 |
| Usuário `lb` no grupo `docker` | sim, mas a sessão aberta antes da instalação ainda não tem o grupo: precisa sair e entrar de novo no WSL (`wsl --shutdown` no Windows, ou abrir um terminal novo) |
| GPU no WSL | `nvidia-smi` funciona fora do container |
| NVIDIA Container Toolkit | 1.20.2, instalado em 2026-11-30 com `nvidia-ctk runtime configure` e `nvidia-ctk cdi generate` |

## Comandos (precisam de sudo; o Luiz roda)

Fonte: guia oficial de instalação do NVIDIA Container Toolkit (https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), consultado em 2026-11-29.

```bash
# 1. pré-requisitos
sudo apt-get update && sudo apt-get install -y --no-install-recommends ca-certificates curl gnupg2

# 2. repositório da NVIDIA
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg \
  && curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

# 3. instalar (versão fixada pelo guia)
sudo apt-get update
export NVIDIA_CONTAINER_TOOLKIT_VERSION=1.20.2-1
sudo apt-get install -y \
  nvidia-container-toolkit=${NVIDIA_CONTAINER_TOOLKIT_VERSION} \
  nvidia-container-toolkit-base=${NVIDIA_CONTAINER_TOOLKIT_VERSION} \
  libnvidia-container-tools=${NVIDIA_CONTAINER_TOOLKIT_VERSION} \
  libnvidia-container1=${NVIDIA_CONTAINER_TOOLKIT_VERSION}

# 4. ligar o runtime ao Docker e reiniciar
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Depois, num terminal novo (para o grupo `docker` valer):

```bash
docker run --rm --gpus all ubuntu nvidia-smi
```

Se esse comando mostrar a A4000, a GPU funciona dentro dos containers e a etapa 2 pode começar.

**Resultado (2026-11-30):** o container viu a RTX A4000 com 16.376 MiB, driver 597.16 e CUDA 13.2. A tentativa anterior, sem o toolkit, dava `failed to discover GPU vendor from CDI: no known GPU vendor found`: o Docker 29 procura a GPU pela especificação CDI, que só existe depois de `nvidia-ctk cdi generate`.

**Ollama a partir de um container:** `http://host.docker.internal:11434`, com `--add-host=host.docker.internal:host-gateway` (no Compose, `extra_hosts`). Testado: respondeu com a versão 0.33.3.

**Docker Desktop:** também está instalado no Windows, mas fica fechado e sem integração com o WSL. O Docker usado é o Engine 29.10.1 dentro do WSL.

## Ollama

Em 2026-11-29 o serviço passou a escutar em `0.0.0.0:11434` (override `OLLAMA_HOST` no systemd), para que os containers alcancem o Ollama. O Ollama roda fora do Docker, no próprio WSL , já com `qwen3:14b`. O worker dentro do container acessa o Ollama pelo endereço do host. Os detalhes ficam para a etapa 2.

## Limpeza de disco (2026-11-29)

O WSL fica num `ext4.vhdx` no C: do Windows. O arquivo tinha 156 GB, enquanto o WSL usava 134 GB, e o C: estava com 94% ocupados.

| Item apagado | Tamanho |
|---|---|
| Cache do pip e do uv | cerca de 7 GB efetivos |
| Modelo Phi-3-mini (sem uso) | 7,2 GB |
| Modelo DeepSeek-OCR (superado por modelos menores; ver etapa 4) | 6,3 GB |

Depois da limpeza o WSL passou de 134 para 113 GB usados.

Antes de apagar, conferimos que nenhum desses modelos usava a pasta `blobs` compartilhada do cache do Hugging Face. Os projetos pessoais ficaram intactos.

Em 2026-11-30 o Luiz liberou espaço do lado do Windows: o C: passou de 34 GB para 92 GB livres. O `--set-sparse true` foi **recusado** pelo WSL ("suporte ao VHD esparso desabilitado devido à possível corrupção de dados"), e não forçamos com `--allow-unsafe`. O vhdx continua com 155,6 GB, mas não é urgente. Se for preciso, a compactação segura é feita com o WSL desligado, pelo `diskpart` (`select vdisk file=...`, `attach vdisk readonly`, `compact vdisk`, `detach vdisk`).

O C: só recupera o espaço depois de compactar o vhdx, num PowerShell de administrador no Windows: `wsl --shutdown` e depois `wsl --manage <distro> --set-sparse true`.
