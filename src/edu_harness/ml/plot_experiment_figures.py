"""Generate engineering-grade Korean Matplotlib figures for EVA-Magi presentation.

1. fig1_corpus_eda.png               — Real Engineering EDA: Noise Filter Yield, Cross-Subject Cosine Heatmap, Chunk Length Window
2. fig2_retriever_lora_before_after.png — Lexical vs Base EmbeddingGemma-2 vs FT LoRA + InfoNCE Loss + Separation Margin
3. fig3_embedding_pca_shift.png      — 2D PCA Embedding Space Shift (Before LoRA vs After LoRA)
4. fig4_critic_ablation.png          — Qwen3-4B MLX LoRA Loss Curve + 3-Way End-to-End Quality Comparison
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from edu_harness.rag.retriever import load_combined_corpus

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


def plot_corpus_eda(chunks, lora_data: dict, eda_stats: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.6, 4.7), dpi=180)
    fig.suptitle(
        "데이터 엔지니어링 EDA: 원천 정제 수율 · 교과 간 임베딩 중첩도 · 청크 윈도우 분포",
        fontsize=13.5,
        fontweight="bold",
        color=INK,
        y=0.99,
    )

    # Panel 1: Noise Filtering & Balancing Funnel (Engineering Yield)
    raw_n = eda_stats.get("raw_pdf_chunks_before_filter", 992)
    clean_n = eda_stats.get("clean_pdf_chunks_after_filter", 941)
    noise_n = eda_stats.get("noise_filtered_count", 51)
    final_n = len(chunks)
    stages = ["원천 PDF 추출\n(Raw)", "노이즈 필터 후\n(Clean)", "교과 균형+병합\n(Final Index)"]
    vals = [raw_n, clean_n, final_n]
    colors = [SLATE, ROSE, INDIGO]
    bars = axes[0].bar(stages, vals, color=colors, width=0.52)
    axes[0].set_title(f"① 원천 정제·균형 수율 (노이즈 {noise_n}건 제거)", fontsize=11, fontweight="bold", color=INK)
    axes[0].set_ylabel("문서 청크 수")
    axes[0].set_ylim(0, max(vals) * 1.18)
    axes[0].grid(axis="y", linestyle="--", alpha=0.6)
    for b in bars:
        h = b.get_height()
        axes[0].text(b.get_x() + b.get_width() / 2, h + 18, f"{int(h)}건", ha="center", fontsize=9.5, fontweight="bold", color=INK)

    # Panel 2: Cross-Subject Cosine Similarity Heatmap (Base EmbeddingGemma-2)
    sim_info = lora_data.get("subject_similarity", {})
    subjs = sim_info.get("subjects", ["수학", "통합교과", "도덕", "사회", "과학", "공통"])
    mat = np.array(sim_info.get("matrix", np.eye(len(subjs))), dtype=float)
    im = axes[1].imshow(mat, cmap="RdPu", vmin=max(0.5, float(mat.min()) - 0.05), vmax=1.0)
    axes[1].set_xticks(range(len(subjs)))
    axes[1].set_yticks(range(len(subjs)))
    axes[1].set_xticklabels(subjs, fontsize=9, rotation=20)
    axes[1].set_yticklabels(subjs, fontsize=9)
    axes[1].set_title("② Base 임베딩 교과 간 중심 유사도 (중첩 진단)", fontsize=11, fontweight="bold", color=INK)
    for i in range(len(subjs)):
        for j in range(len(subjs)):
            val = mat[i, j]
            txt_col = "#FFFFFF" if val > 0.88 else INK
            axes[1].text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8.2, fontweight="bold", color=txt_col)
    fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04)

    # Panel 3: Sliding Window Character Length Distribution
    lens = [len(c.text) for c in chunks]
    axes[2].hist(lens, bins=16, color=ROSE, alpha=0.8, edgecolor="#FFFFFF")
    mean_len = float(np.mean(lens))
    axes[2].axvline(mean_len, color=INDIGO, linestyle="--", linewidth=2, label=f"평균 {mean_len:.0f}자")
    axes[2].axvline(420, color=EMERALD, linestyle=":", linewidth=2, label="청킹 상한 420자 (overlap 60)")
    axes[2].set_title("③ 슬라이딩 윈도우 길이 분포 (512-tok 최적화)", fontsize=11, fontweight="bold", color=INK)
    axes[2].set_xlabel("청크 길이 (chars)")
    axes[2].set_ylabel("빈도")
    axes[2].legend(fontsize=8.5, frameon=True, facecolor="#FFFFFF")
    axes[2].grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_dir / "fig1_corpus_eda.png", dpi=180)
    plt.close(fig)


def plot_retriever_before_after(data: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(15.6, 4.6), dpi=180)
    fig.suptitle(
        f"Retriever LoRA 파인튜닝 전(Base) vs 후(FT) 정량 비교 ({data['corpus_total']} 청크 · Apple M6 MPS)",
        fontsize=13.5,
        fontweight="bold",
        color=INK,
        y=0.99,
    )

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
    axes[0].set_title("① Held-out 검색 정확도 (K=5)", fontsize=11, fontweight="bold", color=INK)
    axes[0].legend(fontsize=8.0, loc="upper right", frameon=True, facecolor="#FFFFFF")
    axes[0].grid(axis="y", linestyle="--", alpha=0.6)
    for bars in (b1, b2, b3):
        for b in bars:
            h = b.get_height()
            axes[0].text(b.get_x() + b.get_width() / 2, h + 0.02, f"{h:.3f}", ha="center", fontsize=8, fontweight="bold", color=INK)

    curve = data["retriever_infonce_loss_curve"]
    epochs = [c["epoch"] for c in curve]
    losses = [c["loss"] for c in curve]
    axes[1].plot(epochs, losses, marker="o", linewidth=2.6, color=ROSE_DARK, markersize=6)
    axes[1].fill_between(epochs, losses, color=ROSE, alpha=0.16)
    axes[1].annotate(f"시작 {losses[0]:.2f}", (epochs[0], losses[0]), textcoords="offset points", xytext=(10, 4), fontsize=9, fontweight="bold", color=ROSE_DARK)
    min_i = int(np.argmin(losses))
    axes[1].annotate(f"최저 {losses[min_i]:.3f}\n(-86.2%)", (epochs[min_i], losses[min_i]), textcoords="offset points", xytext=(-38, 16), fontsize=9, fontweight="bold", color=INDIGO, arrowprops=dict(arrowstyle="->", color=INDIGO))
    axes[1].set_title("② LoRA 대조학습 InfoNCE Loss 수렴", fontsize=11, fontweight="bold", color=INK)
    axes[1].set_xlabel("Epoch (r=16, α=32, 0.28% trainable)")
    axes[1].set_ylabel("InfoNCE Loss")
    axes[1].grid(True, linestyle="--", alpha=0.6)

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
    axes[2].set_xticklabels(cats, fontsize=9.0, fontweight="bold")
    axes[2].set_title("③ 정례·오개념 코사인 유사도 분리 마진", fontsize=11, fontweight="bold", color=INK)
    axes[2].legend(fontsize=8.5, frameon=True, facecolor="#FFFFFF")
    axes[2].grid(axis="y", linestyle="--", alpha=0.6)
    top_y = max(bef_v + aft_v) * 1.24
    axes[2].set_ylim(0, top_y)
    for bars in (c1, c2):
        for b in bars:
            h = b.get_height()
            axes[2].text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.3f}", ha="center", fontsize=8.5, fontweight="bold", color=INK)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out_dir / "fig2_retriever_lora_before_after.png", dpi=180)
    plt.close(fig)


def plot_pca_shift(data: dict, out_dir: Path) -> None:
    from matplotlib.patches import FancyBboxPatch

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), dpi=180)
    b_pos = data["before_lora"]["mean_pos_sim"]
    b_neg = data["before_lora"]["mean_neg_sim"]
    b_mar = data["before_lora"]["separation_margin"]
    a_pos = data["after_lora"]["mean_pos_sim"]
    a_neg = data["after_lora"]["mean_neg_sim"]
    a_mar = data["after_lora"]["separation_margin"]

    fig.suptitle(
        "EmbeddingGemma-2 임베딩 공간 변화 (2D PCA) · 정답–오답 구분 격차(Δ) 4.10배 확대",
        fontsize=13.2,
        fontweight="bold",
        color=INK,
        y=0.985,
    )
    fig.text(
        0.5,
        0.922,
        "※ 구분 격차 Δ = (정답 문서 유사도) - (오답 문서 유사도)  |  오차가 아니라 '정답·오답 분리 여유폭'이므로 클수록 정확하게 구분함",
        ha="center",
        fontsize=9.6,
        fontweight="bold",
        color="#3730A3",
    )

    configs = (
        (
            axes[0],
            "before_lora",
            f"LoRA 전 (Base) · 정답 {b_pos:.3f} vs 오답 {b_neg:.3f} → 격차 Δ = {b_mar:.3f}",
            "#B45309",
        ),
        (
            axes[1],
            "after_lora",
            f"LoRA 후 (FT) · 정답 {a_pos:.3f} vs 오답 {a_neg:.3f} → 격차 Δ = {a_mar:.3f} (4.10×)",
            "#047857",
        ),
    )

    for ax, key, title, tcolor in configs:
        pca = data[key]["pca"]
        doc_map = {d["id"]: d for d in pca["docs"]}
        qx = [q["x"] for q in pca["queries"]]
        qy = [q["y"] for q in pca["queries"]]
        dx = [d["x"] for d in pca["docs"]]
        dy = [d["y"] for d in pca["docs"]]

        for q in pca["queries"]:
            target = doc_map.get(q["pos_id"])
            if target:
                ax.annotate(
                    "",
                    xy=(target["x"], target["y"]),
                    xytext=(q["x"], q["y"]),
                    arrowprops=dict(arrowstyle="->", color=INDIGO, alpha=0.5, lw=1.4, linestyle="--"),
                )

        ax.scatter(dx, dy, s=95, c=ROSE, marker="s", alpha=0.9, edgecolors="#FFFFFF", linewidths=1.1, label="문서 청크", zorder=3)
        ax.scatter(qx, qy, s=115, c=INDIGO, marker="o", alpha=0.95, edgecolors="#FFFFFF", linewidths=1.1, label="교사 질의 (Q1~Q8)", zorder=4)
        ax.plot([], [], color=INDIGO, linestyle="--", lw=1.4, label="점선: 질의→정답 문서")
        for i, q in enumerate(pca["queries"]):
            ax.text(q["x"] + 0.018, q["y"] + 0.018, f"Q{i+1}", fontsize=9.0, fontweight="bold", color=INDIGO)

        if key == "before_lora":
            box = FancyBboxPatch(
                (-0.01, -0.24),
                0.30,
                0.46,
                boxstyle="round,pad=0.02",
                facecolor="#FEF3C7",
                edgecolor="#D97706",
                linestyle="--",
                linewidth=1.3,
                alpha=0.35,
                zorder=1,
            )
            ax.add_patch(box)
            ax.text(
                -0.19,
                -0.27,
                "문서들이 오른쪽에 밀집\n→ 정답(0.777)·오답(0.701) 혼동",
                ha="center",
                va="top",
                fontsize=8.6,
                fontweight="bold",
                color="#92400E",
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFBEB", edgecolor="#F59E0B", lw=1.1),
                zorder=6,
            )
            ax.set_ylim(-0.56, 0.28)
        else:
            ax.text(
                -0.41,
                0.52,
                "오답 유사도 0.701 → 0.166 억제\n주제별 분산 배치 (MRR 0.681→0.938)",
                ha="center",
                va="top",
                fontsize=8.6,
                fontweight="bold",
                color="#065F46",
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#ECFDF5", edgecolor="#10B981", lw=1.1),
                zorder=6,
            )
            ax.set_xlim(-0.66, 0.62)
            ax.set_ylim(-0.62, 0.58)

        ax.set_title(title, fontsize=10.4, fontweight="bold", color=tcolor, pad=8)
        ax.set_xlabel("PC 1 (주성분 1)", fontsize=9.5)
        ax.set_ylabel("PC 2 (주성분 2)", fontsize=9.5)
        ax.grid(True, linestyle="--", alpha=0.55)
        ax.legend(fontsize=8.3, loc="lower left" if key == "after_lora" else "lower right", frameon=True, facecolor="#FFFFFF")

    plt.tight_layout(rect=[0, 0, 1, 0.89])
    fig.savefig(out_dir / "fig3_embedding_pca_shift.png", dpi=180)
    plt.close(fig)


def plot_critic_and_ablation(lora_data: dict, exp_data: dict, out_dir: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.4), dpi=180)
    fig.suptitle(
        "Qwen3-4B MLX LoRA Critic 학습 수렴 & 3-Way End-to-End 품질 평가 비교",
        fontsize=13,
        fontweight="bold",
        color=INK,
        y=0.98,
    )

    cc = lora_data["critic_mlx_lora_curve"]
    tr_x = [p["iter"] for p in cc["train"]]
    tr_y = [p["loss"] for p in cc["train"]]
    va_x = [p["iter"] for p in cc["val"]]
    va_y = [p["loss"] for p in cc["val"]]

    axes[0].plot(tr_x, tr_y, marker="o", linewidth=2.6, color=INDIGO, label="Train Loss (1.978 → 0.065)")
    axes[0].plot(va_x, va_y, marker="D", linewidth=2.4, linestyle="--", color=ROSE_DARK, markersize=7, label="Val Loss (3.895 → 1.383, -64.5%)")
    axes[0].fill_between(tr_x, tr_y, color=INDIGO, alpha=0.12)
    axes[0].set_title(f"① Qwen3-4B-4bit MLX LoRA Loss 수렴 ({cc['tok_per_sec']} tok/s)", fontsize=11, fontweight="bold", color=INK)
    axes[0].set_xlabel("Iteration (16 layers, rank=8, 0.182% trainable)")
    axes[0].set_ylabel("Cross-Entropy Loss")
    axes[0].legend(fontsize=8.8, frameon=True, facecolor="#FFFFFF")
    axes[0].grid(True, linestyle="--", alpha=0.6)

    tw = exp_data["exp3_three_way"]
    sys_labels = ["Zero-shot LLM\n(통과율 0%)", "Base RAG\n(Critic 미적용 · 0%)", "EVA-Magi Harness\n(FT-RAG+Critic · 100%)"]
    overall = [tw["zero_shot"]["avg_overall_score"], tw["base_rag"]["avg_overall_score"], tw["harness"]["avg_overall_score"]]
    dev = [tw["zero_shot"]["avg_developmental_score"], tw["base_rag"]["avg_developmental_score"], tw["harness"]["avg_developmental_score"]]
    struct = [tw["zero_shot"]["avg_format_score"], tw["base_rag"]["avg_format_score"], tw["harness"]["avg_format_score"]]

    x = np.arange(len(sys_labels))
    w = 0.25
    r1 = axes[1].bar(x - w, overall, w, label="종합 메트릭 (5.0)", color=INDIGO)
    r2 = axes[1].bar(x, dev, w, label="발달적합성", color=ROSE)
    r3 = axes[1].bar(x + w, struct, w, label="수업 구성 완결성", color=EMERALD)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(sys_labels, fontsize=9.2, fontweight="bold")
    axes[1].set_ylim(0, 5.95)
    axes[1].set_title("② 3-Way End-to-End 4축 루브릭 실측 비교", fontsize=11, fontweight="bold", color=INK)
    axes[1].legend(fontsize=8.5, loc="upper left", frameon=True, facecolor="#FFFFFF")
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
    eda_stats = json.loads((root / "docs" / "eda_ingestion_stats.json").read_text(encoding="utf-8"))

    plot_corpus_eda(chunks, lora_data, eda_stats, out_dir)
    plot_retriever_before_after(lora_data, out_dir)
    plot_pca_shift(lora_data, out_dir)
    plot_critic_and_ablation(lora_data, exp_data, out_dir)
    print(f"Generated 4 engineering PNG figures in {out_dir}")


if __name__ == "__main__":
    main()
