"""Adapter for AI-Hub dataset 71855 ('교과 단계별 교과 데이터') text, captions, and QA pairs."""

from __future__ import annotations

import json
from pathlib import Path

from edu_harness.rag.retriever import CorpusChunk


def load_aihub_71855_chunks(json_path: str | Path) -> list[CorpusChunk]:
    """Parse AI-Hub 71855 JSON records into CorpusChunks with T2_AIHub_71855 provenance.

    Supports both bundled normalized sample format (``{"records": [...]}``) and raw
    AI-Hub 71855 per-page JSON annotations containing ``learning_info``/``annotation``.
    """
    path = Path(json_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    records = payload.get("records", payload if isinstance(payload, list) else [payload])

    chunks: list[CorpusChunk] = []
    for idx, rec in enumerate(records):
        rec_id = str(rec.get("id") or f"aihub-71855-{idx + 1:03d}")
        grade = str(rec.get("grade") or rec.get("learning_info", {}).get("grade", "1-2"))
        unit = str(rec.get("unit") or rec.get("learning_info", {}).get("unit", "시계 보기와 규칙 찾기"))
        std = str(rec.get("achievement_standard") or rec.get("learning_info", {}).get("achievement_standard", ""))
        text_body = str(rec.get("text_content") or rec.get("annotation", {}).get("text", "")).strip()
        caption = str(rec.get("image_caption") or rec.get("annotation", {}).get("image_caption", "")).strip()

        qa_items = rec.get("qa_pairs") or rec.get("annotation", {}).get("qa_pairs") or []
        qa_text = " ".join(
            f"Q: {qa.get('question', '')} A: {qa.get('answer', '')}" for qa in qa_items
        ).strip()

        merged = " ".join(part for part in (std, text_body, caption, qa_text) if part).strip()
        if not merged:
            continue

        chunks.append(
            CorpusChunk(
                id=rec_id,
                source=str(rec.get("source") or "AI-Hub 71855 교과 단계별 교과 데이터"),
                category="aihub_71855",
                unit=unit,
                grade=grade,
                stage="구체적 조작기",
                eis=str(rec.get("eis") or "Enactive-Iconic"),
                text=merged,
                trust_tier="T2_AIHub_71855",
                trust_score=0.92,
                citation=f"AI-Hub Dataset #71855 ({std or unit})",
            )
        )
    return chunks
