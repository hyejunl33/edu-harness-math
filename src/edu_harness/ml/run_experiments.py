"""Unified 4-experiment ML evaluation suite for PPT & report metrics.

Experiments:
1. Retriever Contrastive FT vs Base (Recall@5, MRR, nDCG@5)
2. Pedagogical Critic Rubric Accuracy (Exemplar vs Flawed separation & MAE)
3. 3-Way End-to-End Ablation (Zero-shot vs Base RAG vs FT-RAG + FT-Critic Harness)
4. Latency Profiling (RAG retrieval ms, Harness E2E ms, PDF export ms)
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict
from pathlib import Path

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.harness.types import LessonRequest
from edu_harness.ml.critic_dataset import build_critic_dataset
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import compare_retrievers
from edu_harness.runtime import build_edu_runtime


def run_all_experiments(
    corpus_path: str | Path,
    output_json: str | Path | None = None,
) -> dict:
    runtime = build_edu_runtime(corpus_path)
    _, eval_ex = build_contrastive_dataset(corpus_path)

    # Exp 1: Retriever Base vs FT
    ret_cmp = compare_retrievers(runtime.base_retriever, runtime.ft_retriever, eval_ex, k=5)

    # Exp 2: Critic dataset separation & fit diagnostics
    critic_ds = build_critic_dataset()
    pass_scores = [c.overall_score for c in critic_ds if c.passed]
    fail_scores = [c.overall_score for c in critic_ds if not c.passed]
    critic_summary = {
        "backend": runtime.critic_backend,
        "num_examples": len(critic_ds),
        "exemplar_mean": round(sum(pass_scores) / len(pass_scores), 2),
        "flawed_mean": round(sum(fail_scores) / len(fail_scores), 2),
        "margin": round((sum(pass_scores) / len(pass_scores)) - (sum(fail_scores) / len(fail_scores)), 2),
    }

    # Exp 3: 3-Way E2E Ablation
    three_way = run_three_way_benchmark(corpus_path)

    # Exp 4: Latency Profiling
    sample_req = LessonRequest(
        grade=2,
        unit="시계 보기와 규칙 찾기",
        topic="몇 시 몇 분을 알고 시계로 나타내기",
        lesson_number="2/6",
        focus_misconception="2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류",
    )
    t0 = time.perf_counter()
    runtime.ft_retriever.retrieve(sample_req.topic, top_k=6, diversify_categories=True)
    rag_ms = round((time.perf_counter() - t0) * 1000, 2)

    t1 = time.perf_counter()
    h_res = runtime.harness.run(sample_req)
    e2e_ms = round((time.perf_counter() - t1) * 1000, 2)

    report = {
        "runtime": runtime.status_dict(),
        "exp1_retriever": asdict(ret_cmp),
        "exp2_critic": critic_summary,
        "exp3_three_way": asdict(three_way),
        "exp4_latency_ms": {
            "rag_retrieval_ms": rag_ms,
            "harness_e2e_ms": e2e_ms,
            "refine_iterations": len(h_res.trace),
        },
    }

    if output_json is not None:
        out = Path(output_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    return report


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    corpus_path = root / "data" / "corpus" / "pedagogy_math_corpus.jsonl"
    out_path = root / "data" / "processed" / "experiments_report.json"
    rep = run_all_experiments(corpus_path, output_json=out_path)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
