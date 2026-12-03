"""CLI script to run Retriever FT and 3-Way Lesson Harness benchmarks."""

from __future__ import annotations

from pathlib import Path

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import MetricContrastiveAdapter, compare_retrievers
from edu_harness.rag.retriever import EduRetriever, load_corpus


def main() -> None:
    corpus_path = Path(__file__).resolve().parents[3] / "data" / "corpus" / "pedagogy_math_corpus.jsonl"
    chunks = load_corpus(corpus_path)
    train_ex, eval_ex = build_contrastive_dataset(corpus_path)

    base_ret = EduRetriever(chunks)
    adapter = MetricContrastiveAdapter.fit(train_ex, chunks, epochs=40)
    ft_ret = EduRetriever(chunks, dense_embed_fn=adapter.embed_texts, dense_weight=0.7)
    ret_cmp = compare_retrievers(base_ret, ft_ret, eval_ex, k=3)

    print("=== 1. Pedagogy Retriever Contrastive Benchmark (Held-out) ===")
    print(f"Base: Recall@3={ret_cmp.base.recall_at_k:.4f}, MRR={ret_cmp.base.mrr:.4f}, nDCG@3={ret_cmp.base.ndcg_at_k:.4f}")
    print(f"FT  : Recall@3={ret_cmp.ft.recall_at_k:.4f}, MRR={ret_cmp.ft.mrr:.4f}, nDCG@3={ret_cmp.ft.ndcg_at_k:.4f}")
    print()

    three_way = run_three_way_benchmark(corpus_path)
    print("=== 2. 3-Way Lesson Harness Benchmark ===")
    print(three_way.to_markdown())


if __name__ == "__main__":
    main()
