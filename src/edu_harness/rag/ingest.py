"""CLI utility to bulk-ingest AI-Hub 71855 JSON directories and PDF textbooks into the RAG corpus."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from edu_harness.rag.aihub_71855 import load_aihub_71855_chunks
from edu_harness.rag.retriever import CorpusChunk, chunk_document_text, load_corpus


def ingest_aihub_directory(aihub_dir: str | Path, limit: int = 500) -> list[CorpusChunk]:
    """Walk a downloaded AI-Hub 71855 folder and parse up to `limit` JSON annotations."""
    root = Path(aihub_dir)
    chunks: list[CorpusChunk] = []
    seen: set[str] = set()
    for json_file in sorted(root.rglob("*.json")):
        for chunk in load_aihub_71855_chunks(json_file):
            if chunk.id not in seen:
                chunks.append(chunk)
                seen.add(chunk.id)
                if len(chunks) >= limit:
                    return chunks
    return chunks


def ingest_pdf_file(
    pdf_path: str | Path,
    *,
    source: str,
    category: str = "teacher_guide",
    unit: str = "시계 보기와 규칙 찾기",
) -> list[CorpusChunk]:
    """Extract text from a PDF textbook/guide (requires optional `pypdf`) and chunk it."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    full_text = "\n".join((page.extract_text() or "") for page in reader.pages)
    prefix = Path(pdf_path).stem[:24].replace(" ", "_")
    return chunk_document_text(
        full_text,
        doc_id_prefix=f"pdf-{prefix}",
        source=source,
        category=category,
        unit=unit,
        trust_tier="T2_Teacher_Guide",
        trust_score=0.92,
    )


def merge_and_save_jsonl(base_jsonl: str | Path, new_chunks: list[CorpusChunk], output_jsonl: str | Path) -> int:
    """Append deduplicated chunks to a corpus JSONL file and return total count."""
    existing = load_corpus(base_jsonl) if Path(base_jsonl).exists() else []
    by_id = {c.id: c for c in existing}
    for ch in new_chunks:
        by_id[ch.id] = ch
    out = Path(output_jsonl)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for ch in by_id.values():
            fh.write(json.dumps(asdict(ch), ensure_ascii=False) + "\n")
    return len(by_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest AI-Hub 71855 JSON dir or PDF into corpus JSONL")
    parser.add_argument("--base-corpus", default="data/corpus/pedagogy_math_corpus.jsonl")
    parser.add_argument("--output-corpus", default="data/corpus/pedagogy_math_corpus.jsonl")
    parser.add_argument("--aihub-dir", default="", help="Folder containing downloaded AI-Hub 71855 JSON files")
    parser.add_argument("--pdf", default="", help="Optional textbook/guide PDF to ingest")
    parser.add_argument("--pdf-source", default="초등 수학 교사용 지도서 PDF")
    parser.add_argument("--limit", type=int, default=300)
    args = parser.parse_args()

    collected: list[CorpusChunk] = []
    if args.aihub_dir:
        collected.extend(ingest_aihub_directory(args.aihub_dir, limit=args.limit))
    if args.pdf:
        collected.extend(ingest_pdf_file(args.pdf, source=args.pdf_source))

    total = merge_and_save_jsonl(args.base_corpus, collected, args.output_corpus)
    print(f"Ingested {len(collected)} new chunks -> total {total} chunks in {args.output_corpus}")


if __name__ == "__main__":
    main()
