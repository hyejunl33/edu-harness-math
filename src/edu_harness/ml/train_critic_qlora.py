"""Colab (QLoRA) & Apple Silicon 32GB (MLX/MPS) Fine-Tuning for Pedagogical Critic LLM.

Targets Qwen/Qwen3-4B-Instruct (or google/gemma-3-4b-it) on the rubric JSONL dataset.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from edu_harness.ml.critic_dataset import export_critic_jsonl


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="QLoRA Fine-Tuning for Pedagogical Critic LLM")
    parser.add_argument("--model-name", default="Qwen/Qwen3-4B-Instruct-2507")
    parser.add_argument("--dataset-path", default="data/processed/critic_train.jsonl")
    parser.add_argument("--output-dir", default="models/checkpoints/critic-qlora")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--export-only", action="store_true")
    return parser.parse_args()


def run_critic_qlora(args: argparse.Namespace) -> None:
    """Export Critic SFT JSONL and fine-tune LoRA adapters with transformers + peft."""
    dataset_path = export_critic_jsonl(args.dataset_path)
    if args.export_only:
        print(f"Exported Critic SFT dataset to {dataset_path}")
        return

    import torch
    from datasets import load_dataset
    from peft import LoraConfig, TaskType, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer

    use_cuda = torch.cuda.is_available()
    use_mps = bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available())
    dtype = torch.bfloat16 if use_cuda else (torch.float16 if use_mps else torch.float32)

    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(args.model_name, torch_dtype=dtype)
    lora_cfg = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    raw_ds = load_dataset("json", data_files=str(dataset_path), split="train")

    def tokenize_fn(row: dict) -> dict:
        text = tokenizer.apply_chat_template(
            row["messages"], tokenize=False, add_generation_prompt=False
        )
        tok = tokenizer(text, truncation=True, max_length=args.max_length, padding="max_length")
        tok["labels"] = tok["input_ids"].copy()
        return tok

    tokenized_ds = raw_ds.map(tokenize_fn, remove_columns=raw_ds.column_names)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    train_args = TrainingArguments(
        output_dir=str(out_dir),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=args.lr,
        bf16=use_cuda,
        logging_steps=1,
        save_strategy="epoch",
        report_to="none",
    )
    trainer = Trainer(model=model, args=train_args, train_dataset=tokenized_ds)
    trainer.train()
    model.save_pretrained(out_dir)
    tokenizer.save_pretrained(out_dir)
    print(f"Saved Critic LoRA adapter to {out_dir}")


if __name__ == "__main__":
    run_critic_qlora(parse_args())
