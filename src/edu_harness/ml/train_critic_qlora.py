"""Colab (4-bit QLoRA) & Apple Silicon 32GB (MLX/MPS) Fine-Tuning & Inference for Critic LLM."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from edu_harness.ml.critic_dataset import export_critic_jsonl
from edu_harness.ml.critic_model import CriticEvaluation, CriticScores
from edu_harness.ml.device import detect_torch_device_and_dtype


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="QLoRA Fine-Tuning for Pedagogical Critic LLM")
    parser.add_argument("--model-name", default="Qwen/Qwen3-4B-Instruct-2507")
    parser.add_argument("--dataset-path", default="data/processed/critic_train.jsonl")
    parser.add_argument("--output-dir", default="models/checkpoints/critic-qlora")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--use-4bit", action="store_true", help="Enable 4-bit NF4 QLoRA on CUDA")
    parser.add_argument("--export-only", action="store_true")
    parser.add_argument("--export-mlx-dir", default="", help="Export train/valid JSONL for Apple Silicon mlx-lm")
    parser.add_argument("--allow-cpu-train", action="store_true", help="Override CPU OOM safety guard")
    return parser.parse_args()


class QLoRACriticBackend:
    """Inference wrapper for a fine-tuned QLoRA Pedagogical Critic adapter."""

    def __init__(self, adapter_dir: str | Path, base_model_name: str = "Qwen/Qwen3-4B-Instruct-2507") -> None:
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.device, dtype = detect_torch_device_and_dtype()
        self.tokenizer = AutoTokenizer.from_pretrained(str(adapter_dir))
        base = AutoModelForCausalLM.from_pretrained(base_model_name, torch_dtype=dtype)
        self.model = PeftModel.from_pretrained(base, str(adapter_dir)).to(self.device)
        self.model.eval()

    def score(self, lesson_text: str) -> CriticEvaluation:
        """Generate structured JSON rubric scores and feedback for a serialized lesson plan."""
        import torch

        messages = [
            {
                "role": "system",
                "content": (
                    "당신은 초등 1~2학년 수학과 배움중심수업안 및 구체적 조작기·브루너 EIS "
                    "발달적합성을 평가하는 교육학 Critic 모델이다. JSON으로만 답하라."
                ),
            },
            {"role": "user", "content": lesson_text},
        ]
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        with torch.no_grad():
            out_ids = self.model.generate(**inputs, max_new_tokens=300, do_sample=False)
        gen_text = self.tokenizer.decode(out_ids[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True)
        parsed = json.loads(gen_text)
        sc = parsed["scores"]
        return CriticEvaluation(
            scores=CriticScores(
                curriculum_alignment=int(sc["curriculum_alignment"]),
                developmental_appropriateness=int(sc["developmental_appropriateness"]),
                eis_progression=int(sc["eis_progression"]),
                lesson_format_compliance=int(sc["lesson_format_compliance"]),
            ),
            overall_score=float(parsed["overall_score"]),
            passed=bool(parsed["passed"]),
            feedback=[str(x) for x in parsed.get("feedback", [])],
            model_source="qlora_critic_llm",
        )


def _export_mlx_splits(dataset_path: Path, mlx_dir: Path) -> None:
    """Write train.jsonl and valid.jsonl formatted for `python -m mlx_lm.lora` on Apple Silicon."""
    mlx_dir.mkdir(parents=True, exist_ok=True)
    rows = [line for line in dataset_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    split = max(1, int(len(rows) * 0.8))
    (mlx_dir / "train.jsonl").write_text("\n".join(rows[:split]) + "\n", encoding="utf-8")
    (mlx_dir / "valid.jsonl").write_text("\n".join(rows[split:] or rows[-2:]) + "\n", encoding="utf-8")
    print(f"Exported MLX LoRA splits to {mlx_dir}")


def run_critic_qlora(args: argparse.Namespace) -> None:
    """Export Critic SFT JSONL and fine-tune QLoRA/LoRA with prompt/pad label masking (-100)."""
    dataset_path = export_critic_jsonl(args.dataset_path)
    if args.export_mlx_dir:
        _export_mlx_splits(dataset_path, Path(args.export_mlx_dir))
    if args.export_only:
        print(f"Exported Critic SFT dataset to {dataset_path}")
        return

    import torch
    from datasets import load_dataset
    from peft import LoraConfig, TaskType, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer, TrainingArguments

    device, dtype = detect_torch_device_and_dtype()
    if device == "cpu" and not args.allow_cpu_train:
        raise RuntimeError(
            "CPU-only device detected. Run QLoRA/MLX fine-tuning on Mac mini (32GB) or CUDA GPU "
            "to avoid OOM crashes (pass --allow-cpu-train to override)."
        )
    tokenizer = AutoTokenizer.from_pretrained(args.model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    quant_cfg = None
    if args.use_4bit and device == "cuda":
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

    model = AutoModelForCausalLM.from_pretrained(
        args.model_name,
        torch_dtype=dtype,
        quantization_config=quant_cfg,
        device_map="auto" if quant_cfg is not None else None,
    )
    if quant_cfg is not None:
        model = prepare_model_for_kbit_training(model)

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
        prompt_only = tokenizer.apply_chat_template(
            row["messages"][:-1], tokenize=False, add_generation_prompt=True
        )
        full_text = tokenizer.apply_chat_template(
            row["messages"], tokenize=False, add_generation_prompt=False
        )
        prompt_ids = tokenizer(prompt_only, truncation=True, max_length=args.max_length)["input_ids"]
        tok = tokenizer(full_text, truncation=True, max_length=args.max_length, padding="max_length")

        # Mask prompt tokens and padding tokens with -100 so loss only trains on assistant JSON
        labels = []
        prompt_len = len(prompt_ids)
        for idx, (tok_id, mask_bit) in enumerate(zip(tok["input_ids"], tok["attention_mask"])):
            if idx < prompt_len or mask_bit == 0:
                labels.append(-100)
            else:
                labels.append(tok_id)
        tok["labels"] = labels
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
        bf16=(device == "cuda"),
        logging_steps=1,
        save_strategy="epoch",
        report_to="none",
    )
    trainer = Trainer(model=model, args=train_args, train_dataset=tokenized_ds)
    trainer.train()
    model.save_pretrained(out_dir)
    tokenizer.save_pretrained(out_dir)
    print(f"Saved Critic QLoRA adapter to {out_dir}")


if __name__ == "__main__":
    run_critic_qlora(parse_args())
