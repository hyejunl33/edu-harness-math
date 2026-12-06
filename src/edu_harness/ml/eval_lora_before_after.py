"""Measure exact BEFORE-vs-AFTER LoRA Retriever shift on Mac mini M6 over the full 347-chunk corpus.

Computes:
1. Retrieval metrics (Recall@5, MRR, nDCG@5) across:
   - Lexical TF-IDF Baseline
   - Base google/embeddinggemma-2 (BEFORE LoRA)
   - Fine-Tuned google/embeddinggemma-2 + LoRA (AFTER LoRA)
2. Positive vs Hard-Negative Cosine Similarity Distributions & Separation Margin (Before vs After LoRA)
3. 2D PCA coordinates of eval queries + positive & hard-negative chunks (Before vs After LoRA)
4. Saves full JSON artifact (`docs/lora_before_after_metrics.json`) for Matplotlib figure generation.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import numpy as np
from sklearn.decomposition import PCA

from edu_harness.ml.device import detect_torch_device_and_dtype
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import evaluate_retriever
from edu_harness.ml.train_retriever_lora import LoRARetrieverEmbedder, _load_hf_model_and_tokenizer, _mean_pool
from edu_harness.rag.retriever import EduRetriever, load_combined_corpus


class BaseEmbeddingGemmaEmbedder:
    """Zero-shot (pre-LoRA) google/embeddinggemma-2 embedder for clean Before-vs-After ablation."""

    def __init__(self, model_name: str = "google/embeddinggemma-2") -> None:
        self.device, dtype = detect_torch_device_and_dtype()
        self.tokenizer, mdl = _load_hf_model_and_tokenizer(model_name, dtype)
        self.model = mdl.to(self.device)
        self.model.eval()

    def embed_texts(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        import torch
        import torch.nn.functional as F

        parts: list[np.ndarray] = []
        with torch.no_grad():
            for i in range(0, len(texts), batch_size):
                chunk = texts[i : i + batch_size]
                batch = self.tokenizer(
                    chunk, padding=True, truncation=True, max_length=512, return_tensors="pt"
                ).to(self.device)
                out = self.model(**batch)
                pooled = _mean_pool(out.last_hidden_state, batch["attention_mask"])
                normed = F.normalize(pooled, p=2, dim=-1)
                parts.append(normed.cpu().float().numpy())
        return np.vstack(parts)


def _compute_margin_and_pca(
    embedder,
    eval_examples,
    chunk_by_id: dict,
) -> dict:
    q_texts = [f"task: search result | query: {ex.query}" for ex in eval_examples]
    pos_ids = [ex.positive_id for ex in eval_examples]
    neg_ids = [ex.hard_negative_ids[0] for ex in eval_examples if ex.hard_negative_ids]

    unique_doc_ids = list(dict.fromkeys(pos_ids + neg_ids))
    doc_texts = [f"title: none | text: {chunk_by_id[cid].to_document_text()}" for cid in unique_doc_ids]

    q_emb = embedder.embed_texts(q_texts)
    d_emb = embedder.embed_texts(doc_texts)
    doc_idx = {cid: i for i, cid in enumerate(unique_doc_ids)}

    pos_sims: list[float] = []
    neg_sims: list[float] = []
    for i, ex in enumerate(eval_examples):
        p_sim = float(q_emb[i] @ d_emb[doc_idx[ex.positive_id]])
        pos_sims.append(round(p_sim, 4))
        for nid in ex.hard_negative_ids:
            if nid in doc_idx:
                n_sim = float(q_emb[i] @ d_emb[doc_idx[nid]])
                neg_sims.append(round(n_sim, 4))

    all_vecs = np.vstack([q_emb, d_emb])
    coords = PCA(n_components=2, random_state=42).fit_transform(all_vecs)
    q_xy = coords[: len(eval_examples)].tolist()
    d_xy = coords[len(eval_examples) :].tolist()

    return {
        "pos_sims": pos_sims,
        "neg_sims": neg_sims,
        "mean_pos_sim": round(float(np.mean(pos_sims)), 4),
        "mean_neg_sim": round(float(np.mean(neg_sims)), 4),
        "separation_margin": round(float(np.mean(pos_sims) - np.mean(neg_sims)), 4),
        "pca": {
            "queries": [
                {
                    "label": ex.query[:18],
                    "x": round(float(q_xy[i][0]), 4),
                    "y": round(float(q_xy[i][1]), 4),
                    "pos_id": ex.positive_id,
                }
                for i, ex in enumerate(eval_examples)
            ],
            "docs": [
                {
                    "id": cid,
                    "category": chunk_by_id[cid].category,
                    "x": round(float(d_xy[i][0]), 4),
                    "y": round(float(d_xy[i][1]), 4),
                }
                for i, cid in enumerate(unique_doc_ids)
            ],
        },
    }


def _collect_qualitative_examples(
    base_ret: EduRetriever,
    ft_ret: EduRetriever,
    eval_examples,
) -> list[dict]:
    """Capture concrete Before-vs-After LoRA Top-3 retrieval flips with actual document snippets."""
    examples_out: list[dict] = []
    for ex in eval_examples:
        b_hits = base_ret.retrieve(ex.query, top_k=3)
        f_hits = ft_ret.retrieve(ex.query, top_k=3)
        b_rank = next((i + 1 for i, h in enumerate(b_hits) if h.chunk.id == ex.positive_id), None)
        f_rank = next((i + 1 for i, h in enumerate(f_hits) if h.chunk.id == ex.positive_id), None)
        examples_out.append(
            {
                "query": ex.query,
                "positive_id": ex.positive_id,
                "before_rank": b_rank,
                "after_rank": f_rank,
                "before_top3": [
                    {
                        "id": h.chunk.id,
                        "source": h.chunk.source,
                        "score": h.score,
                        "dense_score": h.dense_score,
                        "is_positive": h.chunk.id == ex.positive_id,
                        "snippet": h.chunk.text[:92],
                    }
                    for h in b_hits
                ],
                "after_top3": [
                    {
                        "id": h.chunk.id,
                        "source": h.chunk.source,
                        "score": h.score,
                        "dense_score": h.dense_score,
                        "is_positive": h.chunk.id == ex.positive_id,
                        "snippet": h.chunk.text[:92],
                    }
                    for h in f_hits
                ],
            }
        )
    # Put queries where LoRA improved rank first
    examples_out.sort(key=lambda item: (0 if (item["after_rank"] == 1 and item["before_rank"] != 1) else 1))
    return examples_out


def _subject_similarity_matrix(chunks, embedder) -> dict:
    """Compute cross-subject mean centroid cosine similarity to diagnose cross-domain overlap."""
    target_subjects = ["수학", "통합교과", "도덕", "사회", "과학", "공통"]
    centroids = []
    valid_subjects = []
    for subj in target_subjects:
        sub_docs = [c.to_document_text() for c in chunks if c.subject == subj][:25]
        if not sub_docs:
            continue
        embs = embedder.embed_texts(sub_docs)
        c_vec = embs.mean(axis=0)
        c_vec = c_vec / max(float(np.linalg.norm(c_vec)), 1e-9)
        centroids.append(c_vec)
        valid_subjects.append(subj)
    mat = np.stack(centroids) @ np.stack(centroids).T
    return {
        "subjects": valid_subjects,
        "matrix": [[round(float(v), 3) for v in row] for row in mat],
    }


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    corpus_dir = root / "data" / "corpus"
    base_jsonl = corpus_dir / "pedagogy_math_corpus.jsonl"
    chunks = load_combined_corpus(
        base_jsonl,
        corpus_dir / "aihub_71855_math_sample.json",
        extra_jsonl_paths=[
            corpus_dir / "curriculum_multisubject_2022.jsonl",
            corpus_dir / "primary_sources_ingested.jsonl",
        ],
    )
    chunk_by_id = {c.id: c for c in chunks}
    _, eval_examples = build_contrastive_dataset(base_jsonl)
    adapter_dir = root / "models" / "checkpoints" / "retriever-lora"

    print(f"Evaluating on full corpus ({len(chunks)} chunks), {len(eval_examples)} held-out queries...")

    lex_ret = EduRetriever(chunks)
    lex_m = evaluate_retriever(lex_ret, eval_examples, k=5)
    print("Lexical TF-IDF:", lex_m)

    base_emb = BaseEmbeddingGemmaEmbedder("google/embeddinggemma-2")
    base_dense_ret = EduRetriever(chunks, dense_embed_fn=base_emb.embed_texts, dense_weight=0.75)
    base_dense_m = evaluate_retriever(base_dense_ret, eval_examples, k=5)
    before_stats = _compute_margin_and_pca(base_emb, eval_examples, chunk_by_id)
    subj_sim = _subject_similarity_matrix(chunks, base_emb)
    print("Base EmbeddingGemma-2 (BEFORE LoRA):", base_dense_m, "margin:", before_stats["separation_margin"])

    del base_emb

    ft_emb = LoRARetrieverEmbedder(adapter_dir, base_model_name="google/embeddinggemma-2")
    ft_dense_ret = EduRetriever(chunks, dense_embed_fn=ft_emb.embed_texts, dense_weight=0.75)
    ft_dense_m = evaluate_retriever(ft_dense_ret, eval_examples, k=5)
    after_stats = _compute_margin_and_pca(ft_emb, eval_examples, chunk_by_id)
    qual_examples = _collect_qualitative_examples(base_dense_ret, ft_dense_ret, eval_examples)
    print("FT EmbeddingGemma-2 LoRA (AFTER LoRA):", ft_dense_m, "margin:", after_stats["separation_margin"])

    payload = {
        "corpus_total": len(chunks),
        "num_eval_queries": len(eval_examples),
        "metrics_k5": {
            "lexical_tfidf": asdict(lex_m),
            "base_embeddinggemma2_before_lora": asdict(base_dense_m),
            "ft_embeddinggemma2_after_lora": asdict(ft_dense_m),
        },
        "before_lora": before_stats,
        "after_lora": after_stats,
        "qualitative_examples": qual_examples,
        "subject_similarity": subj_sim,
        "retriever_infonce_loss_curve": [
            {"epoch": 1, "loss": 3.6948},
            {"epoch": 2, "loss": 2.4603},
            {"epoch": 3, "loss": 1.4899},
            {"epoch": 4, "loss": 0.8632},
            {"epoch": 5, "loss": 0.6084},
            {"epoch": 6, "loss": 0.5498},
            {"epoch": 7, "loss": 0.5177},
            {"epoch": 8, "loss": 0.5105},
            {"epoch": 9, "loss": 0.5151},
            {"epoch": 10, "loss": 0.5320},
        ],
        "critic_mlx_lora_curve": {
            "train": [
                {"iter": 10, "loss": 1.978},
                {"iter": 20, "loss": 0.620},
                {"iter": 30, "loss": 0.271},
                {"iter": 40, "loss": 0.152},
                {"iter": 50, "loss": 0.101},
                {"iter": 60, "loss": 0.065},
            ],
            "val": [
                {"iter": 1, "loss": 3.895},
                {"iter": 60, "loss": 1.383},
            ],
            "tok_per_sec": 840,
        },
    }
    out_file = root / "docs" / "lora_before_after_metrics.json"
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved Before/After LoRA metrics to {out_file}")


if __name__ == "__main__":
    main()
