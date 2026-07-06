#!/usr/bin/env bash
set -euo pipefail
MODEL_DIR="${MODEL_DIR:-./models}"
mkdir -p "$MODEL_DIR"

pip show huggingface_hub >/dev/null 2>&1 || pip install -q "huggingface_hub[cli]"

echo "Downloading Llama-3.2-3B-Instruct (Q4_0_4_8, Arm-optimized)..."
huggingface-cli download bartowski/Llama-3.2-3B-Instruct-GGUF \
  --include "*Q4_0_4_8.gguf" --local-dir "$MODEL_DIR"

echo "Downloading Qwen2.5-Coder-1.5B-Instruct (Q4_0_4_8)..."
huggingface-cli download bartowski/Qwen2.5-Coder-1.5B-Instruct-GGUF \
  --include "*Q4_0_4_8.gguf" --local-dir "$MODEL_DIR"

echo "Downloading nomic-embed-text-v1.5 (Q8_0)..."
huggingface-cli download nomic-ai/nomic-embed-text-v1.5-GGUF \
  --include "*Q8_0.gguf" --local-dir "$MODEL_DIR"

echo "Done. Models in $MODEL_DIR:"
ls -lh "$MODEL_DIR"/*.gguf
