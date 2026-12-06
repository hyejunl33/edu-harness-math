"""Shared runtime factory prioritizing remote Mac mini HTTP ML offload (zero local model RAM)."""

from __future__ import annotations

import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from edu_harness.harness.orchestrator import LessonHarness
from edu_harness.ml.critic_model import PedagogicalCritic
from edu_harness.ml.remote_clients import RemoteCriticClient, RemoteEmbedderClient
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import MetricContrastiveAdapter
from edu_harness.rag.retriever import CorpusChunk, EduRetriever, load_combined_corpus

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_CORPUS_DIR = _PROJECT_ROOT / "data" / "corpus"
_DEFAULT_AIHUB = _CORPUS_DIR / "aihub_71855_math_sample.json"
_DEFAULT_MULTISUBJECT = _CORPUS_DIR / "curriculum_multisubject_2022.jsonl"
_DEFAULT_PRIMARY_SOURCES = _CORPUS_DIR / "primary_sources_ingested.jsonl"


def _autoload_dotenv() -> None:
    """Load project-root .env into os.environ (without overwriting explicit env vars)."""
    if os.getenv("EDU_DISABLE_DOTENV") == "1":
        return
    env_file = _PROJECT_ROOT / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v:
            os.environ.setdefault(k, v)


def _mac_worker_reachable(url: str) -> bool:
    try:
        with urllib.request.urlopen(f"{url.rstrip('/')}/health", timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False


@dataclass(frozen=True)
class EduRuntime:
    """Bundled runtime components ready for remote Mac mini inference or local lightweight dev."""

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
            "llm_base_url": os.getenv("EDU_OPENCODE_MODEL", "") or os.getenv("OPENAI_BASE_URL", "") or "local-synthesizer",
            "mac_ml_url": os.getenv("EDU_MAC_ML_URL", "") or "off",
        }


def build_edu_runtime(
    corpus_path: str | Path,
    aihub_path: str | Path | None = _DEFAULT_AIHUB,
    epochs: int = 80,
    max_iterations: int = 3,
) -> EduRuntime:
    """Construct runtime with zero-RAM remote Mac mini offload when EDU_MAC_ML_URL is set.

    Offload priority (prevents OOM on non-GPU dev laptops):
    1. EDU_MAC_ML_URL (e.g. http://192.168.0.15:8090): calls Mac mini ML worker via HTTP.
    2. EDU_RETRIEVER_ADAPTER / EDU_CRITIC_ADAPTER: local GPU/MPS checkpoints (use on Mac mini).
    3. Lightweight CPU NumPy/scikit-learn dev surrogate (<20MB RAM).
    """
    _autoload_dotenv()
    extra_paths = [p for p in (_DEFAULT_MULTISUBJECT, _DEFAULT_PRIMARY_SOURCES) if p.exists()]
    chunks = load_combined_corpus(corpus_path, aihub_path, extra_jsonl_paths=extra_paths)
    base_retriever = EduRetriever(chunks)

    mac_ml_url = os.getenv("EDU_MAC_ML_URL", "").strip()
    mac_online = bool(mac_ml_url and _mac_worker_reachable(mac_ml_url))
    ret_adapter_dir = os.getenv("EDU_RETRIEVER_ADAPTER", "").strip()
    if mac_online:
        remote_emb = RemoteEmbedderClient(mac_ml_url)
        ft_retriever = EduRetriever(chunks, dense_embed_fn=remote_emb.embed_texts, dense_weight=0.75)
        retriever_backend = f"mac_remote_embeddinggemma2_lora:{mac_ml_url}"
    elif ret_adapter_dir and Path(ret_adapter_dir).exists():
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
    if mac_online:
        critic = PedagogicalCritic.fit_from_dataset()
        critic._qlora_backend = RemoteCriticClient(mac_ml_url)
        critic_backend = f"mac_remote_qwen3_mlx_lora:{mac_ml_url}"
    elif critic_adapter_dir and Path(critic_adapter_dir).exists():
        critic = PedagogicalCritic.fit_from_dataset(qlora_adapter_dir=critic_adapter_dir)
        critic_backend = f"qlora:{Path(critic_adapter_dir).name}"
    else:
        critic = PedagogicalCritic.fit_from_dataset()
        critic_backend = "learned_rubric_critic+hwp_audit"

    harness = LessonHarness(retriever=ft_retriever, critic=critic, max_iterations=max_iterations)
    opencode_model = os.getenv("EDU_OPENCODE_MODEL", "").strip()
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip()
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    if opencode_model:
        generator_backend = f"opencode-go:{opencode_model}"
    elif api_key:
        generator_backend = f"llm:{model_name}@{base_url or 'openai'}"
    else:
        generator_backend = "grounded_pedagogical_synthesizer"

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
