#!/usr/bin/env bash
# Full reproduction: build items, run both local judges (all four framings), score.
# About 1.3 h (1.7B) + 6 h (8B) on a 4-core CPU; faster with a GPU build of llama-cpp-python.
set -e
cd "$(dirname "$0")/.."
python src/build_items.py
python scripts/fetch_models.py
python src/judge.py --name qwen3-1.7b --backend llamacpp --model models/qwen3-1.7b-q8_0.gguf
python src/judge.py --name qwen3-8b  --backend llamacpp --model models/qwen3-8b-q4_k_m.gguf
python src/score.py
