"""Tests for Retriever contrastive dataset, evaluation metrics, and adapter training."""

from pathlib import Path

from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import (
    MetricContrastiveAdapter,
    compare_retrievers,
    evaluate_retriever,
)
from edu_harness.rag.retriever import EduRetriever, load_corpus

CORPUS_PATH = Path(__file__).resolve().parents[1] / "data" / "corpus" / "pedagogy_math_corpus.jsonl"


def test_contrastive_dataset_has_disjoint_train_eval_queries_and_hard_negatives() -> None:
    train_examples, eval_examples = build_contrastive_dataset(CORPUS_PATH)
    assert len(train_examples) >= 10
    assert len(eval_examples) >= 6
    train_queries = {ex.query for ex in train_examples}
    eval_queries = {ex.query for ex in eval_examples}
    assert train_queries.isdisjoint(eval_queries)
    assert all(len(ex.hard_negative_ids) >= 1 for ex in train_examples)


def test_contrastive_adapter_improves_or_matches_base_retriever_metrics() -> None:
    chunks = load_corpus(CORPUS_PATH)
    train_examples, eval_examples = build_contrastive_dataset(CORPUS_PATH)

    base_retriever = EduRetriever(chunks)
    base_metrics = evaluate_retriever(base_retriever, eval_examples, k=3)
    assert 0.0 <= base_metrics.recall_at_k <= 1.0
    assert 0.0 <= base_metrics.mrr <= 1.0
    assert 0.0 <= base_metrics.ndcg_at_k <= 1.0

    adapter = MetricContrastiveAdapter.fit(train_examples, chunks, epochs=40)
    ft_retriever = EduRetriever(chunks, dense_embed_fn=adapter.embed_texts, dense_weight=0.7)
    report = compare_retrievers(base_retriever, ft_retriever, eval_examples, k=3)

    assert report.ft.recall_at_k >= report.base.recall_at_k
    assert report.ft.mrr >= report.base.mrr
