"""Generate publication-grade Korean Matplotlib figures for EDA & LoRA Before/After analysis.

Outputs 4 high-DPI PNG figures under `docs/figures/` ready to embed in the HTML presentation:
1. fig1_corpus_eda.png               — 347-chunk primary-source corpus EDA (Trust Tier, Subject, Length)
2. fig2_retriever_lora_before_after.png — Lexical vs Base EmbeddingGemma-2 vs FT LoRA + Loss + Margin
3. fig3_embedding_pca_shift.png      — 2D PCA Embedding Space Shift (Before LoRA vs After LoRA)
4. fig4_critic_ablation.png          — Qwen3-4B MLX LoRA Train/Val Loss + 3-Way E2E Ablation
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from edu_harness.rag.retriever import load_combined_corpus

# Configure Korean font & crisp Sakura-Tech visual styling
plt.rcParams["font.family"] = "NanumGothic"
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "#FFFFFF"
plt.rcParams["axes.facecolor"] = "#FFFBFD"
plt.rcParams["axes.edgecolor"] = "#EBC3D4"
plt.rcParams["grid.color"] = "#F3E1EA"

ROSE = "#E56E94"
ROSE_DARK = "#BE185D"
INDIGO = "#635BFF"
SLATE = "#94A3B8"
EMERALD = "#10B981"
AMBER = "#F59E0B"
INK = "#1A1D24"


def plot_corpus_eda(chunks, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), dpi=180)
    fig.suptitle("실원천 RAG 코퍼스 EDA (총 347 청크 · PDF/HWPX/AI-Hub #71855/HF OpenMath)", fontsize=14, fontweight="bold", color=INK, y=0.99)

    # 1) Category & Provenance breakdown
    cat_labels = {
        "pedagogy": "T1 원전 교육론\n(초등수학교육론 PDF)",
        "curriculum": "T1 2022 교육과정\n& 국정교과서",
        "teacher_guide": "T2 교사용 지도서\n& 70문항 평가",
        "hf_open_math": "T2 HF OpenMath\n(서술형 193K)",
        "aihub_71855": "T2 AI-Hub #71855\n(교과 단계별)",
        "lesson_format": "T1 HWP 메모 규범",
    }
    cat_counts = Counter(c.category for c in chunks)
    items = sorted(cat_counts.items(), key=lambda kv: kv[1], reverse=True)
    labels = [cat_labels.get(k, k) for k, _ in items]
    vals = [v for _, v in items]
    colors = [ROSE, INDIGO, "#F472B6", "#818CF8", EMERALD, AMBER][: len(vals)]

    bars = axes[0].barh(labels[::-1], vals[::-1], color=colors[::-1], edgecolor="none", height=0.62)
    axes[0].set_title("① 출처·신뢰도(Trust Tier)별 청크 수", fontsize=11.5, fontweight="bold", color=INK)
    axes[0].set_xlabel("청크 수 (건)")
    axes[0].grid(axis="x", linestyle="--", alpha=0.6)
    for b in bars:
        w = b.get_width()
        axes[0].text(w + 2.5, b.get_y() + b.get_height() / 2, f"{int(w)}", va="center", fontsize=9.5, fontweight="bold", color=INK)
    axes[0].set_xlim(0, max(vals) * 1.18)

    # 2) Subject coverage
    subj_counts = Counter(c.subject for c in chunks)
    s_items = sorted(subj_counts.items(), key=lambda kv: kv[1], reverse=True)
    s_labels = [k for k, _ in s_items]
    s_vals = [v for _, v in s_items]
    s_bars = axes[1].bar(s_labels, s_vals, color=[INDIGO if i % 2 == 0 else ROSE for i in range(len(s_vals))], width=0.6)
    axes[1].set_title("② 전 교과(초등 1~6) 커버리지 분포", fontsize=11.5, fontweight="bold", color=INK)
    axes[1].set_ylabel("청크 수 (건)")
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].grid(axis="y", linestyle="--", alpha=0.6)
    for b in s_bars:
        h = b.get_height()
        axes[1].text(b.get_x() + b.get_width() / 2, h + 3, f"{int(h)}", ha="center", fontsize=9, fontweight="bold", color=INK)
    axes[1].set_ylim(0, max(s_vals) * 1.16)

    # 3) Chunk character length histogram
    lens = [len(c.text) for c in chunks]
    axes[2].hist(lens, bins=18, color=ROSE, alpha=0.78, edgecolor="#FFFFFF")
    mean_len = float(np.mean(lens))
    axes[2].axvline(mean_len, color=INDIGO, linestyle="--", linewidth=2, label=f"평균 {mean_len:.0f}자")
    axes[2].axvline(420, color=EMERALD, linestyle=":", linewidth=2, label="청킹 상한 420자 (overlap 60)")
    axes[2].set_title("③ 슬라이딩 윈도우 청크 길이 분포", fontsize=11.5, fontweight="bold", color=INK)
    axes[2].set_xlabel("문자 수 (chars)")
    axes[2].set_ylabel("빈도 (건)")
    axes[2].legend(fontsize=8.5, frameon=True, facecolor="#FFFFFF")
    axes[2].grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_dir / "fig1_corpus_eda.png", dpi=180)
    plt.close(fig)


def plot_retriever_before_after(data: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6), dpi=180)
    fig.suptitle(
        f"Retriever LoRA 파인튜닝 전(Base) vs 후(FT) 실험 검증 (347 청크 · Apple M6 MPS)",
        fontsize=14,
        fontweight="bold",
        color=INK,
        y=0.99,
    )

    # Panel A: 3-Way Metrics Comparison (Lexical vs Base EmbeddingGemma-2 vs FT LoRA)
    m_lex = data["metrics_k5"]["lexical_tfidf"]
    m_base = data["metrics_k5"]["base_embeddinggemma2_before_lora"]
    m_ft = data["metrics_k5"]["ft_embeddinggemma2_after_lora"]

    metric_names = ["Recall@5", "MRR", "nDCG@5"]
    v_lex = [m_lex["recall_at_k"], m_lex["mrr"], m_lex["ndcg_at_k"]]
    v_base = [m_base["recall_at_k"], m_base["mrr"], m_base["ndcg_at_k"]]
    v_ft = [m_ft["recall_at_k"], m_ft["mrr"], m_ft["ndcg_at_k"]]

    x = np.arange(len(metric_names))
    w = 0.25
    b1 = axes[0].bar(x - w, v_lex, w, label="Lexical TF-IDF", color=SLATE)
    b2 = axes[0].bar(x, v_base, w, label="EmbeddingGemma-2 (LoRA 전)", color=AMBER)
    b3 = axes[0].bar(x + w, v_ft, w, label="EmbeddingGemma-2 (LoRA 후)", color=INDIGO)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(metric_names, fontsize=10.5, fontweight="bold")
    axes[0].set_ylim(0, 1.34)
    axes[0].set_title("① Held-out 검색 정확도 (K=5)", fontsize=11.5, fontweight="bold", color=INK)
    axes[0].legend(fontsize=8.0, loc="upper right", frameon=True, facecolor="#FFFFFF")
    axes[0].grid(axis="y", linestyle="--", alpha=0.6)
    for bars in (b1, b2, b3):
        for b in bars:
            h = b.get_height()
            axes[0].text(b.get_x() + b.get_width() / 2, h + 0.02, f"{h:.3f}", ha="center", fontsize=8, fontweight="bold", color=INK)

    # Panel B: InfoNCE Contrastive Training Loss Curve
    curve = data["retriever_infonce_loss_curve"]
    epochs = [c["epoch"] for c in curve]
    losses = [c["loss"] for c in curve]
    axes[1].plot(epochs, losses, marker="o", linewidth=2.6, color=ROSE_DARK, markersize=6, label="InfoNCE Loss")
    axes[1].fill_between(epochs, losses, color=ROSE, alpha=0.16)
    axes[1].annotate(f"시작 {losses[0]:.2f}", (epochs[0], losses[0]), textcoords="offset points", xytext=(10, 4), fontsize=9, fontweight="bold", color=ROSE_DARK)
    min_i = int(np.argmin(losses))
    axes[1].annotate(f"최저 {losses[min_i]:.3f}\n(-86.2%)", (epochs[min_i], losses[min_i]), textcoords="offset points", xytext=(-38, 16), fontsize=9, fontweight="bold", color=INDIGO, arrowprops=dict(arrowstyle="->", color=INDIGO))
    axes[1].set_title("② LoRA 대조학습 InfoNCE Loss 수렴", fontsize=11.5, fontweight="bold", color=INK)
    axes[1].set_xlabel("Epoch (r=16, α=32, 0.28% trainable)")
    axes[1].set_ylabel("InfoNCE Loss")
    axes[1].grid(True, linestyle="--", alpha=0.6)

    # Panel C: Positive vs Hard-Negative Cosine Similarity Margin (Before vs After LoRA)
    bef = data["before_lora"]
    aft = data["after_lora"]
    cats = ["Positive 유사도\n(높을수록 우수)", "Hard-Neg 유사도\n(낮을수록 우수)", "분리 마진 (Δ)\n(Pos - Neg)"]
    bef_v = [bef["mean_pos_sim"], bef["mean_neg_sim"], bef["separation_margin"]]
    aft_v = [aft["mean_pos_sim"], aft["mean_neg_sim"], aft["separation_margin"]]
    x2 = np.arange(len(cats))
    w2 = 0.34
    c1 = axes[2].bar(x2 - w2 / 2, bef_v, w2, label="LoRA 전 (Base)", color=AMBER)
    c2 = axes[2].bar(x2 + w2 / 2, aft_v, w2, label="LoRA 후 (FT)", color=EMERALD)
    axes[2].set_xticks(x2)
    axes[2].set_xticklabels(cats, fontsize=9.2, fontweight="bold")
    axes[2].set_title("③ 정례·오개념 코사인 유사도 분리 마진", fontsize=11.5, fontweight="bold", color=INK)
    axes[2].legend(fontsize=8.5, frameon=True, facecolor="#FFFFFF")
    axes[2].grid(axis="y", linestyle="--", alpha=0.6)
    top_y = max(bef_v + aft_v) * 1.24
    axes[2].set_ylim(min(0, min(bef_v + aft_v) - 0.08), top_y)
    for bars in (c1, c2):
        for b in bars:
            h = b.get_height()
            axes[2].text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.3f}", ha="center", fontsize=8.5, fontweight="bold", color=INK)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_dir / "fig2_retriever_lora_before_after.png", dpi=180)
    plt.close(fig)


def plot_pca_shift(data: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=180)
    fig.suptitle(
        "EmbeddingGemma-2 임베딩 공간 변화 (2D PCA: LoRA 전 vs LoRA 후 · Query→Positive 정렬)",
        fontsize=13.5,
        fontweight="bold",
        color=INK,
        y=0.98,
    )

    for ax, key, title in (
        (axes[0], "before_lora", f"LoRA 전 (Base EmbeddingGemma-2)\n분리 마진 Δ = {data['before_lora']['separation_margin']:.4f}"),
        (axes[1], "after_lora", f"LoRA 후 (FT EmbeddingGemma-2 LoRA)\n분리 마진 Δ = {data['after_lora']['separation_margin']:.4f}"),
    ):
        pca = data[key]["pca"]
        doc_map = {d["id"]: d for d in pca["docs"]}
        qx = [q["x"] for q in pca["queries"]]
        qy = [q["y"] for q in pca["queries"]]
        dx = [d["x"] for d in pca["docs"]]
        dy = [d["y"] for d in pca["docs"]]

        # Draw query -> positive vector arrows
        for q in pca["queries"]:
            target = doc_map.get(q["pos_id"])
            if target:
                ax.annotate(
                    "",
                    xy=(target["x"], target["y"]),
                    xytext=(q["x"], q["y"]),
                    arrowprops=dict(arrowstyle="->", color=INDIGO, alpha=0.45, lw=1.4, linestyle="--"),
                )

        ax.scatter(dx, dy, s=95, c=ROSE, marker="s", alpha=0.88, edgecolors="#FFFFFF", linewidths=1.2, label="교육론·AI-Hub·지도서 문서 청크", zorder=3)
        ax.scatter(qx, qy, s=115, c=INDIGO, marker="o", alpha=0.95, edgecolors="#FFFFFF", linewidths=1.2, label="교사 평가 질의 (Held-out Query)", zorder=4)

        for i, q in enumerate(pca["queries"]):
            ax.text(q["x"] + 0.015, q["y"] + 0.015, f"Q{i+1}", fontsize=8.5, fontweight="bold", color=INDIGO)

        ax.set_title(title, fontsize=11.5, fontweight="bold", color=INK)
        ax.set_xlabel("PC 1")
        ax.set_ylabel("PC 2")
        ax.grid(True, linestyle="--", alpha=0.55)
        ax.legend(fontsize=8.5, loc="best", frameon=True, facecolor="#FFFFFF")

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(out_dir / "fig3_embedding_pca_shift.png", dpi=180)
    plt.close(fig)


def plot_critic_and_ablation(lora_data: dict, exp_data: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8), dpi=180)
    fig.suptitle(
        "Qwen3-4B MLX LoRA Critic 학습 곡선 & 3-Way End-to-End 하네스 Ablation (Apple M6 32GB)",
        fontsize=13.5,
        fontweight="bold",
        color=INK,
        y=0.98,
    )

    # Panel A: MLX LoRA Train & Val Loss
    cc = lora_data["critic_mlx_lora_curve"]
    tr_x = [p["iter"] for p in cc["train"]]
    tr_y = [p["loss"] for p in cc["train"]]
    va_x = [p["iter"] for p in cc["val"]]
    va_y = [p["loss"] for p in cc["val"]]

    axes[0].plot(tr_x, tr_y, marker="o", linewidth=2.6, color=INDIGO, label="Train Loss (1.978 → 0.065)")
    axes[0].plot(va_x, va_y, marker="D", linewidth=2.4, linestyle="--", color=ROSE_DARK, markersize=7, label="Val Loss (3.895 → 1.383, -64.5%)")
    axes[0].fill_between(tr_x, tr_y, color=INDIGO, alpha=0.12)
    axes[0].set_title(f"① Qwen3-4B-4bit MLX LoRA 수렴 ({cc['tok_per_sec']} tok/s)", fontsize=11.5, fontweight="bold", color=INK)
    axes[0].set_xlabel("Iteration (16 layers, rank=8, 0.182% trainable)")
    axes[0].set_ylabel("Cross-Entropy Loss")
    axes[0].legend(fontsize=9, frameon=True, facecolor="#FFFFFF")
    axes[0].grid(True, linestyle="--", alpha=0.6)

    # Panel B: 3-Way End-to-End Ablation
    tw = exp_data["exp3_three_way"]
    sys_labels = ["Zero-shot LLM\n(HWP 0%)", "Base RAG\n(No Critic · HWP 0%)", "FT-RAG + MLX Critic\nHarness (HWP 100%)"]
    overall = [tw["zero_shot"]["avg_overall_score"], tw["base_rag"]["avg_overall_score"], tw["harness"]["avg_overall_score"]]
    dev = [tw["zero_shot"]["avg_developmental_score"], tw["base_rag"]["avg_developmental_score"], tw["harness"]["avg_developmental_score"]]
    fmt = [tw["zero_shot"]["avg_format_score"], tw["base_rag"]["avg_format_score"], tw["harness"]["avg_format_score"]]

    x = np.arange(len(sys_labels))
    w = 0.25
    r1 = axes[1].bar(x - w, overall, w, label="종합 점수 (5.0)", color=INDIGO)
    r2 = axes[1].bar(x, dev, w, label="발달적합성", color=ROSE)
    r3 = axes[1].bar(x + w, fmt, w, label="HWP 규범 준수", color=EMERALD)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(sys_labels, fontsize=9.5, fontweight="bold")
    axes[1].set_ylim(0, 5.85)
    axes[1].set_title("② 3-Way End-to-End 수업안 품질 비교 (실측)", fontsize=11.5, fontweight="bold", color=INK)
    axes[1].legend(fontsize=8.8, loc="upper left", frameon=True, facecolor="#FFFFFF")
    axes[1].grid(axis="y", linestyle="--", alpha=0.6)
    for bars in (r1, r2, r3):
        for b in bars:
            h = b.get_height()
            axes[1].text(b.get_x() + b.get_width() / 2, h + 0.1, f"{h:.2f}", ha="center", fontsize=8.5, fontweight="bold", color=INK)

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(out_dir / "fig4_critic_ablation.png", dpi=180)
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    out_dir = root / "docs" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)

    corpus_dir = root / "data" / "corpus"
    chunks = load_combined_corpus(
        corpus_dir / "pedagogy_math_corpus.jsonl",
        corpus_dir / "aihub_71855_math_sample.json",
        extra_jsonl_paths=[
            corpus_dir / "curriculum_multisubject_2022.jsonl",
            corpus_dir / "primary_sources_ingested.jsonl",
        ],
    )
    lora_data = json.loads((root / "docs" / "lora_before_after_metrics.json").read_text(encoding="utf-8"))
    exp_data = json.loads((root / "docs" / "experiments_report.json").read_text(encoding="utf-8"))

    plot_corpus_eda(chunks, out_dir)
    plot_retriever_before_after(lora_data, out_dir)
    plot_pca_shift(lora_data, out_dir)
    plot_critic_and_ablation(lora_data, exp_data, out_dir)
    print(f"Generated 4 PNG figures in {out_dir}")


if __name__ == "__main__":
    main()
