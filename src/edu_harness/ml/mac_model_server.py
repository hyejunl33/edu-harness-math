"""Dedicated ML inference server to run ONLY on Mac mini (Apple Silicon 32GB).

Serves fine-tuned Retriever embeddings (`/v1/embeddings`) and Critic scoring (`/v1/critic/score`)
over LAN so lightweight dev laptops never load PyTorch or model weights into memory.

Usage on Mac mini:
    EDU_RETRIEVER_ADAPTER=models/checkpoints/retriever-lora \
    EDU_CRITIC_ADAPTER=models/checkpoints/critic-qlora \
    uvicorn edu_harness.ml.mac_model_server:app --host 0.0.0.0 --port 8090
"""

from __future__ import annotations

import os
from dataclasses import asdict
from functools import lru_cache

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="EduHarness Mac mini ML Inference Server", version="0.1.0")


class EmbedRequest(BaseModel):
    texts: list[str]


class CriticRequest(BaseModel):
    lesson_text: str


@lru_cache(maxsize=1)
def _load_embedder():
    from edu_harness.ml.train_retriever_lora import LoRARetrieverEmbedder

    adapter_dir = os.environ["EDU_RETRIEVER_ADAPTER"]
    base_model = os.getenv("EDU_RETRIEVER_BASE_MODEL", "google/embeddinggemma-2")
    return LoRARetrieverEmbedder(adapter_dir, base_model_name=base_model)


@lru_cache(maxsize=1)
def _load_critic():
    from edu_harness.ml.train_critic_qlora import QLoRACriticBackend

    adapter_dir = os.environ["EDU_CRITIC_ADAPTER"]
    base_model = os.getenv("EDU_CRITIC_BASE_MODEL", "Qwen/Qwen3-4B-Instruct-2507")
    return QLoRACriticBackend(adapter_dir, base_model_name=base_model)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "role": "mac-mini-ml-worker"}


@app.post("/v1/embeddings")
def embed(req: EmbedRequest) -> dict:
    emb = _load_embedder().embed_texts(req.texts)
    return {"embeddings": emb.tolist()}


@app.post("/v1/critic/score")
def score_critic(req: CriticRequest) -> dict:
    ev = _load_critic().score(req.lesson_text)
    return asdict(ev)
