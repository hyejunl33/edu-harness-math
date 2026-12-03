"""Colab / Apple Silicon LoRA Contrastive Fine-Tuning for google/embeddinggemma-2 or BAAI/bge-m3.

Usage:
    python -m edu_harness.ml.train_retriever_lora \
        --model-name google/embeddinggemma-2 \
        --corpus data/corpus/pedagogy_math_corpus.jsonl \
        --output-dir models/checkpoints/retriever-lora \
        --mrl-dim 256 --epochs 8
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from edu_harness.ml.retriever_dataset import export_contrastive_jsonl


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="LoRA Contrastive FT for Pedagogy Retriever")
    parser.add_argument("--model-name", default="google/embeddinggemma-2")
    parser.add_argument("--corpus", default="data/corpus/pedagogy_math_corpus.jsonl")
    parser.add_argument("--dataset-dir", default="data/processed")
    parser.add_argument("--output-dir", default="models/checkpoints/retriever-lora")
    parser.add_argument("--mrl-dim", type=int, default=256, help="Matryoshka embedding dim")
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--temperature", type=float, default=0.05)
    parser.add_argument("--export-only", action="store_true", help="Only export JSONL triples")
    return parser.parse_args()


def _detect_device() -> str:
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def run_lora_training(args: argparse.Namespace) -> None:
    """Train LoRA adapters on text backbone with InfoNCE + MRL truncation."""
    train_path, eval_path = export_contrastive_jsonl(args.corpus, args.dataset_dir)
    if args.export_only:
        print(f"Exported contrastive datasets: {train_path}, {eval_path}")
        return

    import torch
    import torch.nn.functional as F
    from peft import LoraConfig, TaskType, get_peft_model
    from transformers import AutoModel, AutoTokenizer

    device = _detect_device()
    dtype = torch.bfloat16 if device == "cuda" else torch.float32

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    base_model = AutoModel.from_pretrained(args.model_name, torch_dtype=dtype)

    lora_cfg = LoraConfig(
        task_type=TaskType.FEATURE_EXTRACTION,
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    model = get_peft_model(base_model, lora_cfg).to(device)
    model.print_trainable_parameters()

    with train_path.open("r", encoding="utf-8") as fh:
        train_rows = [json.loads(line) for line in fh if line.strip()]

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)

    def encode(texts: list[str]) -> torch.Tensor:
        batch = tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt",
        ).to(device)
        out = model(**batch)
        pooled = out.last_hidden_state[:, 0]
        if args.mrl_dim and pooled.shape[-1] >= args.mrl_dim:
            pooled = pooled[:, : args.mrl_dim]
        return F.normalize(pooled, p=2, dim=-1)

    model.train()
    for epoch in range(1, args.epochs + 1):
        total_loss = 0.0
        for i in range(0, len(train_rows), args.batch_size):
            batch_rows = train_rows[i : i + args.batch_size]
            queries = [f"task: search result | query: {r['query']}" for r in batch_rows]
            positives = [f"title: none | text: {r['positive_text']}" for r in batch_rows]
            negatives = [
                f"title: none | text: {r['hard_negative_texts'][0]}"
                for r in batch_rows
                if r["hard_negative_texts"]
            ]

            q_emb = encode(queries)
            p_emb = encode(positives)
            cand_emb = torch.cat([p_emb, encode(negatives)], dim=0) if negatives else p_emb

            logits = (q_emb @ cand_emb.T) / args.temperature
            labels = torch.arange(len(batch_rows), device=device)
            loss = F.cross_entropy(logits, labels)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += float(loss.item())

        print(f"Epoch {epoch}/{args.epochs} - InfoNCE Loss: {total_loss:.4f}")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out_dir)
    tokenizer.save_pretrained(out_dir)
    print(f"Saved LoRA retriever adapter to {out_dir}")


if __name__ == "__main__":
    run_lora_training(parse_args())
