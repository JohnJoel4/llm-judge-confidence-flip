#!/usr/bin/env bash
# Reproduce every run in the paper. Primary judges: qwen3-1.7b (llama.cpp, CPU) and qwen3-8b (Ollama, GPU).
set -e
cd "$(dirname "$0")/.."
OLLAMA=${OLLAMA:-http://127.0.0.1:11434}
python src/build_items.py
python scripts/fetch_models.py
python src/judge.py --name qwen3-1.7b --backend llamacpp --model models/qwen3-1.7b-q8_0.gguf
for spec in "qwen3-8b-gpu qwen3:8b" "qwen3-8b-gpu-rep qwen3:8b" "qwen3.5-9b qwen3.5:9b-q4_K_M" \
            "qwen3.5-4b qwen3.5:4b-q4_K_M" "gemma4-e2b gemma4:e2b-it-q4_K_M" "granite4.2-3b granite4.2:3b-q4_K_M"; do
  set -- $spec
  python src/judge.py --name "$1" --backend ollama --model "$2" --base-url "$OLLAMA"
done
python src/score.py
