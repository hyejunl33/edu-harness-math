#!/usr/bin/env bash
# Launch EduHarness ML Inference Worker on Mac mini (Apple Silicon 32GB).
# Serves fine-tuned EmbeddingGemma-2 LoRA (/v1/embeddings) & Qwen3-4B MLX LoRA Critic (/v1/critic/score).
set -euo pipefail

cd "$(dirname "$0")/.."
export EDU_RETRIEVER_ADAPTER="${EDU_RETRIEVER_ADAPTER:-models/checkpoints/retriever-lora}"
export EDU_RETRIEVER_BASE_MODEL="${EDU_RETRIEVER_BASE_MODEL:-google/embeddinggemma-2}"
export EDU_CRITIC_MLX_MODEL="${EDU_CRITIC_MLX_MODEL:-mlx-community/Qwen3-4B-Instruct-2507-4bit}"
export EDU_CRITIC_MLX_ADAPTER="${EDU_CRITIC_MLX_ADAPTER:-models/checkpoints/critic-mlx-lora}"
PORT="${PORT:-8095}"

exec .venv/bin/uvicorn edu_harness.ml.mac_model_server:app --host 0.0.0.0 --port "${PORT}"
