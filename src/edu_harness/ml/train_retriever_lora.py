"""Colab / Apple Silicon LoRA Contrastive Fine-Tuning & Inference for google/embeddinggemma-2 or BAAI/bge-m3.

Usage:
    python -m edu_harness.ml.train_retriever_lora \
        --model-name google/embeddinggemma-2 \
        --corpus data/corpus/pedagogy_math_corpus.jsonl \
        --output-dir models/checkpoints/retriever-lora \
        --epochs 8
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

import numpy as np

from edu_harness.ml.device import detect_torch_device_and_dtype
from edu_harness.ml.retriever_dataset import export_contrastive_jsonl


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="LoRA Contrastive FT for Pedagogy Retriever")
    parser.add_argument("--model-name", default="google/embeddinggemma-2")
    parser.add_argument("--corpus", default="data/corpus/pedagogy_math_corpus.jsonl")
    parser.add_argument("--dataset-dir", default="data/processed")
    parser.add_argument("--output-dir", default="models/checkpoints/retriever-lora")
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--temperature", type=float, default=0.05)
    parser.add_argument("--export-only", action="store_true", help="Only export JSONL triples")
    parser.add_argument("--allow-cpu-train", action="store_true", help="Override CPU OOM safety guard")
    return parser.parse_args()


def _mean_pool(last_hidden_state, attention_mask):
    """Attention-masked mean pooling (matches embeddinggemma-2 & modern bi-encoders)."""
    import torch

    mask = attention_mask.unsqueeze(-1).expand(last_hidden_state.size()).float()
    summed = torch.sum(last_hidden_state * mask, dim=1)
    counts = torch.clamp(mask.sum(dim=1), min=1e-9)
    return summed / counts


def _load_hf_model_and_tokenizer(model_name: str, dtype):
    """Load AutoTokenizer/AutoModel with automatic local-cache fallback for gated repos."""
    from transformers import AutoModel, AutoTokenizer

    try:
        tok = AutoTokenizer.from_pretrained(model_name)
        mdl = AutoModel.from_pretrained(model_name, dtype=dtype)
        return tok, mdl
    except Exception:
        tok = AutoTokenizer.from_pretrained(model_name, local_files_only=True)
        mdl = AutoModel.from_pretrained(model_name, dtype=dtype, local_files_only=True)
        return tok, mdl


class LoRARetrieverEmbedder:
    """Inference wrapper for a fine-tuned PEFT LoRA retriever checkpoint."""

    def __init__(self, adapter_dir: str | Path, base_model_name: str = "google/embeddinggemma-2") -> None:
        from peft import PeftModel
        from transformers import AutoModel, AutoTokenizer

        self.device, dtype = detect_torch_device_and_dtype()
        self.tokenizer = AutoTokenizer.from_pretrained(str(adapter_dir))
        try:
            base = AutoModel.from_pretrained(base_model_name, dtype=dtype)
        except Exception:
            base = AutoModel.from_pretrained(base_model_name, dtype=dtype, local_files_only=True)
        self.model = PeftModel.from_pretrained(base, str(adapter_dir)).to(self.device)
        self.model.eval()

    def embed_texts(self, texts: Sequence[str], batch_size: int = 32) -> np.ndarray:
        """Encode texts into L2-normalized dense numpy embeddings using safe mini-batches."""
        import torch
        import torch.nn.functional as F

        items = list(texts)
        if not items:
            return np.zeros((0, 768), dtype=np.float32)

        parts: list[np.ndarray] = []
        with torch.no_grad():
            for i in range(0, len(items), batch_size):
                chunk = items[i : i + batch_size]
                batch = self.tokenizer(
                    chunk, padding=True, truncation=True, max_length=512, return_tensors="pt"
                ).to(self.device)
                out = self.model(**batch)
                pooled = _mean_pool(out.last_hidden_state, batch["attention_mask"])
                normed = F.normalize(pooled, p=2, dim=-1)
                parts.append(normed.cpu().float().numpy())
        return np.vstack(parts)


def run_lora_training(args: argparse.Namespace) -> None:
    """Train LoRA adapters with InfoNCE over in-batch positives and all hard negatives."""
    train_path, eval_path = export_contrastive_jsonl(args.corpus, args.dataset_dir)
    if args.export_only:
        print(f"Exported contrastive datasets: {train_path}, {eval_path}")
        return

    import torch
    import torch.nn.functional as F
    from peft import LoraConfig, TaskType, get_peft_model
    from transformers import AutoModel, AutoTokenizer

    device, dtype = detect_torch_device_and_dtype()
    if device == "cpu" and not args.allow_cpu_train:
        raise RuntimeError(
            "CPU-only device detected. Run LoRA fine-tuning on Mac mini (MPS 32GB) or CUDA GPU "
            "to avoid OOM crashes (pass --allow-cpu-train to override)."
        )
    tokenizer, base_model = _load_hf_model_and_tokenizer(args.model_name, dtype)

    # Target only text-backbone torch.nn.Linear attention projections (skips Gemma4ClippableLinear in vision/audio towers)
    linear_targets = [
        name
        for name, mod in base_model.named_modules()
        if isinstance(mod, torch.nn.Linear)
        and "vision_tower" not in name
        and "audio_tower" not in name
        and name.split(".")[-1] in {"q_proj", "k_proj", "v_proj", "o_proj"}
    ]
    lora_cfg = LoraConfig(
        task_type=TaskType.FEATURE_EXTRACTION,
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        target_modules=linear_targets or ["q_proj", "k_proj", "v_proj", "o_proj"],
    )
    model = get_peft_model(base_model, lora_cfg).to(device)
    model.print_trainable_parameters()

    with train_path.open("r", encoding="utf-8") as fh:
        train_rows = [json.loads(line) for line in fh if line.strip()]

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)

    def encode(texts: list[str]) -> torch.Tensor:
        batch = tokenizer(
            texts, padding=True, truncation=True, max_length=512, return_tensors="pt"
        ).to(device)
        out = model(**batch)
        pooled = _mean_pool(out.last_hidden_state, batch["attention_mask"])
        return F.normalize(pooled, p=2, dim=-1)

    model.train()
    for epoch in range(1, args.epochs + 1):
        total_loss = 0.0
        for i in range(0, len(train_rows), args.batch_size):
            batch_rows = train_rows[i : i + args.batch_size]
            queries = [f"task: search result | query: {r['query']}" for r in batch_rows]
            positives = [f"title: none | text: {r['positive_text']}" for r in batch_rows]
            all_negs = [
                f"title: none | text: {neg}"
                for r in batch_rows
                for neg in r["hard_negative_texts"]
            ]

            q_emb = encode(queries)
            p_emb = encode(positives)
            cand_emb = torch.cat([p_emb, encode(all_negs)], dim=0) if all_negs else p_emb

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
