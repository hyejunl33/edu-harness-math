"""Ingest real primary Korean textbook/curriculum PDFs, HWPX lesson plans, and public HF math data.

Produces `data/corpus/primary_sources_ingested.jsonl` with rich provenance metadata
and clean sliding-window chunking (`max_chars=420, overlap=60`) ready for 3-Stage FT-RAG.
"""

from __future__ import annotations

import json
import re
import subprocess
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import asdict
from pathlib import Path

from edu_harness.rag.retriever import CorpusChunk, chunk_document_text

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_OUT_JSONL = _PROJECT_ROOT / "data" / "corpus" / "primary_sources_ingested.jsonl"

# Curated primary educational source manifests (local textbooks, teacher guides, 2022 curriculum PDFs/HWPX)
_PRIMARY_PDFS: list[dict[str, object]] = [
    {
        "path": "/home/hy3jun/문서/카카오톡 받은 파일/TalkFile_초등수학교육론.pdf",
        "prefix": "textbook-mathed",
        "source": "2022 개정 수학과 교육과정 반영 초등수학교육론(원전 PDF)",
        "category": "pedagogy",
        "subject": "수학",
        "unit": "초등수학교육론",
        "grade": "1-6",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic-Symbolic",
        "trust_tier": "T1_Pedagogy_Theory",
        "trust_score": 0.98,
        "citation": "김진호 외, 2022 개정 수학과 교육과정을 반영한 초등수학교육론 (원전 PDF)",
        "max_chunks": 36,
        "page_ranges": [(1, 60), (61, 140), (141, 220), (221, 320)],
    },
    {
        "path": "/home/hy3jun/문서/카카오톡 받은 파일/도덕3_7_1_교과서.pdf",
        "prefix": "textbook-moral3",
        "source": "초등 3학년 도덕 교과서 (7단원 생명을 소중히 여기는 우리)",
        "category": "curriculum",
        "subject": "도덕",
        "unit": "생명을 소중히 여기는 우리",
        "grade": "3-4",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic",
        "trust_tier": "T1_Curriculum_Law",
        "trust_score": 0.99,
        "citation": "초등 3-2 도덕 국정 교과서 · 7단원 생명을 소중히 여기는 우리",
        "max_chunks": 25,
    },
    {
        "path": "/home/hy3jun/문서/카카오톡 받은 파일/도덕3_7_1_지도서.pdf",
        "prefix": "guide-moral3",
        "source": "초등 3학년 도덕 교사용 지도서 (7단원 생명을 소중히 여기는 우리)",
        "category": "teacher_guide",
        "subject": "도덕",
        "unit": "생명을 소중히 여기는 우리",
        "grade": "3-4",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic",
        "trust_tier": "T2_Teacher_Guide",
        "trust_score": 0.95,
        "citation": "초등 3-2 도덕 교사용 지도서 · 7단원 단원 취지 및 지도 중점",
        "max_chunks": 45,
    },
    {
        "path": "/home/hy3jun/다운로드/Wk5. 통합교과의 역사 & 2022 개정 통합교과 교육과정(1) (2026.2.).pdf",
        "prefix": "curr-int-wk5",
        "source": "2022 개정 통합교과 교육과정 원천 자료 (역사·개정 방향)",
        "category": "curriculum",
        "subject": "통합교과",
        "unit": "2022 개정 통합교과 교육과정",
        "grade": "1-2",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic",
        "trust_tier": "T1_Curriculum_Law",
        "trust_score": 0.97,
        "citation": "광주교대 통합교과 · 2022 개정 통합교과 교육과정(1)",
        "max_chunks": 20,
    },
    {
        "path": "/home/hy3jun/다운로드/Wk6. 2022 개정 통합교과 교육과정과 교과서(2026.2.).pdf",
        "prefix": "curr-int-wk6",
        "source": "2022 개정 통합교과 교육과정과 교과서 (주제 중심 통합)",
        "category": "curriculum",
        "subject": "통합교과",
        "unit": "2022 개정 통합교과와 교과서",
        "grade": "1-2",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic",
        "trust_tier": "T1_Curriculum_Law",
        "trust_score": 0.97,
        "citation": "광주교대 통합교과 · 2022 개정 통합교과 교육과정과 교과서",
        "max_chunks": 25,
    },
    {
        "path": "/home/hy3jun/문서/카카오톡 받은 파일/통합교과_70문항_텍스트그대로.pdf",
        "prefix": "qa-int-70",
        "source": "2022 개정 통합교과 평가·탐구 70문항 코퍼스",
        "category": "teacher_guide",
        "subject": "통합교과",
        "unit": "통합교과 핵심 개념 및 평가",
        "grade": "1-2",
        "stage": "구체적 조작기",
        "eis": "Iconic-Symbolic",
        "trust_tier": "T2_Teacher_Guide",
        "trust_score": 0.93,
        "citation": "통합교과 2022 개정 교육과정 70문항 정제 데이터",
        "max_chunks": 24,
    },
    {
        "path": "/home/hy3jun/다운로드/사회과교육과정변천2.pdf",
        "prefix": "curr-soc-hist",
        "source": "초등 사회과 교육과정 변천 및 핵심 구조 원천 자료",
        "category": "curriculum",
        "subject": "사회",
        "unit": "사회과 교육과정과 탐구",
        "grade": "3-6",
        "stage": "구체적 조작기",
        "eis": "Iconic-Symbolic",
        "trust_tier": "T1_Curriculum_Law",
        "trust_score": 0.96,
        "citation": "초등 사회과교육Ⅰ · 사회과 교육과정 변천 및 구조",
        "max_chunks": 25,
    },
]

_PRIMARY_HWPXS: list[dict[str, object]] = [
    {
        "path": "/home/hy3jun/다운로드/수학과교육 5조 레포트 수업시연안 수정2.hwpx",
        "prefix": "hwpx-demo-plan",
        "source": "초등 교대 모의수업 시연 지도안 (HWPX 원천)",
        "category": "lesson_format",
        "subject": "사회",
        "unit": "모의수업 지도안 사례",
        "grade": "3-4",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic",
        "trust_tier": "T2_Teacher_Guide",
        "trust_score": 0.92,
        "citation": "초등 교대 모의수업 지도안 원천 HWPX",
        "max_chunks": 20,
    },
    {
        "path": "/home/hy3jun/문서/카카오톡 받은 파일/수학튼튼.hwpx",
        "prefix": "hwpx-math-support",
        "source": "초등 수학 기초학력 진단·교구활용 지도 자료 (HWPX 원천)",
        "category": "teacher_guide",
        "subject": "수학",
        "unit": "초등 수학 기초학력 및 교구활용",
        "grade": "1-2",
        "stage": "구체적 조작기",
        "eis": "Enactive-Iconic",
        "trust_tier": "T2_Teacher_Guide",
        "trust_score": 0.94,
        "citation": "초등 수학 기초학력 진단 및 교구활용 지도서 HWPX",
        "max_chunks": 10,
    },
]


def _clean_korean_text(raw: str) -> str:
    """Remove page-number artifacts, control chars, and excessive whitespace."""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", raw)
    # Remove isolated page numbers and image placeholder boilerplate
    text = re.sub(r"그림입니다\.?\s*원본 그림의 이름:[^\n]+", " ", text)
    text = re.sub(r"원본 그림의 크기:[^\n]+", " ", text)
    text = re.sub(r"(?m)^\s*[-–—]?\s*\d{1,3}\s*[-–—]?\s*$", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _extract_pdf_text(pdf_path: Path, page_ranges: list[tuple[int, int]] | None = None) -> str:
    if not pdf_path.exists():
        return ""
    if not page_ranges:
        res = subprocess.run(
            ["pdftotext", str(pdf_path), "-"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return _clean_korean_text(res.stdout)

    parts: list[str] = []
    for start_p, end_p in page_ranges:
        res = subprocess.run(
            ["pdftotext", "-f", str(start_p), "-l", str(end_p), str(pdf_path), "-"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        cleaned = _clean_korean_text(res.stdout)
        if cleaned:
            parts.append(cleaned)
    return " ".join(parts)


def _extract_hwpx_text(hwpx_path: Path) -> str:
    if not hwpx_path.exists():
        return ""
    with zipfile.ZipFile(hwpx_path) as zf:
        parts: list[str] = []
        for name in sorted(zf.namelist()):
            if name.startswith("Contents/section") and name.endswith(".xml"):
                root = ET.fromstring(zf.read(name))
                parts.extend(t.strip() for t in root.itertext() if t and t.strip())
    return _clean_korean_text(" ".join(parts))


def _is_quality_chunk(text: str) -> bool:
    """Filter low-information fragments (TOC dots, pure numbers, <70 chars)."""
    if len(text) < 70:
        return False
    korean_chars = len(re.findall(r"[가-힣]", text))
    if korean_chars < 25:
        return False
    if text.count("·") > 25 or text.count(".") > 35:
        return False
    return True


def _sample_even(chunks: list[CorpusChunk], limit: int) -> list[CorpusChunk]:
    if len(chunks) <= limit:
        return chunks
    step = len(chunks) / limit
    return [chunks[int(i * step)] for i in range(limit)]


def fetch_hf_orca_math_korean(limit: int = 60) -> list[CorpusChunk]:
    """Fetch public Korean elementary math word problems from HuggingFace Datasets Server API."""
    url = (
        "https://datasets-server.huggingface.co/rows"
        "?dataset=kuotient%2Forca-math-word-problems-193k-korean"
        f"&config=default&split=train&offset=0&length={limit}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "EduHarness-RAG-Ingest/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"[WARN] HF orca-math fetch skipped: {exc}")
        return []

    out: list[CorpusChunk] = []
    for idx, row_wrap in enumerate(payload.get("rows", [])):
        row = row_wrap.get("row", {})
        q = str(row.get("question") or "").strip()
        a = str(row.get("answer") or "").strip()
        if not q or not a:
            continue
        merged = _clean_korean_text(f"초등 수학 서술형 문제: {q} | 풀이 단계: {a}")[:420]
        if not _is_quality_chunk(merged):
            continue
        out.append(
            CorpusChunk(
                id=f"hf-orca-math-{idx + 1:03d}",
                source="HuggingFace kuotient/orca-math-word-problems-193k-korean",
                category="hf_open_math",
                subject="수학",
                unit="초등 수학 서술형 문제 해결",
                grade="1-6",
                stage="구체적 조작기",
                eis="Iconic-Symbolic",
                text=merged,
                trust_tier="T2_HF_OpenMath",
                trust_score=0.91,
                citation="HuggingFace Datasets · kuotient/orca-math-word-problems-193k-korean",
            )
        )
    return out


def fetch_hf_kmmlu_balanced(limit_per_subject: int = 18) -> list[CorpusChunk]:
    """Fetch public Korean curriculum QA items from HAERAE-HUB/KMMLU for cross-subject balance."""
    configs = [
        ("Education", "공통", "교육학·교수학습 원리", "pedagogy"),
        ("Biology", "과학", "생명·식물·자연 탐구", "curriculum"),
        ("Korean-History", "사회", "한국사·문화유산과 사회", "curriculum"),
        ("Political-Science-and-Sociology", "도덕", "공동체·공정·시민 윤리", "curriculum"),
    ]
    out: list[CorpusChunk] = []
    for cfg, subj, unit, cat in configs:
        url = (
            "https://datasets-server.huggingface.co/rows"
            f"?dataset=HAERAE-HUB%2FKMMLU&config={cfg}&split=test&offset=0&length={limit_per_subject}"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "EVA-Magi-RAG-Ingest/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            print(f"[WARN] KMMLU {cfg} skipped: {exc}")
            continue
        ans_map = {1: "A", 2: "B", 3: "C", 4: "D"}
        for idx, row_wrap in enumerate(payload.get("rows", [])):
            row = row_wrap.get("row", {})
            q = str(row.get("question") or "").strip()
            a_idx = row.get("answer")
            ans_key = ans_map.get(a_idx, "A")
            ans_txt = str(row.get(ans_key) or "").strip()
            if not q or not ans_txt:
                continue
            merged = _clean_korean_text(f"[{subj} 핵심 탐구 개념] 질문: {q} | 핵심 개념 정답: {ans_txt}")[:420]
            if not _is_quality_chunk(merged):
                continue
            out.append(
                CorpusChunk(
                    id=f"hf-kmmlu-{cfg.lower()[:8]}-{idx + 1:02d}",
                    source=f"HuggingFace HAERAE-HUB/KMMLU ({cfg})",
                    category=cat,
                    subject=subj,
                    unit=unit,
                    grade="3-6",
                    stage="구체적 조작기",
                    eis="Iconic-Symbolic",
                    text=merged,
                    trust_tier="HF_KMMLU",
                    trust_score=0.92,
                    citation=f"HAERAE-HUB/KMMLU ({cfg})",
                )
            )
    return out


def build_primary_corpus(out_path: Path = _OUT_JSONL) -> list[CorpusChunk]:
    """Extract, clean, chunk, deduplicate, and write balanced primary sources to JSONL."""
    all_chunks: list[CorpusChunk] = []
    seen_prefixes: set[str] = set()
    total_raw_pdf = 0
    total_clean_pdf = 0

    for spec in _PRIMARY_PDFS:
        pdf_path = Path(str(spec["path"]))
        text = _extract_pdf_text(pdf_path, spec.get("page_ranges"))  # type: ignore[arg-type]
        if not text:
            continue
        raw_chunks = chunk_document_text(
            text,
            doc_id_prefix=str(spec["prefix"]),
            source=str(spec["source"]),
            category=str(spec["category"]),
            unit=str(spec["unit"]),
            grade=str(spec["grade"]),
            stage=str(spec["stage"]),
            eis=str(spec["eis"]),
            trust_tier=str(spec["trust_tier"]),
            trust_score=float(spec["trust_score"]),  # type: ignore[arg-type]
            citation=str(spec["citation"]),
            max_chars=420,
            overlap=60,
        )
        total_raw_pdf += len(raw_chunks)
        # Apply subject metadata & quality filter
        filtered: list[CorpusChunk] = []
        for c in raw_chunks:
            if not _is_quality_chunk(c.text):
                continue
            sig = c.text[:60]
            if sig in seen_prefixes:
                continue
            seen_prefixes.add(sig)
            filtered.append(
                CorpusChunk(
                    id=c.id,
                    source=c.source,
                    category=c.category,
                    unit=c.unit,
                    grade=c.grade,
                    stage=c.stage,
                    eis=c.eis,
                    text=c.text,
                    subject=str(spec["subject"]),
                    trust_tier=c.trust_tier,
                    trust_score=c.trust_score,
                    citation=c.citation,
                )
            )
        total_clean_pdf += len(filtered)
        picked = _sample_even(filtered, int(spec["max_chunks"]))  # type: ignore[arg-type]
        print(f"PDF ingested: {pdf_path.name} -> {len(picked)} balanced (clean={len(filtered)} / raw={len(raw_chunks)})")
        all_chunks.extend(picked)

    for spec in _PRIMARY_HWPXS:
        hwpx_path = Path(str(spec["path"]))
        text = _extract_hwpx_text(hwpx_path)
        if not text:
            continue
        raw_chunks = chunk_document_text(
            text,
            doc_id_prefix=str(spec["prefix"]),
            source=str(spec["source"]),
            category=str(spec["category"]),
            unit=str(spec["unit"]),
            grade=str(spec["grade"]),
            stage=str(spec["stage"]),
            eis=str(spec["eis"]),
            trust_tier=str(spec["trust_tier"]),
            trust_score=float(spec["trust_score"]),  # type: ignore[arg-type]
            citation=str(spec["citation"]),
            max_chars=420,
            overlap=60,
        )
        filtered = [
            CorpusChunk(
                id=c.id,
                source=c.source,
                category=c.category,
                unit=c.unit,
                grade=c.grade,
                stage=c.stage,
                eis=c.eis,
                text=c.text,
                subject=str(spec["subject"]),
                trust_tier=c.trust_tier,
                trust_score=c.trust_score,
                citation=c.citation,
            )
            for c in raw_chunks
            if _is_quality_chunk(c.text)
        ]
        picked = _sample_even(filtered, int(spec["max_chunks"]))  # type: ignore[arg-type]
        print(f"HWPX ingested: {hwpx_path.name} -> {len(picked)} chunks")
        all_chunks.extend(picked)

    hf_chunks = fetch_hf_orca_math_korean(limit=24)
    print(f"HF orca-math-korean ingested -> {len(hf_chunks)} chunks")
    all_chunks.extend(hf_chunks)

    kmmlu_chunks = fetch_hf_kmmlu_balanced(limit_per_subject=18)
    print(f"HF KMMLU cross-subject ingested -> {len(kmmlu_chunks)} chunks")
    all_chunks.extend(kmmlu_chunks)

    # Save exact ingestion & noise-filtering diagnostics for engineering EDA
    eda_stats_path = _PROJECT_ROOT / "docs" / "eda_ingestion_stats.json"
    eda_stats_path.write_text(
        json.dumps(
            {
                "raw_pdf_chunks_before_filter": total_raw_pdf,
                "clean_pdf_chunks_after_filter": total_clean_pdf,
                "noise_filtered_count": total_raw_pdf - total_clean_pdf,
                "noise_filter_ratio": round((total_raw_pdf - total_clean_pdf) / max(total_raw_pdf, 1), 4),
                "balanced_selected_chunks": len(all_chunks),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for ch in all_chunks:
            fh.write(json.dumps(asdict(ch), ensure_ascii=False) + "\n")
    print(f"Wrote {len(all_chunks)} primary-source chunks to {out_path}")
    return all_chunks


if __name__ == "__main__":
    build_primary_corpus()
