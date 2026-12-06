"""Zero-overhead HTTP clients for offloading Retriever & Critic inference to Mac mini (32GB)."""

from __future__ import annotations

import json
import urllib.request
from typing import Sequence

import numpy as np

from edu_harness.ml.critic_model import CriticEvaluation, CriticScores


class RemoteEmbedderClient:
    """Calls Mac mini `/v1/embeddings` over LAN — zero local torch/model RAM usage."""

    def __init__(self, endpoint_url: str, timeout: int = 90) -> None:
        self.endpoint_url = endpoint_url.rstrip("/")
        self.timeout = timeout

    def embed_texts(self, texts: Sequence[str]) -> np.ndarray:
        payload = json.dumps({"texts": list(texts)}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.endpoint_url}/v1/embeddings",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return np.asarray(data["embeddings"], dtype=np.float32)


class RemoteCriticClient:
    """Calls Mac mini `/v1/critic/score` over LAN — zero local LLM RAM usage."""

    def __init__(self, endpoint_url: str, timeout: int = 45) -> None:
        self.endpoint_url = endpoint_url.rstrip("/")
        self.timeout = timeout

    def score(self, lesson_text: str) -> CriticEvaluation:
        payload = json.dumps({"lesson_text": lesson_text}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.endpoint_url}/v1/critic/score",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            parsed = json.loads(resp.read().decode("utf-8"))
        sc = parsed["scores"]
        return CriticEvaluation(
            scores=CriticScores(
                curriculum_alignment=int(sc["curriculum_alignment"]),
                developmental_appropriateness=int(sc["developmental_appropriateness"]),
                eis_progression=int(sc["eis_progression"]),
                lesson_format_compliance=int(sc["lesson_format_compliance"]),
            ),
            overall_score=float(parsed["overall_score"]),
            passed=bool(parsed["passed"]),
            feedback=[str(x) for x in parsed.get("feedback", [])],
            model_source=str(parsed.get("model_source", "mac_mini_remote_critic")),
        )
