"""Dedicated ML inference server to run ONLY on Mac mini (Apple Silicon 32GB).

Serves fine-tuned Retriever embeddings (`/v1/embeddings`) and fine-tuned Critic scoring
(`/v1/critic/score`, supporting both Apple Silicon MLX LoRA and PyTorch QLoRA adapters)
over LAN so lightweight dev laptops never load PyTorch/MLX weights into memory.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict
from functools import lru_cache

from fastapi import FastAPI
from pydantic import BaseModel

from edu_harness.ml.critic_model import CriticEvaluation, CriticScores

app = FastAPI(title="EduHarness Mac mini ML Inference Server", version="0.2.0")


class EmbedRequest(BaseModel):
    texts: list[str]


class CriticRequest(BaseModel):
    lesson_text: str


class MLXCriticBackend:
    """Apple Silicon native MLX LoRA Critic inference wrapper."""

    def __init__(self, model_name: str, adapter_path: str | None = None) -> None:
        from mlx_lm import load

        self.model_name = model_name
        self.adapter_path = adapter_path
        self.model, self.tokenizer = load(model_name, adapter_path=adapter_path)

    def score(self, lesson_text: str) -> CriticEvaluation:
        from mlx_lm import generate

        messages = [
            {
                "role": "system",
                "content": (
                    "당신은 초등 전 교과 배움중심수업안(40분, 발문 17~18개, 판서 3등분, 배움확인 우수·수행·노력)과 "
                    "구체적 조작기·브루너 EIS 발달적합성을 평가하는 교육학 Critic 모델이다. "
                    "반드시 {\"scores\":{\"curriculum_alignment\":1~5,\"developmental_appropriateness\":1~5,"
                    "\"eis_progression\":1~5,\"lesson_format_compliance\":1~5},\"overall_score\":숫자,"
                    "\"passed\":true|false,\"feedback\":[\"...\"]} JSON만 출력하라."
                ),
            },
            {"role": "user", "content": lesson_text[:2800]},
        ]
        prompt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        raw = generate(
            self.model,
            self.tokenizer,
            prompt=prompt,
            max_tokens=280,
            verbose=False,
        )
        match = re.search(r"\{[\s\S]*\}", raw)
        if not match:
            raise ValueError(f"MLX Critic did not return JSON: {raw[:200]}")
        parsed = json.loads(match.group(0))
        sc = parsed.get("scores", {})
        c_align = int(max(1, min(5, round(float(sc.get("curriculum_alignment", 4))))))
        dev_app = int(max(1, min(5, round(float(sc.get("developmental_appropriateness", 4))))))
        eis_prg = int(max(1, min(5, round(float(sc.get("eis_progression", 4))))))
        fmt_cmp = int(max(1, min(5, round(float(sc.get("lesson_format_compliance", 4))))))
        overall = round((c_align + dev_app + eis_prg + fmt_cmp) / 4.0, 2)
        passed = bool(parsed.get("passed", overall >= 4.0))
        fb = [str(x) for x in parsed.get("feedback", [])] or [
            "MLX Fine-Tuned Critic 모델 검증 완료."
        ]
        return CriticEvaluation(
            scores=CriticScores(
                curriculum_alignment=c_align,
                developmental_appropriateness=dev_app,
                eis_progression=eis_prg,
                lesson_format_compliance=fmt_cmp,
            ),
            overall_score=overall,
            passed=passed,
            feedback=fb,
            model_source=f"mlx_lora_critic:{self.model_name}",
        )


@lru_cache(maxsize=1)
def _load_embedder():
    from edu_harness.ml.train_retriever_lora import LoRARetrieverEmbedder

    adapter_dir = os.environ["EDU_RETRIEVER_ADAPTER"]
    base_model = os.getenv("EDU_RETRIEVER_BASE_MODEL", "google/embeddinggemma-2")
    return LoRARetrieverEmbedder(adapter_dir, base_model_name=base_model)


@lru_cache(maxsize=1)
def _load_critic():
    mlx_model = os.getenv("EDU_CRITIC_MLX_MODEL", "").strip()
    mlx_adapter = os.getenv("EDU_CRITIC_MLX_ADAPTER", "").strip() or None
    if mlx_model:
        return MLXCriticBackend(mlx_model, adapter_path=mlx_adapter)

    from edu_harness.ml.train_critic_qlora import QLoRACriticBackend

    adapter_dir = os.environ["EDU_CRITIC_ADAPTER"]
    base_model = os.getenv("EDU_CRITIC_BASE_MODEL", "Qwen/Qwen3-4B-Instruct-2507")
    return QLoRACriticBackend(adapter_dir, base_model_name=base_model)


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "role": "mac-mini-m6-ml-worker",
        "retriever_base": os.getenv("EDU_RETRIEVER_BASE_MODEL", "google/embeddinggemma-2"),
        "critic_backend": os.getenv("EDU_CRITIC_MLX_MODEL", "") or os.getenv("EDU_CRITIC_BASE_MODEL", ""),
    }


@app.post("/v1/embeddings")
def embed(req: EmbedRequest) -> dict:
    emb = _load_embedder().embed_texts(req.texts)
    return {"embeddings": emb.tolist()}


@app.post("/v1/critic/score")
def score_critic(req: CriticRequest) -> dict:
    ev = _load_critic().score(req.lesson_text)
    return asdict(ev)
