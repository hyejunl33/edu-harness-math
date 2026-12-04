"""Shared runtime factory with automatic Mac mini / HF adapter & LLM endpoint binding."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from edu_harness.harness.orchestrator import LessonHarness
from edu_harness.ml.critic_model import PedagogicalCritic
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import MetricContrastiveAdapter
from edu_harness.rag.retriever import CorpusChunk, EduRetriever, load_combined_corpus

_DEFAULT_AIHUB = Path(__file__).resolve().parents[2] / "data" / "corpus" / "aihub_71855_math_sample.json"


@dataclass(frozen=True)
class EduRuntime:
    """Bundled runtime components ready for inference, Mac mini FT adapters, and benchmarking."""

    chunks: list[CorpusChunk]
    base_retriever: EduRetriever
    ft_retriever: EduRetriever
    critic: PedagogicalCritic
    harness: LessonHarness
    retriever_backend: str
    critic_backend: str
    generator_backend: str

    def status_dict(self) -> dict[str, object]:
        return {
            "retriever_backend": self.retriever_backend,
            "critic_backend": self.critic_backend,
            "generator_backend": self.generator_backend,
            "corpus_total": len(self.chunks),
            "aihub_71855_count": sum(1 for c in self.chunks if c.category == "aihub_71855"),
            "llm_base_url": os.getenv("OPENAI_BASE_URL", "") or "local-synthesizer",
        }


def build_edu_runtime(
    corpus_path: str | Path,
    aihub_path: str | Path | None = _DEFAULT_AIHUB,
    epochs: int = 80,
    max_iterations: int = 3,
) -> EduRuntime:
    """Construct Base Retriever, FT Retriever (LoRA or InfoNCE), Critic, and LessonHarness.

    Environment variables for Mac mini / GPU fine-tuned checkpoints:
    - EDU_RETRIEVER_ADAPTER: path to PEFT LoRA retriever adapter directory
    - EDU_RETRIEVER_BASE_MODEL: base HF model id (default: google/embeddinggemma-2)
    - EDU_CRITIC_ADAPTER: path to QLoRA/LoRA critic adapter directory
    - OPENAI_API_KEY / OPENAI_BASE_URL / OPENAI_MODEL: live or Mac mini MLX/Ollama LLM server
    """
    chunks = load_combined_corpus(corpus_path, aihub_path)
    base_retriever = EduRetriever(chunks)

    ret_adapter_dir = os.getenv("EDU_RETRIEVER_ADAPTER", "").strip()
    if ret_adapter_dir and Path(ret_adapter_dir).exists():
        from edu_harness.ml.train_retriever_lora import LoRARetrieverEmbedder

        ret_base = os.getenv("EDU_RETRIEVER_BASE_MODEL", "google/embeddinggemma-2")
        embedder = LoRARetrieverEmbedder(ret_adapter_dir, base_model_name=ret_base)
        ft_retriever = EduRetriever(chunks, dense_embed_fn=embedder.embed_texts, dense_weight=0.75)
        retriever_backend = f"lora:{Path(ret_adapter_dir).name}"
    else:
        train_ex, _ = build_contrastive_dataset(corpus_path)
        adapter = MetricContrastiveAdapter.fit(train_ex, chunks, epochs=epochs)
        ft_retriever = EduRetriever(chunks, dense_embed_fn=adapter.embed_texts, dense_weight=0.70)
        retriever_backend = "cpu_infonce_adapter"

    critic_adapter_dir = os.getenv("EDU_CRITIC_ADAPTER", "").strip()
    if critic_adapter_dir and Path(critic_adapter_dir).exists():
        critic = PedagogicalCritic.fit_from_dataset(qlora_adapter_dir=critic_adapter_dir)
        critic_backend = f"qlora:{Path(critic_adapter_dir).name}"
    else:
        critic = PedagogicalCritic.fit_from_dataset()
        critic_backend = "learned_rubric_critic+hwp_audit"

    harness = LessonHarness(retriever=ft_retriever, critic=critic, max_iterations=max_iterations)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip()
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    generator_backend = (
        f"llm:{model_name}@{base_url or 'openai'}" if api_key else "grounded_pedagogical_synthesizer"
    )

    return EduRuntime(
        chunks=chunks,
        base_retriever=base_retriever,
        ft_retriever=ft_retriever,
        critic=critic,
        harness=harness,
        retriever_backend=retriever_backend,
        critic_backend=critic_backend,
        generator_backend=generator_backend,
    )
