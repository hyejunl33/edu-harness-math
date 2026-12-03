"""CLI script to run Retriever FT and 3-Way Lesson Harness benchmarks."""

from __future__ import annotations

from pathlib import Path

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import compare_retrievers
from edu_harness.runtime import build_edu_runtime


def main() -> None:
    corpus_path = Path(__file__).resolve().parents[3] / "data" / "corpus" / "pedagogy_math_corpus.jsonl"
    runtime = build_edu_runtime(corpus_path)
    _, eval_ex = build_contrastive_dataset(corpus_path)
    ret_cmp = compare_retrievers(runtime.base_retriever, runtime.ft_retriever, eval_ex, k=5)

    print("=== 1. Pedagogy Retriever Contrastive Benchmark (Held-out, K=5) ===")
    print(
        f"Base: Recall@5={ret_cmp.base.recall_at_k:.4f}, "
        f"MRR={ret_cmp.base.mrr:.4f}, nDCG@5={ret_cmp.base.ndcg_at_k:.4f}"
    )
    print(
        f"FT  : Recall@5={ret_cmp.ft.recall_at_k:.4f}, "
        f"MRR={ret_cmp.ft.mrr:.4f}, nDCG@5={ret_cmp.ft.ndcg_at_k:.4f}"
    )
    print()

    three_way = run_three_way_benchmark(corpus_path)
    print("=== 2. 3-Way Lesson Harness Benchmark ===")
    print(three_way.to_markdown())


if __name__ == "__main__":
    main()
