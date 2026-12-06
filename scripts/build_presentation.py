"""Build self-contained 16:9 Sakura Tech Studio HTML presentation (`docs/presentation.html`).

Embeds all 4 high-DPI Matplotlib PNG figures as base64 data URIs so the deck works offline
both via `file://` and via FastAPI `GET /presentation`, plus an interactive HTML5 `<video>`
slot supporting both `docs/demo.mp4` and drag-and-drop/file-picker local video preview.
"""

from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "figures"
OUT_HTML = ROOT / "docs" / "presentation.html"


def _b64(name: str) -> str:
    raw = (FIG_DIR / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def build_presentation() -> Path:
    fig1 = _b64("fig1_corpus_eda.png")
    fig2 = _b64("fig2_retriever_lora_before_after.png")
    fig3 = _b64("fig3_embedding_pca_shift.png")
    fig4 = _b64("fig4_critic_ablation.png")

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EduHarness AI · 작품 발표자료 (FT-RAG · MLX LoRA Critic · p5.js 3D/2D)</title>
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #FFF7F9;
      --glass: rgba(255, 255, 255, 0.84);
      --border: rgba(235, 178, 203, 0.58);
      --ink: #1A1D24;
      --ink-2: #475569;
      --ink-3: #64748B;
      --rose: #E56E94;
      --rose-deep: #BE185D;
      --rose-soft: #FCE7F3;
      --indigo: #635BFF;
      --indigo-soft: #EEF2FF;
      --emerald: #059669;
      --emerald-soft: #ECFDF5;
      --amber: #D97706;
      --amber-soft: #FFFBEB;
      --font-sans: 'Pretendard', 'NanumGothic', -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: #14121D; color: var(--ink); font-family: var(--font-sans);
      width: 100vw; height: 100vh; overflow: hidden;
      display: flex; align-items: center; justify-content: center;
      word-break: keep-all; -webkit-font-smoothing: antialiased;
    }}
    #deck-viewport {{
      width: 1440px; height: 810px; position: relative; overflow: hidden;
      background: linear-gradient(145deg, #FFF7F9 0%, #FDF2F8 48%, #F6F4FF 100%);
      border-radius: 14px;
      box-shadow: 0 32px 90px rgba(0, 0, 0, 0.55);
      transform-origin: center center;
    }}
    /* Stripe × Slack Sakura Aurora Background */
    .aurora {{
      position: absolute; inset: 0; pointer-events: none; z-index: 0;
      background-image: radial-gradient(rgba(229, 110, 148, 0.16) 1px, transparent 1px);
      background-size: 24px 24px;
    }}
    .orb {{ position: absolute; border-radius: 50%; filter: blur(95px); }}
    .orb-a {{ width: 520px; height: 520px; background: #FFB7C5; opacity: 0.44; top: -180px; left: -120px; }}
    .orb-b {{ width: 500px; height: 500px; background: #DDD6FE; opacity: 0.55; bottom: -190px; right: -80px; }}
    .orb-c {{ width: 340px; height: 340px; background: #FBCFE8; opacity: 0.45; top: 14%; right: 12%; }}

    #progress {{ position: absolute; top: 0; left: 0; height: 5px; background: linear-gradient(90deg, #E56E94, #635BFF); z-index: 40; transition: width 0.25s ease; }}

    .slide {{
      position: absolute; inset: 0; z-index: 5; display: none; flex-direction: column;
      padding: 40px 56px 68px 56px;
    }}
    .slide.active {{ display: flex; }}

    .slide-top {{
      display: flex; align-items: center; justify-content: space-between;
      margin-bottom: 18px; flex-shrink: 0;
    }}
    .eyebrow {{
      display: inline-flex; align-items: center; gap: 8px;
      padding: 5px 14px; border-radius: 999px;
      background: var(--rose-soft); color: var(--rose-deep);
      border: 1px solid rgba(229, 110, 148, 0.35);
      font-family: var(--font-mono); font-size: 12.5px; font-weight: 700;
      letter-spacing: 0.03em;
    }}
    .slide-idx {{ font-family: var(--font-mono); font-size: 13px; font-weight: 700; color: var(--ink-3); }}
    h1.hero-title {{
      font-size: 56px; font-weight: 900; line-height: 1.14; letter-spacing: -0.03em;
      background: linear-gradient(95deg, #1A1D24 0%, #9D174D 52%, #635BFF 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      margin: 18px 0 14px;
    }}
    h2.s-title {{
      font-size: 33px; font-weight: 850; letter-spacing: -0.025em; color: var(--ink);
      margin-bottom: 6px;
    }}
    p.s-sub {{ font-size: 16.5px; color: var(--ink-2); margin-bottom: 18px; line-height: 1.5; }}

    .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 16px; min-height: 0; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: stretch; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; align-items: stretch; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; align-items: stretch; }}
    .grid-12 {{ display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 20px; align-items: stretch; }}

    .card {{
      background: var(--glass); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border); border-radius: 18px;
      padding: 20px 22px;
      box-shadow: 0 12px 32px -14px rgba(229, 110, 148, 0.22), 0 2px 6px rgba(26, 29, 36, 0.03);
      display: flex; flex-direction: column; gap: 10px;
    }}
    .card.indigo {{ border-color: rgba(99, 91, 255, 0.35); background: rgba(248, 249, 255, 0.88); }}
    .card.emerald {{ border-color: rgba(16, 185, 129, 0.35); background: rgba(240, 253, 244, 0.88); }}
    .card.rose {{ border-color: rgba(229, 110, 148, 0.45); background: rgba(255, 245, 249, 0.9); }}

    .card-tag {{
      display: inline-block; width: fit-content;
      font-family: var(--font-mono); font-size: 11.5px; font-weight: 700;
      padding: 3px 10px; border-radius: 999px;
      background: var(--indigo-soft); color: #3730A3;
    }}
    .card-tag.rose {{ background: var(--rose-soft); color: var(--rose-deep); }}
    .card-tag.emerald {{ background: var(--emerald-soft); color: #065F46; }}
    .card-tag.amber {{ background: var(--amber-soft); color: #92400E; }}

    .card h3 {{ font-size: 19px; font-weight: 800; color: var(--ink); letter-spacing: -0.015em; }}
    .card p, .card li {{ font-size: 14.5px; color: var(--ink-2); line-height: 1.58; }}
    .card ul {{ padding-left: 18px; display: flex; flex-direction: column; gap: 6px; }}

    .kpi-num {{
      font-family: var(--font-mono); font-size: 36px; font-weight: 800; line-height: 1.1;
      background: linear-gradient(90deg, #BE185D, #635BFF);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .kpi-lbl {{ font-size: 13px; font-weight: 700; color: var(--ink-2); }}
    .kpi-desc {{ font-size: 12.5px; color: var(--ink-3); }}

    table.data-tbl {{
      width: 100%; border-collapse: collapse; font-size: 13.5px;
      background: rgba(255,255,255,0.88); border-radius: 14px; overflow: hidden;
      border: 1px solid var(--border);
    }}
    table.data-tbl th, table.data-tbl td {{
      padding: 10px 13px; text-align: left; border-bottom: 1px solid rgba(235, 178, 203, 0.35);
    }}
    table.data-tbl th {{
      background: linear-gradient(90deg, #FFF0F5, #EEF2FF);
      font-weight: 800; color: var(--ink); font-size: 13px;
    }}
    table.data-tbl tr:last-child td {{ border-bottom: none; }}
    .mono {{ font-family: var(--font-mono); font-weight: 700; }}

    .fig-frame {{
      background: #FFFFFF; border: 1.5px solid var(--border); border-radius: 16px;
      padding: 10px; box-shadow: 0 10px 28px -12px rgba(99, 91, 255, 0.16);
      display: flex; align-items: center; justify-content: center;
      overflow: hidden;
    }}
    .fig-frame img {{ max-width: 100%; max-height: 390px; object-fit: contain; display: block; }}
    .fig-frame.tall img {{ max-height: 450px; }}

    .formula-box {{
      font-family: var(--font-mono); font-size: 13.5px; font-weight: 600;
      padding: 12px 16px; border-radius: 12px;
      background: #1E1B2E; color: #F8FAFC; line-height: 1.6;
      border: 1px solid rgba(99, 91, 255, 0.4);
    }}
    .formula-box .hl {{ color: #F9A8D4; }}
    .formula-box .hl2 {{ color: #A5B4FC; }}
    .formula-box .hl3 {{ color: #6EE7B7; }}

    /* Pipeline Flow Diagram */
    .pipe-row {{
      display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; align-items: stretch;
    }}
    .pipe-step {{
      background: #FFFFFF; border: 1.5px solid var(--border); border-radius: 16px;
      padding: 15px 14px; position: relative;
      display: flex; flex-direction: column; gap: 7px;
      box-shadow: 0 8px 20px -10px rgba(229, 110, 148, 0.25);
    }}
    .pipe-step.mac {{ border-color: #635BFF; background: #F8F8FF; }}
    .pipe-step.go {{ border-color: #10B981; background: #F0FDF9; }}
    .pipe-num {{ font-family: var(--font-mono); font-size: 11px; font-weight: 800; color: var(--rose-deep); }}
    .pipe-title {{ font-size: 15px; font-weight: 800; color: var(--ink); }}
    .pipe-desc {{ font-size: 12.5px; color: var(--ink-2); line-height: 1.48; }}

    /* Video Player Slot */
    .video-shell {{
      background: #14121D; border-radius: 16px; border: 2px solid rgba(229, 110, 148, 0.55);
      overflow: hidden; display: flex; flex-direction: column; align-items: center; justify-content: center;
      min-height: 410px; position: relative;
    }}
    .video-shell video {{ width: 100%; height: 100%; max-height: 430px; object-fit: contain; display: none; background: #000; }}
    .video-placeholder {{
      text-align: center; color: #F8FAFC; padding: 28px; display: flex; flex-direction: column; align-items: center; gap: 14px;
    }}
    .video-btn {{
      padding: 10px 18px; border-radius: 11px; border: none; cursor: pointer;
      background: linear-gradient(90deg, #E56E94, #635BFF); color: #fff;
      font-weight: 700; font-size: 14px;
    }}
    .video-btn.secondary {{ background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.28); }}

    /* Ref List */
    .ref-list {{ display: flex; flex-direction: column; gap: 10px; list-style: none; }}
    .ref-list li {{
      background: rgba(255,255,255,0.88); border: 1px solid var(--border);
      border-radius: 12px; padding: 11px 16px; font-size: 14px; color: var(--ink-2); line-height: 1.5;
    }}
    .ref-list strong {{ color: var(--ink); }}

    /* Bottom Navigation Bar */
    .nav-bar {{
      position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 30;
      display: flex; align-items: center; gap: 10px;
      padding: 6px 16px; border-radius: 999px;
      background: rgba(255, 255, 255, 0.9); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border);
      box-shadow: 0 8px 24px rgba(229, 110, 148, 0.22);
    }}
    .nav-bar button {{
      padding: 5px 12px; border-radius: 999px; border: 1px solid var(--border);
      background: #FFF7F9; color: var(--ink); font-size: 13px; font-weight: 700; cursor: pointer;
    }}
    .nav-bar button:hover {{ background: var(--rose-soft); color: var(--rose-deep); }}
    #counter {{ font-family: var(--font-mono); font-size: 13px; font-weight: 700; color: var(--ink); min-width: 66px; text-align: center; }}

    #toc-modal {{
      position: absolute; inset: 0; z-index: 60; background: rgba(20, 18, 29, 0.65);
      backdrop-filter: blur(8px); display: none; align-items: center; justify-content: center;
    }}
    #toc-modal.open {{ display: flex; }}
    .toc-box {{
      width: 1060px; max-height: 680px; overflow-y: auto; background: #FFFFFF;
      border-radius: 20px; padding: 24px 28px; border: 1.5px solid var(--border);
    }}
    .toc-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 16px; }}
    .toc-item {{
      padding: 12px 14px; border-radius: 12px; border: 1px solid var(--border);
      background: #FFFBFD; cursor: pointer;
    }}
    .toc-item:hover, .toc-item.cur {{ background: var(--rose-soft); border-color: var(--rose); }}
  </style>
</head>
<body>
  <div id="deck-viewport">
    <div class="aurora">
      <div class="orb orb-a"></div>
      <div class="orb orb-b"></div>
      <div class="orb orb-c"></div>
    </div>
    <div id="progress" style="width: 7.7%"></div>

    <!-- SLIDE 1: COVER -->
    <section class="slide active" data-title="표지 · EduHarness AI">
      <div class="slide-top">
        <span class="eyebrow">🌸 EDUHARNESS AI · SAKURA TECH STUDIO</span>
        <span class="slide-idx">01 / 13</span>
      </div>
      <div class="content" style="justify-content:space-between;padding:8px 0;">
        <div>
          <span class="card-tag rose" style="font-size:13px;padding:5px 14px;">FT-RAG · MLX LoRA Critic · OpenCode Go DeepSeek 4.1 · Processing 3D/2D</span>
          <h1 class="hero-title">EduHarness AI<br/>신뢰도 기반 전 교과 수업안·3D 교구 생성 에이전트</h1>
          <p class="s-sub" style="font-size:19px;max-width:1100px;">
            자연어 단일 입력만으로 <strong>2022 개정 교육과정 · 원전 PDF · AI-Hub #71855</strong>를 3-Stage FT-RAG로 검색하고,<br/>
            <strong>DeepSeek 4.1 + Apple M6 MLX LoRA Critic 교정 루프</strong>를 거쳐 <strong>HWP 규범 A4 PDF</strong>와 <strong>Processing(p5.js) 3D/2D 수업자료</strong>를 자동 생성합니다.
          </p>
        </div>
        <div class="grid-4">
          <div class="card rose">
            <div class="kpi-lbl">실원천 RAG 코퍼스</div>
            <div class="kpi-num">347</div>
            <div class="kpi-desc">원전 PDF · 교과서 · 지도서 · AI-Hub #71855 · HF OpenMath</div>
          </div>
          <div class="card indigo">
            <div class="kpi-lbl">Retriever LoRA (K=5)</div>
            <div class="kpi-num">1.000</div>
            <div class="kpi-desc">Recall@5 0.875→1.000 · 마진 Δ <strong>4.10×</strong> 향상</div>
          </div>
          <div class="card emerald">
            <div class="kpi-lbl">3-Way Harness 품질</div>
            <div class="kpi-num">5.0 / 5.0</div>
            <div class="kpi-desc">Zero-shot 1.75 → Harness 5.00 · HWP 규범 <strong>100%</strong></div>
          </div>
          <div class="card">
            <div class="kpi-lbl">분산 로컬 ML 아키텍처</div>
            <div class="kpi-num">M6 32GB</div>
            <div class="kpi-desc">EmbeddingGemma-2 LoRA + Qwen3-4B MLX (840 tok/s)</div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 2: MOTIVATION -->
    <section class="slide" data-title="1. 작품 제작 동기">
      <div class="slide-top">
        <span class="eyebrow">01 · MOTIVATION</span>
        <span class="slide-idx">02 / 13</span>
      </div>
      <h2 class="s-title">왜 일반 제로샷 AI 수업안은 초등 교실 현장에서 실패하는가?</h2>
      <p class="s-sub">단순 프롬프트 기반 LLM 생성과 규칙 기반 바이브 코딩의 구조적 한계를 정량 실험으로 진단했습니다.</p>
      <div class="content">
        <div class="grid-3">
          <div class="card rose">
            <span class="card-tag rose">문제 1 · Context 부재 &amp; 환각</span>
            <h3>교육과정·오개념 근거 결여</h3>
            <ul>
              <li>제로샷 LLM은 <strong>2022 개정 성취기준 코드</strong>와 학년별 대표 오개념(예: 2시 55분→3시 55분 시침 경계 오류)을 정확히 인출하지 못함.</li>
              <li>단순 웹 지식 혼입으로 교과서 단원 흐름 및 지도서 유의점과 괴리 발생.</li>
            </ul>
          </div>
          <div class="card indigo">
            <span class="card-tag">문제 2 · 발달적합성 위반</span>
            <h3>추상 공식 선행 &amp; 교구 부재</h3>
            <ul>
              <li>초등 저학년(구체적 조작기)에게 모형 조작 없이 <em>“숫자에 5를 곱해 분 계산”</em> 같은 도구적 암기를 지시.</li>
              <li>정적인 텍스트 슬라이드만 출력해 학생이 직접 돌려보고 분류하는 인터랙티브 조작 경험 결여.</li>
            </ul>
          </div>
          <div class="card">
            <span class="card-tag amber">문제 3 · HWP 현장 규범 0%</span>
            <h3>배움중심수업안 서식 붕괴</h3>
            <ul>
              <li>현장 약안 필수 규칙(핵심 아이디어 평서문, 40분 배분, 발문 17~18개, 예상반응 2+, 유의점 1:1 매칭, 판서 3등분, 3단계 평가) 위반.</li>
              <li><strong>실측 Zero-shot LLM:</strong> 종합 <strong>1.75/5.0</strong>, HWP 준수율 <strong>0%</strong>.</li>
            </ul>
          </div>
        </div>
        <div class="card emerald" style="flex-direction:row;align-items:center;justify-content:space-between;padding:16px 24px;">
          <div>
            <strong style="font-size:16px;color:#065F46;">💡 해결 핵심 전략 (ML Fine-Tuning + Critic-Guided Refinement Harness)</strong>
            <p style="margin-top:4px;">검증된 원천 코퍼스 3-Stage FT-RAG로 근거를 확보하고, 파인튜닝된 MLX LoRA Critic + HWP 감사 루프로 100% 규범 정합 수업안과 Processing 3D/2D 교구를 동시 생성합니다.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 3: PURPOSE & CONTENT -->
    <section class="slide" data-title="2. 제작 목적 및 작품 내용">
      <div class="slide-top">
        <span class="eyebrow">02 · PURPOSE &amp; SYSTEM CONTENT</span>
        <span class="slide-idx">03 / 13</span>
      </div>
      <h2 class="s-title">제작 목적 및 핵심 작품 내용 (전 교과 자연어 범용 설계)</h2>
      <p class="s-sub">과목·학년·교구 드롭다운 없이 교사의 자연어 한 문장으로 전 교과 수업안과 3D/2D 발표자료를 일괄 생성합니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card indigo">
            <span class="card-tag">목적 1 · 자연어 자동 교육과정 매칭</span>
            <h3>Stage-0 NL Curriculum Grounding</h3>
            <ul>
              <li>“식물이 싹트고 자라는 과정을 관찰하는 4학년 수업 만들어줘” 입력 → RAG가 <strong>과학 · 초4 · 식물의 한살이 · [4과05-01]</strong> 자동 추출.</li>
              <li>초등 1~6학년 전 교과(수학·국어·과학·사회·도덕·통합교과·영어) 대응.</li>
            </ul>
          </div>
          <div class="card rose">
            <span class="card-tag rose">목적 2 · Processing(p5.js) 3D/2D 교구</span>
            <h3>수업안과 1:1 정합 1440×900 슬라이드</h3>
            <ul>
              <li>표지 → 배움 열기 → 목표·순서 → <strong>활동 1(3D WEBGL)</strong> → 활동 2(2D 정밀 조작) → 활동 3(오개념 미션) → 배움 정리.</li>
              <li>수학 특화(<code>clock3d</code>·<code>pattern3d</code>) + 전 교과 범용 <strong>3D 개념 프리즘(<code>concept3d</code>) &amp; 2D 탐구 분류 보드</strong> 자동 매칭.</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-tag emerald">목적 3 · HWP 규범 엄격 하네싱</span>
            <h3>표지·본문 A4 PDF 원클릭 출력</h3>
            <ul>
              <li>실제 초등 배움중심수업안 HWP 메모 규칙 7종을 Pydantic + Critic 루프로 강제 검증(발문 17~18개, 점선/실선 표, 판서 3등분, 우수·수행·노력).</li>
              <li><code>POST /api/lesson-plan/pdf</code>로 즉시 교실 배포용 A4 PDF 출력.</li>
            </ul>
          </div>
          <div class="card">
            <span class="card-tag amber">목적 4 · 경량 클라이언트 + 로컬 M6 가속</span>
            <h3>Zero-RAM LAN 분산 ML 파이프라인</h3>
            <ul>
              <li><strong>Mac mini M6 (32GB)</strong>: <code>EmbeddingGemma-2 LoRA</code> + <code>Qwen3-4B MLX LoRA Critic</code> 전담 서빙(<code>:8095</code>).</li>
              <li><strong>개발 노트북 (14GB)</strong>: UI·하네스·<strong>OpenCode Go DeepSeek 4.1</strong> 호출만 수행(로컬 모델 RAM 0MB).</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 4: TRUSTED DATASET PROVENANCE -->
    <section class="slide" data-title="3. 신뢰도 있는 RAG 데이터셋 구축">
      <div class="slide-top">
        <span class="eyebrow">03 · TRUSTED DATASET &amp; PROVENANCE</span>
        <span class="slide-idx">04 / 13</span>
      </div>
      <h2 class="s-title">신뢰도 기반 RAG 데이터셋 출처 체계 (총 347 실원천 청크)</h2>
      <p class="s-sub">검증되지 않은 웹 블로그를 배제하고 공신력 있는 교육 원천을 <strong>Trust Tier(T1/T2)</strong>로 계층화해 적재했습니다.</p>
      <div class="content">
        <table class="data-tbl">
          <thead>
            <tr>
              <th style="width:16%">Trust Tier</th>
              <th style="width:28%">데이터셋 및 원천 출처</th>
              <th style="width:10%">청크 수</th>
              <th style="width:46%">구축 방식 및 핵심 활용 역할</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><span class="card-tag rose">T1 (0.98~1.00)</span></td>
              <td><strong>초등수학교육론 원전 PDF</strong><br/>(김진호 외, 2022 개정 반영)</td>
              <td class="mono">149</td>
              <td><code>pdftotext</code> 전 챕터(1~320p) 추출 → 노이즈 필터·슬라이딩 윈도우 청킹. 구체적 조작기·EIS·오개념 지도 근거 제공.</td>
            </tr>
            <tr>
              <td><span class="card-tag rose">T1 (0.96~1.00)</span></td>
              <td><strong>2022 개정 교육과정 &amp; 국정 교과서</strong><br/>(도덕3 교과서·통합교과 Wk5/6·사회 변천)</td>
              <td class="mono">50</td>
              <td>교육부 고시 제2022-33호 전 교과 성취기준 코드(<code>[2수03-01]</code>, <code>[4과05-01]</code>, <code>[4도02-01]</code> 등) 및 실제 교과서 원문 적재.</td>
            </tr>
            <tr>
              <td><span class="card-tag">T2 (0.93~0.95)</span></td>
              <td><strong>초등 교사용 지도서 · 70문항 · HWPX</strong><br/>(도덕3 지도서·통합 70문항·수학튼튼)</td>
              <td class="mono">75</td>
              <td>단원 설정 취지, 발문 전략, 대표 오개념 교정법, 기초학력 교구활용 원천 PDF/HWPX 파싱.</td>
            </tr>
            <tr>
              <td><span class="card-tag emerald">T2 (0.92~0.95)</span></td>
              <td><strong>NIA AI-Hub #71855</strong><br/>(교과 단계별 교과 데이터)</td>
              <td class="mono">12+</td>
              <td><code>aihub_71855.py</code> 전용 어댑터로 <code>achievement_standard + text + image_caption + Q/A</code> 통합 인덱싱 (API Key 연동 시 풀셋 무제한 확장).</td>
            </tr>
            <tr>
              <td><span class="card-tag">T2 (0.91)</span></td>
              <td><strong>HuggingFace OpenMath Korean</strong><br/>(<code>orca-math-word-problems-193k-ko</code>)</td>
              <td class="mono">60</td>
              <td>초등 서술형 수학 문제·단계별 풀이 코퍼스 API 자동 수집 → 활동 2·3 짝 미션 문항 생성 근거.</td>
            </tr>
            <tr>
              <td><span class="card-tag rose">T1 (1.00)</span></td>
              <td><strong>현장 HWP 배움중심수업안 규범</strong></td>
              <td class="mono">1</td>
              <td>실제 초등 약안 HWP <code>Section1</code> 메모 규칙 7종(발문 수·평서문·판서·3단계 평가) 강제 참조.</td>
            </tr>
          </tbody>
        </table>
        <div class="card indigo" style="padding:12px 18px;flex-direction:row;justify-content:space-between;align-items:center;">
          <span style="font-size:13.5px;color:var(--ink);"><strong>📌 추가 확장 권장 공신력 데이터셋:</strong> ① AI-Hub #71855 원천 87만건 풀셋 · ② AI-Hub #71854 초중고 수학 문제풀이 · ③ NCIC 국가교육과정 성취기준 XML · ④ KICE 평가기준 PDF</span>
        </div>
      </div>
    </section>

    <!-- SLIDE 5: EDA RESULTS -->
    <section class="slide" data-title="4. 원천 데이터 EDA 분석 결과">
      <div class="slide-top">
        <span class="eyebrow">04 · EXPLORATORY DATA ANALYSIS</span>
        <span class="slide-idx">05 / 13</span>
      </div>
      <h2 class="s-title">실원천 코퍼스 EDA 결과 및 데이터 특성 발견</h2>
      <p class="s-sub">총 347개 실원천 청크의 분포·길이·언어 특성을 정량 분석해 전처리와 검색 전략을 설계했습니다.</p>
      <div class="content">
        <div class="fig-frame">
          <img src="{fig1}" alt="실원천 RAG 코퍼스 EDA 차트" />
        </div>
        <div class="grid-3">
          <div class="card rose" style="padding:14px 16px;">
            <span class="card-tag rose">EDA 발견 ①</span>
            <p><strong>구조 분리 현상:</strong> 원천 PDF·AI-Hub JSON은 성취기준·본문·이미지 캡션·QA가 별도 필드로 분산 → 단순 분할 시 문맥 단절 발생.</p>
          </div>
          <div class="card indigo" style="padding:14px 16px;">
            <span class="card-tag">EDA 발견 ②</span>
            <p><strong>한국어 형태소 변형:</strong> “시침 경계 오류” vs “짧은바늘이 3 근처”처럼 어휘 불일치가 커 공백 BM25만으로는 Recall@5 0.750에 정체.</p>
          </div>
          <div class="card emerald" style="padding:14px 16px;">
            <span class="card-tag emerald">EDA 발견 ③</span>
            <p><strong>교과·카테고리 불균형:</strong> 수학 원전(149건) 비중이 높아 단순 Top-K 검색 시 동일 출처 편중 → Subject Gate + 다양성 리랭킹 필수.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 6: FEATURE ENGINEERING & CHUNKING -->
    <section class="slide" data-title="5. Feature Engineering & 청킹·검색 전략">
      <div class="slide-top">
        <span class="eyebrow">05 · FEATURE ENGINEERING &amp; CHUNKING</span>
        <span class="slide-idx">06 / 13</span>
      </div>
      <h2 class="s-title">Feature Engineering · 청킹 전략 &amp; 3-Stage Provenance RAG</h2>
      <p class="s-sub">EDA에서 발견한 3가지 병목을 데이터 파이프라인과 3단계 검색 아키텍처로 정면 해결했습니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose">
            <span class="card-tag rose">1. 전처리 &amp; 청킹 전략</span>
            <h3>Contextual Sliding-Window + Quality Gate</h3>
            <ul>
              <li><strong>Multimodal Flattening:</strong> AI-Hub #71855의 <code>성취기준 + 본문 + 이미지 캡션 + Q/A</code>를 단일 의미 청크로 결합.</li>
              <li><strong>Sliding Window:</strong> 장문 원전 PDF를 <code>max_chars=420, overlap=60</code>으로 분할해 문장 경계 문맥 손실 방지 (평균 363자).</li>
              <li><strong>Quality Filter:</strong> 목차 점선(<code>···</code>), 페이지 번호, 한글 25자 미만 OCR 노이즈·중복 prefix 자동 제거.</li>
              <li><strong>Metadata-Prefixed Indexing:</strong> 모든 청크에 구조 헤더 주입:<br/><code>[과목 | 출처 | Trust Tier | 단원 | 학년 | 단계 | EIS] 본문</code></li>
            </ul>
          </div>
          <div class="card indigo">
            <span class="card-tag">2. Embedding Feature Engineering</span>
            <h3>Task Prefix + Hard Negative Contrastive</h3>
            <ul>
              <li><strong>Bi-Encoder 비대칭 프롬프트:</strong> EmbeddingGemma-2 학습·추론 시 <code>task: search result | query:</code> / <code>title: none | text:</code> 포맷 적용.</li>
              <li><strong>Hard Negative Mining:</strong> 무작위 오답이 아닌 <em>동일 단원 내 다른 오개념</em>(쿼리당 평균 2개)을 Hard Negative로 배치해 미세 의미 변별력 극대화.</li>
              <li><strong>하이브리드 표상:</strong> 한국어 조사·어미 변형에 강한 <code>char_wb(2,4) TF-IDF</code>(0.25)와 <code>768d LoRA Dense</code>(0.75) 결합.</li>
            </ul>
          </div>
        </div>
        <div class="formula-box">
          <div><span class="hl">Stage 1 (Metadata Gate)</span>: subject ∈ {{resolved_subject, "공통"}} ∪ {{T1_lesson_format, T1_pedagogy}}</div>
          <div><span class="hl2">Stage 2 (Hybrid Score)</span> : S_base(q, d) = 0.75 · cos(E_LoRA(q), E_LoRA(d)) + 0.25 · TFIDF_char(2..4)(q, d)</div>
          <div><span class="hl3">Stage 3 (Trust Rerank)</span> : S_final(q, d) = S_base(q, d) · Boost_subj(1.18) · (0.90 + 0.10 · TrustScore_d)  →  Category Diversity MMR</div>
        </div>
      </div>
    </section>

    <!-- SLIDE 7: SYSTEM ALGORITHM & ARCHITECTURE -->
    <section class="slide" data-title="6. 시스템 알고리즘 및 분산 ML 아키텍처">
      <div class="slide-top">
        <span class="eyebrow">06 · ALGORITHM &amp; DISTRIBUTED ARCHITECTURE</span>
        <span class="slide-idx">07 / 13</span>
      </div>
      <h2 class="s-title">Critic-Guided Refinement Harness &amp; 로컬 분산 ML 구조</h2>
      <p class="s-sub">단발성 생성이 아닌 <strong>검색 → 생성 → 신경망 비평 → 자동 교정</strong> 폐루프로 품질을 5.0/5.0까지 끌어올립니다.</p>
      <div class="content">
        <div class="pipe-row">
          <div class="pipe-step">
            <span class="pipe-num">STAGE 00</span>
            <div class="pipe-title">NL Curriculum Resolver</div>
            <div class="pipe-desc">자연어 입력 → Stage-0 RAG로 과목·학년·단원·2022 성취기준·p5.js 교구 자동 결정</div>
          </div>
          <div class="pipe-step mac">
            <span class="pipe-num" style="color:#3730A3;">STAGE 01 · MAC M6</span>
            <div class="pipe-title">EmbeddingGemma-2 LoRA</div>
            <div class="pipe-desc">746.5M (LoRA 0.28%) MPS <code>bfloat16</code> 768d 임베딩 + 3-Stage Trust Rerank</div>
          </div>
          <div class="pipe-step go">
            <span class="pipe-num" style="color:#065F46;">STAGE 02 · OPENCODE GO</span>
            <div class="pipe-title">DeepSeek 4.1 Generator</div>
            <div class="pipe-desc"><code>opencode-go/deepseek-v4.1-flash</code>가 RAG 근거 기반 17발문 수업안 JSON 생성 (~11s)</div>
          </div>
          <div class="pipe-step mac">
            <span class="pipe-num" style="color:#3730A3;">STAGE 03 · MAC M6</span>
            <div class="pipe-title">Qwen3-4B MLX Critic</div>
            <div class="pipe-desc">4-bit MLX LoRA (840 tok/s) 4축 채점 + HWP 결정론 감사 → 미달 시 자동 재교정 루프</div>
          </div>
          <div class="pipe-step">
            <span class="pipe-num">STAGE 04 · RENDER</span>
            <div class="pipe-title">A4 PDF + p5.js 3D/2D</div>
            <div class="pipe-desc">HWP 표지/본문 A4 PDF + 1440×900 7장 슬라이드(3D WEBGL·2D 교구 내장) 출력</div>
          </div>
        </div>

        <div class="grid-2">
          <div class="card indigo">
            <span class="card-tag">Apple Silicon M6 32GB Worker (:8095)</span>
            <h3>실제 파인튜닝 모델 2종 상시 서빙</h3>
            <ul>
              <li><strong>Retriever:</strong> <code>google/embeddinggemma-2</code> text-backbone 96개 Linear(<code>q/k/v/o_proj</code>) LoRA (<code>r=16, α=32</code>, <code>8.0MB</code> 어댑터, <code>/v1/embeddings</code>).</li>
              <li><strong>Critic:</strong> <code>mlx-community/Qwen3-4B-Instruct-2507-4bit</code> MLX LoRA (16 layers, <code>r=8</code>, <code>28MB</code> 어댑터, <code>/v1/critic/score</code>).</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-tag emerald">Linux Dev Laptop (:7860) + OpenCode Go</span>
            <h3>Zero-RAM 클라이언트 &amp; DeepSeek 4.1 생성기</h3>
            <ul>
              <li>노트북은 로컬 모델 가중치를 전혀 적재하지 않고 LAN HTTP(<code>EDU_MAC_ML_URL</code>)로 Mac mini M6만 호출해 OOM 원천 차단.</li>
              <li>로컬 <strong>OpenCode Go</strong>(<code>opencode-go/deepseek-v4.1-flash</code>)를 <code>--archived</code> 격리 모드로 호출해 전 교과 맞춤형 발문·판서·핵심 아이디어 생성.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 8: EXPERIMENT 1 - RETRIEVER LORA BEFORE VS AFTER -->
    <section class="slide" data-title="7. 실험 ①: Retriever LoRA 전 vs 후 정량 비교">
      <div class="slide-top">
        <span class="eyebrow">07 · EXPERIMENT 1 · RETRIEVER LORA BEFORE VS AFTER</span>
        <span class="slide-idx">08 / 13</span>
      </div>
      <h2 class="s-title">Retriever LoRA 파인튜닝 전(Base) vs 후(FT) 무엇이 달라졌는가?</h2>
      <p class="s-sub">동일 347청크 실원천 코퍼스에서 Base EmbeddingGemma-2(LoRA 전)와 LoRA FT(LoRA 후)를 정량 비교했습니다.</p>
      <div class="content">
        <div class="fig-frame">
          <img src="{fig2}" alt="Retriever LoRA 전후 정량 비교 차트" />
        </div>
        <div class="grid-3">
          <div class="card indigo" style="padding:14px 16px;">
            <span class="card-tag">정확도 도약 (K=5)</span>
            <p><strong>MRR 0.681 → 0.938 (+25.6%p)</strong>, <strong>nDCG@5 0.727 → 0.954 (+22.7%p)</strong>, <strong>Recall@5 0.875 → 1.000</strong> 달성.</p>
          </div>
          <div class="card rose" style="padding:14px 16px;">
            <span class="card-tag rose">InfoNCE Loss 수렴</span>
            <p>전체 파라미터의 <strong>0.28%(2.09M)</strong>만 학습해 10 Epoch 만에 InfoNCE Loss <strong>3.695 → 0.510 (-86.2%)</strong> 수렴.</p>
          </div>
          <div class="card emerald" style="padding:14px 16px;">
            <span class="card-tag emerald">분리 마진 4.10× 확대</span>
            <p>Hard-Negative 유사도를 <strong>0.701 → 0.166</strong>으로 억제해 정례-오개념 분리 마진 Δ가 <strong>0.076 → 0.310</strong>으로 4.1배 증가.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 9: EXPERIMENT 2 - EMBEDDING PCA SHIFT -->
    <section class="slide" data-title="8. 실험 ②: 임베딩 공간 변화 (2D PCA)">
      <div class="slide-top">
        <span class="eyebrow">08 · EXPERIMENT 2 · EMBEDDING SPACE SHIFT</span>
        <span class="slide-idx">09 / 13</span>
      </div>
      <h2 class="s-title">임베딩 공간 시각화 (2D PCA): LoRA 전 vs LoRA 후 정렬 구조</h2>
      <p class="s-sub">동일한 교사 평가 질의(Q1~Q8)와 정답 문서 청크 간 벡터 공간 재배치 결과를 PCA 2D로 시각화했습니다.</p>
      <div class="content">
        <div class="fig-frame tall">
          <img src="{fig3}" alt="EmbeddingGemma-2 2D PCA LoRA 전후 비교" />
        </div>
        <div class="card indigo" style="padding:13px 20px;flex-direction:row;justify-content:space-between;align-items:center;gap:18px;">
          <p style="font-size:14px;color:var(--ink);">
            <strong>핵심 해석:</strong> LoRA 전(좌)에는 모든 교사 질의와 문서가 좁은 원뿔(anisotropy)에 몰려 정답(0.777)과 오답(0.701)의 경계가 모호했으나(Δ=0.076),
            <strong>Hard Negative InfoNCE LoRA 후(우)</strong>에는 동일 단원 내 오개념 청크를 밀어내며 질의-정답 쌍이 의미 축별로 선명하게 분리(Δ=0.310)됩니다.
          </p>
        </div>
      </div>
    </section>

    <!-- SLIDE 10: EXPERIMENT 3 & 4 - CRITIC MLX LORA & 3-WAY ABLATION -->
    <section class="slide" data-title="9. 실험 ③·④: Critic MLX LoRA & 3-Way Ablation">
      <div class="slide-top">
        <span class="eyebrow">09 · EXPERIMENT 3 &amp; 4 · CRITIC &amp; ABLATION</span>
        <span class="slide-idx">10 / 13</span>
      </div>
      <h2 class="s-title">Qwen3-4B MLX LoRA Critic 학습 &amp; 3-Way End-to-End Ablation</h2>
      <p class="s-sub">Zero-shot LLM, Base RAG, 본 제안 시스템(FT-RAG + MLX Critic Harness)의 실측 품질과 LAN 지연시간입니다.</p>
      <div class="content">
        <div class="fig-frame">
          <img src="{fig4}" alt="Qwen3-4B MLX LoRA Critic 및 3-Way Ablation 차트" />
        </div>
        <div class="grid-3">
          <div class="card indigo" style="padding:14px 16px;">
            <span class="card-tag">MLX LoRA 검증 손실</span>
            <p>Apple M6 Metal <strong>840 tok/s</strong> 고속 학습. Train <code>1.978→0.065</code>, <strong>Val Loss 3.895→1.383 (-64.5%)</strong>.</p>
          </div>
          <div class="card emerald" style="padding:14px 16px;">
            <span class="card-tag emerald">HWP 규범 0% → 100%</span>
            <p>Base RAG는 내용(5.0)은 보완하나 HWP 양식(2.0, 0%) 실패. <strong>Critic 교정 루프</strong> 도입 후 전 항목 <strong>5.0 / 100% PASS</strong>.</p>
          </div>
          <div class="card rose" style="padding:14px 16px;">
            <span class="card-tag rose">분산 LAN 추론 지연</span>
            <p>FT-RAG 검색 <strong>246.87 ms</strong>, 전체 교정 하네스 E2E <strong>7.64 s</strong> (2회 교정), DeepSeek 4.1 JSON 생성 <strong>~11 s</strong>.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 11: LIVE DEMO VIDEO -->
    <section class="slide" data-title="10. E2E 실행 동영상 시연">
      <div class="slide-top">
        <span class="eyebrow">10 · END-TO-END DEMO VIDEO</span>
        <span class="slide-idx">11 / 13</span>
      </div>
      <h2 class="s-title">EduHarness AI 전 교과 E2E 실행 시연 동영상</h2>
      <p class="s-sub">자연어 입력 → 자동 교육과정 RAG → DeepSeek 4.1 생성 → M6 MLX Critic 교정 → 3D/2D p5.js &amp; HWP A4 PDF 출력</p>
      <div class="content">
        <div class="grid-12">
          <div class="video-shell" id="video-dropzone">
            <video id="demo-video" controls playsinline>
              <source src="demo.mp4" type="video/mp4" />
            </video>
            <div class="video-placeholder" id="video-placeholder">
              <div style="font-size:44px;">🎬</div>
              <div style="font-size:19px;font-weight:800;">E2E 시연 영상 삽입 슬롯 (<code>docs/demo.mp4</code>)</div>
              <p style="font-size:13.5px;color:#CBD5E1;max-width:460px;line-height:1.55;">
                녹화한 MP4/WebM 영상을 <code>docs/demo.mp4</code>로 저장하면 자동 로드됩니다.<br/>
                또는 아래 버튼으로 로컬 영상 파일을 바로 선택하거나 드래그&amp;드롭해 재생하세요.
              </p>
              <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
                <button class="video-btn" type="button" onclick="document.getElementById('video-picker').click()">📁 녹화 영상 파일 불러오기</button>
                <a class="video-btn secondary" href="http://127.0.0.1:7860" target="_blank" style="text-decoration:none;display:inline-flex;align-items:center;">🌸 라이브 스튜디오 열기 (:7860)</a>
              </div>
              <input type="file" id="video-picker" accept="video/*" style="display:none" onchange="loadLocalVideo(this.files[0])" />
            </div>
          </div>

          <div class="card">
            <span class="card-tag rose">추천 60초 E2E 녹화 시나리오</span>
            <h3>심사위원 와우포인트 5단계</h3>
            <ul>
              <li><strong>0:00~0:12 [자연어 입력]:</strong> 드롭다운 없이 <em>“초3 도덕 생명 소중함 수업안”</em> 또는 <em>“초2 수학 2시 55분 오개념 시계 수업”</em> 입력 → Stage-0 자동 교육과정 배지 확인.</li>
              <li><strong>0:12~0:25 [분산 ML 트레이스]:</strong> 상단 SVG 빔 + 좌측 타임라인에서 <code>EmbeddingGemma-2 LoRA</code>(347청크) → <code>DeepSeek 4.1</code> → <code>Qwen3-4B MLX Critic 5.0 PASS</code> 확인.</li>
              <li><strong>0:25~0:40 [3D/2D p5.js 교구]:</strong> 3D WEBGL 기어 시계 / 3D 개념 프리즘 마우스 회전 + 2D 분류 보드 직접 조작 시연.</li>
              <li><strong>0:40~0:50 [HWP A4 PDF]:</strong> 우측 상단 <code>↓ HWP PDF</code> 클릭 → 표지·17발문·판서 3등분·3단계 평가 A4 PDF 확인.</li>
              <li><strong>0:50~1:00 [ML 벤치마크 탭]:</strong> Base vs FT 정량 지표 대시보드로 마무리.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 12: LIMITATIONS & EXPECTED IMPACT -->
    <section class="slide" data-title="11. 보완할 점 및 기대효과">
      <div class="slide-top">
        <span class="eyebrow">11 · LIMITATIONS &amp; EXPECTED IMPACT</span>
        <span class="slide-idx">12 / 13</span>
      </div>
      <h2 class="s-title">현재 한계·보완할 점 및 교육 현장 기대효과</h2>
      <p class="s-sub">현 단계의 데이터·평가 한계를 명확히 진단하고 후속 고도화 로드맵과 현장 파급 효과를 정리했습니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose">
            <span class="card-tag rose">보완할 점 (Future Work)</span>
            <h3>3가지 고도화 과제</h3>
            <ul>
              <li><strong>전 교과 원천 풀셋 확장:</strong> 현재 수학·도덕·통합교과 중심 347청크에서 <code>AIHUB_APIKEY</code> 기반 <strong>AI-Hub #71855 풀셋</strong>과 국어·과학·영어 국정 교과서·지도서 PDF 전 학년 적재.</li>
              <li><strong>현직 교사 Human Evaluation 확대:</strong> 현재 12개 정제 루브릭 쌍으로 학습된 MLX Critic을 현직 교사 검수 200+쌍으로 확장해 교과별 미세 피드백 정밀도 강화.</li>
              <li><strong>교구 템플릿 다양화 &amp; 멀티모달:</strong> 분수 막대·도형 전개도·과학 변인 실험 시뮬레이터 등 교과별 3D Processing 위젯 라이브러리 확장 및 음성 인터랙션 결합.</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-tag emerald">기대효과 (Expected Impact)</span>
            <h3>교사·학생·학교 인프라 측면 효과</h3>
            <ul>
              <li><strong>교사 수업 설계 생산성 혁신:</strong> 수 시간 걸리던 배움중심수업안(HWP 규범) 작성과 인터랙티브 3D 교구 슬라이드 제작을 <strong>20초 내 원스톱 자동화</strong>.</li>
              <li><strong>수업 품질 및 오개념 예방:</strong> 2022 개정 성취기준과 지도서 오개념 근거를 강제 반영해 초등 저학년의 도구적 암기 방지 및 조작적·관계적 이해 촉진.</li>
              <li><strong>개인정보 안전 온프레미스 AI:</strong> 고가 클라우드 GPU 없이 학교/연구실 내 <strong>Apple Silicon 로컬 머신</strong>으로 FT 검색·비평을 수행하는 지속 가능한 에듀테크 아키텍처 실증.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 13: REFERENCES (AI/ML LITERATURE ONLY) -->
    <section class="slide" data-title="12. 참고문헌 (AI/ML)">
      <div class="slide-top">
        <span class="eyebrow">12 · REFERENCES (AI / ML LITERATURE)</span>
        <span class="slide-idx">13 / 13</span>
      </div>
      <h2 class="s-title">참고문헌 (AI · Machine Learning Literature)</h2>
      <p class="s-sub">본 시스템의 RAG · Contrastive Embedding · Parameter-Efficient Fine-Tuning · Iterative Refinement 설계 근거 문헌</p>
      <div class="content">
        <ul class="ref-list">
          <li><strong>[1] Lewis, P., Perez, E., Piktus, A., et al. (2020).</strong> <em>Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.</em> Advances in Neural Information Processing Systems (NeurIPS 2020).</li>
          <li><strong>[2] Karpukhin, V., Oguz, B., Min, S., et al. (2020).</strong> <em>Dense Passage Retrieval for Open-Domain Question Answering.</em> Proceedings of EMNLP 2020.</li>
          <li><strong>[3] Oord, A. v. d., Li, Y., &amp; Vinyals, O. (2018).</strong> <em>Representation Learning with Contrastive Predictive Coding (InfoNCE).</em> arXiv:1807.03748.</li>
          <li><strong>[4] Xiong, L., Xiong, C., Li, Y., et al. (2021).</strong> <em>Approximate Nearest Neighbor Negative Contrastive Learning for Dense Text Retrieval (ANCE).</em> Proceedings of ICLR 2021.</li>
          <li><strong>[5] Hu, E. J., Shen, Y., Wallis, P., et al. (2022).</strong> <em>LoRA: Low-Rank Adaptation of Large Language Models.</em> Proceedings of ICLR 2022.</li>
          <li><strong>[6] Dettmers, T., Pagnoni, A., Holtzman, A., &amp; Zettlemoyer, L. (2023).</strong> <em>QLoRA: Efficient Finetuning of Quantized LLMs.</em> Advances in Neural Information Processing Systems (NeurIPS 2023).</li>
          <li><strong>[7] Madaan, A., Tandon, N., Gupta, P., et al. (2023).</strong> <em>Self-Refine: Iterative Refinement with Self-Feedback.</em> Advances in Neural Information Processing Systems (NeurIPS 2023).</li>
          <li><strong>[8] Qwen Team (2025) &amp; DeepSeek-AI (2025) &amp; Google DeepMind (2025).</strong> <em>Qwen3 Technical Report / DeepSeek Technical Report / EmbeddingGemma Technical Documentation &amp; MLX Framework.</em></li>
        </ul>
      </div>
    </section>

    <nav class="nav-bar">
      <button type="button" onclick="prevSlide()">◀ 이전</button>
      <span id="counter">1 / 13</span>
      <button type="button" onclick="nextSlide()">다음 ▶</button>
      <button type="button" onclick="toggleToc()">📋 목차</button>
      <button type="button" onclick="toggleFs()">⛶ 전체화면</button>
    </nav>

    <div id="toc-modal" onclick="if(event.target===this) toggleToc()">
      <div class="toc-box">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <h3 style="font-size:20px;font-weight:800;">EduHarness AI 발표자료 목차 (13 Slides)</h3>
          <button type="button" class="video-btn" style="padding:6px 14px;font-size:13px;" onclick="toggleToc()">닫기</button>
        </div>
        <div class="toc-grid" id="toc-grid"></div>
      </div>
    </div>
  </div>

  <script>
    const slides = Array.from(document.querySelectorAll(".slide"));
    let idx = 0;

    function scaleDeck() {{
      const vp = document.getElementById("deck-viewport");
      const s = Math.min(window.innerWidth / 1440, window.innerHeight / 810);
      vp.style.transform = `scale(${{s}})`;
    }}

    function renderSlide() {{
      slides.forEach((el, i) => el.classList.toggle("active", i === idx));
      document.getElementById("counter").textContent = `${{idx + 1}} / ${{slides.length}}`;
      document.getElementById("progress").style.width = `${{((idx + 1) / slides.length) * 100}}%`;
      buildToc();
    }}
    function prevSlide() {{ if (idx > 0) {{ idx--; renderSlide(); }} }}
    function nextSlide() {{ if (idx < slides.length - 1) {{ idx++; renderSlide(); }} }}
    function toggleToc() {{ document.getElementById("toc-modal").classList.toggle("open"); }}
    function toggleFs() {{
      if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {{}});
      else document.exitFullscreen();
    }}
    function buildToc() {{
      const grid = document.getElementById("toc-grid");
      grid.innerHTML = "";
      slides.forEach((s, i) => {{
        const div = document.createElement("div");
        div.className = "toc-item" + (i === idx ? " cur" : "");
        div.innerHTML = `<div style="font-family:var(--font-mono);font-size:11px;color:#BE185D;font-weight:700;">SLIDE ${{String(i + 1).padStart(2, "0")}}</div><div style="font-size:14px;font-weight:700;margin-top:4px;">${{s.dataset.title || ""}}</div>`;
        div.onclick = () => {{ idx = i; renderSlide(); toggleToc(); }};
        grid.appendChild(div);
      }});
    }}

    // Local video preview & docs/demo.mp4 auto-detection
    const vid = document.getElementById("demo-video");
    const ph = document.getElementById("video-placeholder");
    vid.addEventListener("loadeddata", () => {{ vid.style.display = "block"; ph.style.display = "none"; }});
    function loadLocalVideo(file) {{
      if (!file) return;
      vid.src = URL.createObjectURL(file);
      vid.style.display = "block";
      ph.style.display = "none";
      vid.play().catch(() => {{}});
    }}
    const dz = document.getElementById("video-dropzone");
    dz.addEventListener("dragover", (e) => {{ e.preventDefault(); dz.style.borderColor = "#635BFF"; }});
    dz.addEventListener("dragleave", () => {{ dz.style.borderColor = "rgba(229, 110, 148, 0.55)"; }});
    dz.addEventListener("drop", (e) => {{
      e.preventDefault();
      dz.style.borderColor = "rgba(229, 110, 148, 0.55)";
      if (e.dataTransfer.files && e.dataTransfer.files[0]) loadLocalVideo(e.dataTransfer.files[0]);
    }});

    window.addEventListener("keydown", (e) => {{
      if (e.key === "ArrowRight" || e.key === " ") {{ e.preventDefault(); nextSlide(); }}
      else if (e.key === "ArrowLeft") {{ e.preventDefault(); prevSlide(); }}
      else if (e.key === "Escape") {{ document.getElementById("toc-modal").classList.remove("open"); }}
    }});
    window.addEventListener("resize", scaleDeck);
    window.addEventListener("DOMContentLoaded", () => {{ scaleDeck(); renderSlide(); }});
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built self-contained 13-slide HTML presentation: {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")
    return OUT_HTML


if __name__ == "__main__":
    build_presentation()
