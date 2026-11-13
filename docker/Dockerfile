# Model environment "finhrm": PyTorch 2.4 + CUDA 12.1 + PyG 2.5 + ULTRA.
#
# The devel base image is needed because ULTRA JIT-compiles its rspmm CUDA kernel
# with nvcc on first use (cached in TORCH_EXTENSIONS_DIR, mount a volume to keep it).
#
# Build (from repo root):
#   docker build -t finhrm:0.1 -f docker/Dockerfile docker
# Run (repo mounted at /workspace, GPU visible):
#   docker run --rm -it --gpus all --shm-size=4g \
#     -v "$PWD":/workspace -v finhrm-cache:/cache finhrm:0.1 bash
#
# TORCH_CUDA_ARCH_LIST is left unset on purpose: the JIT build then targets the GPU
# actually present (RTX 4060 = sm_89 locally, unknown on the advisor's server).

FROM pytorch/pytorch:2.4.1-cuda12.1-cudnn9-devel

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1 \
    TORCH_EXTENSIONS_DIR=/cache/torch_extensions \
    HF_HOME=/cache/huggingface

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ninja-build \
 && rm -rf /var/lib/apt/lists/*

COPY requirements-finhrm.txt /tmp/requirements-finhrm.txt
RUN pip install torch_scatter==2.1.2 -f https://data.pyg.org/whl/torch-2.4.0+cu121.html \
 && pip install -r /tmp/requirements-finhrm.txt

# Fail the build early if the stack does not import or versions drift.
RUN python -c "import torch, torch_geometric, torch_scatter; \
assert torch.__version__.startswith('2.4.'), torch.__version__; \
assert torch_geometric.__version__.startswith('2.5.'), torch_geometric.__version__; \
print(torch.__version__, torch.version.cuda, torch_geometric.__version__, torch_scatter.__version__)"

WORKDIR /workspace
ENV PYTHONPATH=/workspace/src:/workspace/third_party/ultra
