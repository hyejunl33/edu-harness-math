"""FastAPI web workspace and API for EduHarness Math."""

from __future__ import annotations

from dataclasses import asdict
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from edu_harness.harness.benchmark import run_three_way_benchmark
from edu_harness.harness.orchestrator import LessonHarness, LessonRequest
from edu_harness.ml.critic_model import PedagogicalCritic
from edu_harness.ml.retriever_dataset import build_contrastive_dataset
from edu_harness.ml.retriever_eval import MetricContrastiveAdapter, compare_retrievers
from edu_harness.rag.retriever import EduRetriever, load_corpus

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_DEFAULT_CORPUS = _PROJECT_ROOT / "data" / "corpus" / "pedagogy_math_corpus.jsonl"


class GeneratePayload(BaseModel):
    """API request body for generating lesson plan + p5.js slide deck."""

    grade: int = Field(default=2, ge=1, le=2)
    unit: str = "시계 보기와 규칙 찾기"
    topic: str = "몇 시 몇 분을 알고 시계로 나타내기"
    lesson_number: str = "2/6"
    textbook_pages: str = "94~97쪽"
    focus_misconception: str = "2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류"
    widget_focus: str = "auto"


@lru_cache(maxsize=1)
def _get_runtime(corpus_path: str = str(_DEFAULT_CORPUS)) -> tuple[LessonHarness, EduRetriever, EduRetriever]:
    chunks = load_corpus(corpus_path)
    train_ex, _ = build_contrastive_dataset(corpus_path)
    adapter = MetricContrastiveAdapter.fit(train_ex, chunks, epochs=35)
    base_retriever = EduRetriever(chunks)
    ft_retriever = EduRetriever(chunks, dense_embed_fn=adapter.embed_texts, dense_weight=0.7)
    critic = PedagogicalCritic.fit_from_dataset()
    harness = LessonHarness(retriever=ft_retriever, critic=critic, max_iterations=3)
    return harness, base_retriever, ft_retriever


_INDEX_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EduHarness Math · 초등 1~2학년 배움중심수업안 & p5.js 교구 에이전트</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: 'Pretendard', -apple-system, sans-serif; background: #F1F5F9; color: #0F172A; }
    header {
      background: #0F172A; color: #F8FAFC; padding: 18px 28px;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
    }
    header h1 { margin: 0; font-size: 20px; }
    header p { margin: 4px 0 0; font-size: 13px; color: #94A3B8; }
    .container {
      display: grid; grid-template-columns: 360px 1fr; gap: 20px;
      max-width: 1440px; margin: 20px auto; padding: 0 20px;
    }
    @media (max-width: 980px) { .container { grid-template-columns: 1fr; } }
    .panel {
      background: #FFFFFF; border-radius: 14px; padding: 20px;
      border: 1px solid #E2E8F0; box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    }
    label { display: block; font-size: 13px; font-weight: 700; margin: 12px 0 6px; color: #334155; }
    input, select, textarea {
      width: 100%; padding: 10px 12px; border: 1px solid #CBD5E1; border-radius: 8px;
      font-size: 14px; font-family: inherit;
    }
    .btn {
      width: 100%; margin-top: 14px; padding: 12px; border: none; border-radius: 10px;
      background: #2563EB; color: white; font-weight: 700; font-size: 15px; cursor: pointer;
    }
    .btn.secondary { background: #0F172A; margin-top: 8px; }
    .preset-row { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
    .preset-chip {
      padding: 6px 10px; border-radius: 999px; border: 1px solid #BFDBFE;
      background: #EFF6FF; color: #1E40AF; font-size: 12px; font-weight: 600; cursor: pointer;
    }
    .tabs { display: flex; gap: 8px; flex-wrap: wrap; border-bottom: 1px solid #E2E8F0; padding-bottom: 12px; margin-bottom: 16px; }
    .tab-btn {
      padding: 8px 14px; border-radius: 8px; border: 1px solid #CBD5E1;
      background: #F8FAFC; font-weight: 700; cursor: pointer;
    }
    .tab-btn.active { background: #2563EB; color: white; border-color: #2563EB; }
    .tab-pane { display: none; }
    .tab-pane.active { display: block; }
    iframe { width: 100%; height: 640px; border: 1px solid #CBD5E1; border-radius: 12px; background: #0F172A; }
    pre {
      background: #0F172A; color: #E2E8F0; padding: 16px; border-radius: 10px;
      overflow-x: auto; white-space: pre-wrap; line-height: 1.55; font-size: 13px;
    }
    .card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 16px; }
    .metric-card { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px; }
    .metric-card strong { display: block; font-size: 22px; color: #2563EB; }
    .rag-item { border-left: 4px solid #2563EB; background: #F8FAFC; padding: 10px 14px; border-radius: 6px; margin-bottom: 10px; }
    .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; background: #DBEAFE; color: #1E40AF; }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>EduHarness Math · 초등 1~2학년 교육철학 RAG + Critic 하네스</h1>
      <p>교대 수학교육론(구체적 조작기·브루너 EIS) FT-RAG · 배움중심수업안 Critic 루프 · p5.js 인터랙티브 교구 슬라이드</p>
    </div>
    <span class="badge" style="background:#10B981;color:#ECFDF5;">Prototype v0.1</span>
  </header>

  <div class="container">
    <aside class="panel">
      <div class="preset-row">
        <button class="preset-chip" type="button" onclick="applyPreset('clock')">예시1: 몇 시 몇 분(시침 경계)</button>
        <button class="preset-chip" type="button" onclick="applyPreset('pattern')">예시2: 규칙 찾기(반복 마디)</button>
      </div>
      <label>학년</label>
      <select id="grade"><option value="1">1학년</option><option value="2" selected>2학년</option></select>

      <label>단원</label>
      <input id="unit" value="시계 보기와 규칙 찾기" />

      <label>배움 주제</label>
      <input id="topic" value="몇 시 몇 분을 알고 시계로 나타내기" />

      <label>차시 / 교과서 쪽수</label>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <input id="lesson_number" value="2/6" />
        <input id="textbook_pages" value="94~97쪽" />
      </div>

      <label>핵심 교정 오개념</label>
      <textarea id="focus_misconception" rows="2">2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류</textarea>

      <label>p5.js 교구 위젯</label>
      <select id="widget_focus">
        <option value="auto" selected>자동 선택</option>
        <option value="clock">기어 연동 모형시계</option>
        <option value="pattern">규칙 찾기 패턴 블록</option>
      </select>

      <button class="btn" id="run-btn" type="button" onclick="runHarness()">하네스 실행 (수업안 + p5.js 생성)</button>
      <button class="btn secondary" type="button" onclick="openFullscreenSlides()">p5.js 슬라이드 새 창으로 열기</button>
      <button class="btn secondary" type="button" onclick="loadBenchmarks()">3-Way ML 벤치마크 조회</button>
    </aside>

    <section class="panel">
      <div class="tabs">
        <button class="tab-btn active" onclick="switchTab('slides', this)">1. p5.js 인터랙티브 슬라이드</button>
        <button class="tab-btn" onclick="switchTab('plan', this)">2. 배움중심수업안 (HWP 양식)</button>
        <button class="tab-btn" onclick="switchTab('trace', this)">3. FT-RAG 출처 & Critic 검증 루프</button>
        <button class="tab-btn" onclick="switchTab('bench', this)">4. ML 정량 벤치마크</button>
      </div>

      <div id="tab-slides" class="tab-pane active">
        <iframe id="slides-frame" title="p5.js Interactive Slides"></iframe>
      </div>
      <div id="tab-plan" class="tab-pane">
        <pre id="plan-md">실행 버튼을 누르면 배움중심수업안이 생성됩니다.</pre>
      </div>
      <div id="tab-trace" class="tab-pane">
        <div id="critic-cards" class="card-grid"></div>
        <h3>Critic Refinement 루프 로그</h3>
        <div id="trace-list"></div>
        <h3>FT-RAG 검색 근거</h3>
        <div id="rag-list"></div>
      </div>
      <div id="tab-bench" class="tab-pane">
        <pre id="bench-md">왼쪽 '3-Way ML 벤치마크 조회' 버튼을 눌러 정량 비교 결과를 확인하세요.</pre>
      </div>
    </section>
  </div>

  <script>
    let latestSlidesHtml = "";

    function applyPreset(kind) {
      if (kind === "clock") {
        document.getElementById("grade").value = "2";
        document.getElementById("topic").value = "몇 시 몇 분을 알고 시계로 나타내기";
        document.getElementById("lesson_number").value = "2/6";
        document.getElementById("focus_misconception").value = "2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류";
        document.getElementById("widget_focus").value = "clock";
      } else {
        document.getElementById("grade").value = "2";
        document.getElementById("topic").value = "물체·무늬·시각 배열에서 규칙 찾기";
        document.getElementById("lesson_number").value = "4/6";
        document.getElementById("focus_misconception").value = "반복 마디를 묶지 않고 마지막 원소만 보고 추측하는 오류";
        document.getElementById("widget_focus").value = "pattern";
      }
      runHarness();
    }

    function switchTab(name, btn) {
      document.querySelectorAll(".tab-pane").forEach(el => el.classList.remove("active"));
      document.querySelectorAll(".tab-btn").forEach(el => el.classList.remove("active"));
      document.getElementById("tab-" + name).classList.add("active");
      btn.classList.add("active");
    }

    async function runHarness() {
      const btn = document.getElementById("run-btn");
      btn.textContent = "하네스 실행 중...";
      btn.disabled = true;
      try {
        const res = await fetch("/api/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            grade: Number(document.getElementById("grade").value),
            unit: document.getElementById("unit").value,
            topic: document.getElementById("topic").value,
            lesson_number: document.getElementById("lesson_number").value,
            textbook_pages: document.getElementById("textbook_pages").value,
            focus_misconception: document.getElementById("focus_misconception").value,
            widget_focus: document.getElementById("widget_focus").value,
          }),
        });
        const data = await res.json();
        latestSlidesHtml = data.slides_html;
        document.getElementById("slides-frame").srcdoc = latestSlidesHtml;
        document.getElementById("plan-md").textContent = data.lesson_plan_markdown;

        const ev = data.critic_evaluation;
        document.getElementById("critic-cards").innerHTML = `
          <div class="metric-card"><span>총점 (5.0)</span><strong>${ev.overall_score}</strong></div>
          <div class="metric-card"><span>구체적 조작기 적합성</span><strong>${ev.scores.developmental_appropriateness}/5</strong></div>
          <div class="metric-card"><span>브루너 EIS 흐름</span><strong>${ev.scores.eis_progression}/5</strong></div>
          <div class="metric-card"><span>HWP 양식 준수</span><strong>${ev.scores.lesson_format_compliance}/5</strong></div>
        `;
        document.getElementById("trace-list").innerHTML = data.trace.map(t => `
          <div class="rag-item">
            <span class="badge">Iter ${t.iteration} · ${t.action}</span>
            <strong>점수 ${t.critic_eval.overall_score} (${t.critic_eval.passed ? "PASS" : "REFINE"})</strong>
            <div>${t.critic_eval.feedback.join(" / ")}</div>
          </div>
        `).join("");
        document.getElementById("rag-list").innerHTML = data.retrieved_chunks.map(r => `
          <div class="rag-item">
            <span class="badge">${r.chunk.category} · ${r.chunk.eis}</span>
            <strong>${r.chunk.source}</strong> (score: ${r.score.toFixed(3)})
            <div>${r.chunk.text}</div>
          </div>
        `).join("");
      } finally {
        btn.textContent = "하네스 실행 (수업안 + p5.js 생성)";
        btn.disabled = false;
      }
    }

    function openFullscreenSlides() {
      if (!latestSlidesHtml) return;
      const win = window.open("", "_blank");
      if (win) {
        win.document.open();
        win.document.write(latestSlidesHtml);
        win.document.close();
      }
    }

    async function loadBenchmarks() {
      const res = await fetch("/api/benchmark");
      const data = await res.json();
      document.getElementById("bench-md").textContent =
        "### 1. Retriever Contrastive FT (Held-out Eval)\\n" +
        `Base Recall@3: ${data.retriever.base.recall_at_k}, MRR: ${data.retriever.base.mrr}\\n` +
        `FT   Recall@3: ${data.retriever.ft.recall_at_k}, MRR: ${data.retriever.ft.mrr}\\n\\n` +
        "### 2. 3-Way Lesson Harness Benchmark\\n" +
        data.harness_3way_markdown;
      document.querySelectorAll(".tab-btn")[3].click();
    }

    window.addEventListener("DOMContentLoaded", runHarness);
  </script>
</body>
</html>
"""


def create_app(corpus_path: Path | None = None) -> FastAPI:
    """Create configured FastAPI application."""
    target_corpus = str(corpus_path or _DEFAULT_CORPUS)
    application = FastAPI(title="EduHarness Math API", version="0.1.0")

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/", response_class=HTMLResponse)
    def index() -> str:
        return _INDEX_HTML

    @application.post("/api/generate")
    def generate(payload: GeneratePayload) -> dict:
        harness, _, _ = _get_runtime(target_corpus)
        res = harness.run(LessonRequest(**payload.model_dump()))
        return {
            "lesson_plan": res.lesson_plan.model_dump(mode="json"),
            "slide_deck": res.slide_deck.model_dump(mode="json"),
            "lesson_plan_markdown": res.lesson_plan_markdown,
            "slides_html": res.slides_html,
            "critic_evaluation": asdict(res.critic_evaluation),
            "trace": [asdict(t) for t in res.trace],
            "retrieved_chunks": [
                {"chunk": asdict(r.chunk), "score": r.score} for r in res.retrieved_chunks
            ],
        }

    @application.get("/api/benchmark")
    def benchmark() -> dict:
        _, base_ret, ft_ret = _get_runtime(target_corpus)
        _, eval_ex = build_contrastive_dataset(target_corpus)
        ret_cmp = compare_retrievers(base_ret, ft_ret, eval_ex, k=3)
        three_way = run_three_way_benchmark(target_corpus)
        return {
            "retriever": asdict(ret_cmp),
            "harness_3way": asdict(three_way),
            "harness_3way_markdown": three_way.to_markdown(),
        }

    return application


app = create_app()
