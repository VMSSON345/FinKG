#!/usr/bin/env bash
# Start the web demo (D64) on this laptop, from Git Bash at the repo root:
#   bash scripts/run_demo.sh            # then open http://localhost:8000
#   NO_LLM=1 bash scripts/run_demo.sh   # without llama-server (DSL typed by hand)
# Needs Docker Desktop running and the image finhrm-demo:0.1 (docker build -t finhrm-demo:0.1 -f docker/Dockerfile.demo docker).
# Stop with Ctrl-C (the container), then close llama-server (its window / `taskkill //IM llama-server.exe //F`).
# Files kept outside this repo can be passed as environment variables, e.g. to reuse another checkout:
#   LLAMA=D:/path/llama-server.exe MODEL=D:/path/Qwen3-8B-Q4_K_M.gguf ULTRA_DIR=D:/path/ULTRA bash scripts/run_demo.sh
set -euo pipefail
cd "$(dirname "$0")/.."
LLAMA="${LLAMA:-data/tools/llama.cpp-b12121/llama-server.exe}"
MODEL="${MODEL:-data/models/Qwen3-8B-GGUF/Qwen3-8B-Q4_K_M.gguf}"
ULTRA_DIR="${ULTRA_DIR:-}"   # ULTRA checkout; default: the submodule third_party/ultra
LOG="data/llama-server.log"
B2="models/b2_finkg/best.pt"   # prediction-tier checkpoint (B2 of job03a, trained on FinKG v1)
PORT="${PORT:-8000}"

if [ -z "${NO_LLM:-}" ]; then
  if curl -s "http://127.0.0.1:8080/health" | grep -q ok; then
    echo "-- llama-server already running"
  else
    echo "-- starting llama-server (Qwen3-8B Q4_K_M, GPU) in the background; log: $LOG"
    "$LLAMA" -m "$MODEL" -ngl 99 -c 8192 -np 1 --host 127.0.0.1 --port 8080 --jinja > "$LOG" 2>&1 &
    for i in $(seq 1 90); do
      curl -s "http://127.0.0.1:8080/health" | grep -q ok && break
      sleep 2
    done
    curl -s "http://127.0.0.1:8080/health" | grep -q ok && echo "-- llama-server ready" || echo "WARN: llama-server not ready; the page still runs typed DSL"
  fi
fi

ULTRA_MOUNT=()
if [ -n "$ULTRA_DIR" ]; then
  ULTRA_MOUNT=(-v "$ULTRA_DIR":/workspace/third_party/ultra)
elif [ ! -f third_party/ultra/ultra/__init__.py ]; then
  echo "ERROR: ULTRA not found: add the submodule (README) or set ULTRA_DIR"; exit 1
fi

echo "-- starting the demo container on http://localhost:$PORT (first start loads the KG and B2, about 1 minute)"
MSYS_NO_PATHCONV=1 docker run --rm --init --gpus all --shm-size=4g -p "127.0.0.1:$PORT:8000" \
  --add-host=host.docker.internal:host-gateway \
  -v "$(pwd -W 2>/dev/null || pwd)":/workspace "${ULTRA_MOUNT[@]}" -v finhrm-cache:/cache -w /workspace finhrm-demo:0.1 \
  python scripts/demo_server.py --port 8000 --llm http://host.docker.internal:8080 \
    -c configs/exp/job03a_gnnqe.yaml --dataset FinReflectKGSubLogicalQuery --data_root /workspace/data/finreflectkg_sub \
    --gpus "[0]" --num_rel 34 --valid_split configs/eval/finreflectkg_sub_v1_valid_split.json --qe_ckpt "/workspace/$B2"
