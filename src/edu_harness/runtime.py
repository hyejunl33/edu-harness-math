"""Shared runtime factory for FT-RAG (Pedagogy + AI-Hub 71855), Critic, and LessonHarness."""

from __future__ import annotations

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
    """Bundled runtime components ready for inference and benchmarking."""

    chunks: list[CorpusChunk]
    base_retriever: EduRetriever
    ft_retriever: EduRetriever
    critic: PedagogicalCritic
    harness: LessonHarness


def build_edu_runtime(
    corpus_path: str | Path,
    aihub_path: str | Path | None = _DEFAULT_AIHUB,
    epochs: int = 80,
    max_iterations: int = 3,
) -> EduRuntime:
    """Construct Base Retriever, Contrastive-FT Retriever, Critic, and LessonHarness."""
    chunks = load_combined_corpus(corpus_path, aihub_path)
    train_ex, _ = build_contrastive_dataset(corpus_path)
    adapter = MetricContrastiveAdapter.fit(train_ex, chunks, epochs=epochs)
    base_retriever = EduRetriever(chunks)
    ft_retriever = EduRetriever(chunks, dense_embed_fn=adapter.embed_texts, dense_weight=0.70)
    critic = PedagogicalCritic.fit_from_dataset()
    harness = LessonHarness(retriever=ft_retriever, critic=critic, max_iterations=max_iterations)
    return EduRuntime(
        chunks=chunks,
        base_retriever=base_retriever,
        ft_retriever=ft_retriever,
        critic=critic,
        harness=harness,
    )
