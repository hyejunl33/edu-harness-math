"""FastAPI web workspace, PDF export, and API for EduHarness Math."""

from __future__ import annotations

import tempfile
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.harness.pdf_export import export_lesson_plan_pdf
from edu_harness.harness.types import LessonRequest
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import compare_retrievers
from edu_harness.runtime import EduRuntime, build_edu_runtime

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_CORPUS = _PROJECT_ROOT / "data" / "corpus" / "pedagogy_math_corpus.jsonl"
_INDEX_PATH = Path(__file__).parent / "static" / "index.html"


@lru_cache(maxsize=1)
def _get_runtime(corpus_path: str = str(_DEFAULT_CORPUS)) -> EduRuntime:
    return build_edu_runtime(corpus_path)


def create_app(corpus_path: Path | None = None) -> FastAPI:
    """Create configured FastAPI application."""
    target_corpus = str(corpus_path or _DEFAULT_CORPUS)
    application = FastAPI(title="EduHarness Math API", version="0.2.0")
    index_html = _INDEX_PATH.read_text(encoding="utf-8")

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/api/status")
    def runtime_status() -> dict[str, object]:
        runtime = _get_runtime(target_corpus)
        return runtime.status_dict()

    @application.get("/", response_class=HTMLResponse)
    def index() -> str:
        return index_html

    @application.get("/presentation", response_class=HTMLResponse)
    def presentation() -> str:
        pres_path = _PROJECT_ROOT / "docs" / "presentation.html"
        if pres_path.exists():
            return pres_path.read_text(encoding="utf-8")
        return "<h1>Presentation not built yet. Run scripts/build_presentation.py</h1>"

    @application.get("/intro_clip.mp4")
    def intro_clip_video() -> FileResponse:
        vid_path = _PROJECT_ROOT / "docs" / "intro_clip.mp4"
        if not vid_path.exists():
            raise HTTPException(status_code=404, detail="intro_clip.mp4 not found")
        return FileResponse(vid_path, media_type="video/mp4")

    @application.get("/demo.mp4")
    def demo_video() -> FileResponse:
        vid_path = _PROJECT_ROOT / "docs" / "demo.mp4"
        if not vid_path.exists():
            raise HTTPException(status_code=404, detail="demo.mp4 not found")
        return FileResponse(vid_path, media_type="video/mp4")

    @application.post("/api/generate")
    def generate(payload: LessonRequest) -> dict:
        runtime = _get_runtime(target_corpus)
        res = runtime.harness.run(payload)
        return {
            "outline": asdict(res.outline),
            "lesson_plan": res.lesson_plan.model_dump(mode="json"),
            "slide_deck": res.slide_deck.model_dump(mode="json"),
            "lesson_plan_markdown": res.lesson_plan_markdown,
            "lesson_plan_html": res.lesson_plan_html,
            "slides_html": res.slides_html,
            "critic_evaluation": asdict(res.critic_evaluation),
            "trace": [asdict(t) for t in res.trace],
            "retrieval_strategy": asdict(res.retrieval_strategy),
            "retrieved_chunks": [
                {
                    "chunk": asdict(r.chunk),
                    "score": r.score,
                    "dense_score": r.dense_score,
                    "lexical_score": r.lexical_score,
                    "rationale": r.rationale,
                }
                for r in res.retrieved_chunks
            ],
        }

    @application.post("/api/lesson-plan/pdf")
    def download_lesson_plan_pdf(payload: LessonRequest) -> Response:
        runtime = _get_runtime(target_corpus)
        res = runtime.harness.run(payload)
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
            pdf_path = Path(tf.name)
        try:
            export_lesson_plan_pdf(res.lesson_plan, pdf_path)
            pdf_bytes = pdf_path.read_bytes()
        finally:
            pdf_path.unlink(missing_ok=True)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="lesson_plan_hwp.pdf"'},
        )

    @application.get("/api/benchmark")
    def benchmark() -> dict:
        runtime = _get_runtime(target_corpus)
        _, eval_ex = build_contrastive_dataset(target_corpus)
        ret_cmp = compare_retrievers(runtime.base_retriever, runtime.ft_retriever, eval_ex, k=5)
        three_way = run_three_way_benchmark(target_corpus)
        return {
            "retriever": asdict(ret_cmp),
            "harness_3way": asdict(three_way),
            "harness_3way_markdown": three_way.to_markdown(),
        }

    return application


app = create_app()
