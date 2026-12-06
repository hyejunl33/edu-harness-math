"""Build self-contained 16:9 HTML presentation for EVA-Magi Multi Agent Orchestration System.

Features:
- Clean minimalist Sakura-Indigo editorial slide layout (no cluttered top badges/KPI boxes on cover)
- Interactive 3Blue1Brown-style 2D animated HTML5 Canvas architecture flow BEFORE Data & EDA
- Engineering EDA, Feature Engineering, LoRA Before/After quantitative + concrete document examples
- Qwen3-4B MLX LoRA Critic metric design + real loss convergence + 3-Way ablation
- Embedded base64 PNG charts + HTML5 demo video slot + AI/ML-only references
"""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "figures"
LOGO_DIR = ROOT / "docs" / "logos"
OUT_HTML = ROOT / "docs" / "presentation.html"


def _b64(name: str, folder: Path = FIG_DIR) -> str:
    path = folder / name
    raw = path.read_bytes()
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def build_presentation() -> Path:
    fig1 = _b64("fig1_corpus_eda.png")
    fig2 = _b64("fig2_retriever_lora_before_after.png")
    fig3 = _b64("fig3_embedding_pca_shift.png")
    fig4 = _b64("fig4_critic_ablation.png")

    logo_aihub = _b64("aihub.png", LOGO_DIR)
    logo_moe = _b64("moe.svg", LOGO_DIR)
    logo_hf = _b64("huggingface.svg", LOGO_DIR)
    logo_google = _b64("google.svg", LOGO_DIR)
    logo_deepmind = _b64("deepmind.svg", LOGO_DIR)
    logo_gemma = _b64("gemma.svg", LOGO_DIR)
    logo_deepseek = _b64("deepseek.svg", LOGO_DIR)
    logo_qwen = _b64("qwen.svg", LOGO_DIR)
    logo_apple = _b64("apple.svg", LOGO_DIR)
    logo_processing = _b64("processing.svg", LOGO_DIR)
    logo_p5 = _b64("p5js.svg", LOGO_DIR)

    lora_metrics = json.loads((ROOT / "docs" / "lora_before_after_metrics.json").read_text(encoding="utf-8"))
    qual = lora_metrics.get("qualitative_examples", [])[:2]
    esc = html.escape

    qual_cards_html = ""
    for i, ex in enumerate(qual):
        b0 = ex["before_top3"][0]
        a0 = ex["after_top3"][0]
        qual_cards_html += f"""
          <div class="card" style="padding:13px 15px;gap:8px;">
            <div style="font-size:12.5px;font-weight:800;color:#1A1D24;">예시 {i + 1} · 질의: “{esc(ex['query'])}”</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
              <div style="background:#FFFBEB;border:1px solid #FDE68A;border-radius:10px;padding:8px 10px;">
                <div style="font-size:11px;font-weight:800;color:#B45309;margin-bottom:3px;">LoRA 전 Top-1 (오검색 · {b0['id']})</div>
                <div style="font-size:11.8px;color:#475569;line-height:1.42;">{esc(b0['snippet'])}…</div>
              </div>
              <div style="background:#ECFDF5;border:1px solid #A7F3D0;border-radius:10px;padding:8px 10px;">
                <div style="font-size:11px;font-weight:800;color:#047857;margin-bottom:3px;">LoRA 후 Top-1 (정답 적중 · {a0['id']})</div>
                <div style="font-size:11.8px;color:#1E293B;line-height:1.42;">{esc(a0['snippet'])}…</div>
              </div>
            </div>
          </div>"""

    doc_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EVA-Magi Multi Agent Orchestration System · 발표자료</title>
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg: #FFF7F9;
      --glass: rgba(255, 255, 255, 0.86);
      --border: rgba(235, 178, 203, 0.56);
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
    .aurora {{
      position: absolute; inset: 0; pointer-events: none; z-index: 0;
      background-image: radial-gradient(rgba(229, 110, 148, 0.14) 1px, transparent 1px);
      background-size: 26px 26px;
    }}
    .orb {{ position: absolute; border-radius: 50%; filter: blur(100px); }}
    .orb-a {{ width: 520px; height: 520px; background: #FFB7C5; opacity: 0.42; top: -180px; left: -120px; }}
    .orb-b {{ width: 500px; height: 500px; background: #DDD6FE; opacity: 0.52; bottom: -190px; right: -80px; }}
    .orb-c {{ width: 320px; height: 320px; background: #FBCFE8; opacity: 0.4; top: 14%; right: 12%; }}

    #progress {{ position: absolute; top: 0; left: 0; height: 5px; background: linear-gradient(90deg, #E56E94, #635BFF); z-index: 40; transition: width 0.25s ease; }}

    .slide {{
      position: absolute; inset: 0; z-index: 5; display: none; flex-direction: column;
      padding: 40px 58px 66px 58px;
    }}
    .slide.active {{ display: flex; }}

    .slide-top {{
      display: flex; align-items: center; justify-content: flex-end;
      margin-bottom: 6px; flex-shrink: 0;
    }}
    .slide-idx {{ font-family: var(--font-mono); font-size: 13px; font-weight: 700; color: var(--ink-3); }}

    h1.hero-title {{
      font-size: 60px; font-weight: 900; line-height: 1.12; letter-spacing: -0.03em;
      background: linear-gradient(95deg, #1A1D24 0%, #9D174D 54%, #635BFF 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      margin-bottom: 22px;
    }}
    .hero-flow {{
      display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-top: 28px;
    }}
    .flow-node {{
      padding: 13px 20px; border-radius: 14px;
      background: rgba(255, 255, 255, 0.9); border: 1.4px solid var(--border);
      font-size: 15.5px; font-weight: 800; color: var(--ink);
      box-shadow: 0 10px 24px -14px rgba(229, 110, 148, 0.32);
    }}
    .flow-node.accent {{
      border-color: rgba(99, 91, 255, 0.45);
      background: linear-gradient(135deg, #FFF5F9, #EEF2FF);
      color: #312E81;
    }}
    .flow-arrow {{ font-family: var(--font-mono); font-size: 20px; font-weight: 700; color: var(--rose); }}

    h2.s-title {{
      font-size: 33px; font-weight: 850; letter-spacing: -0.025em; color: var(--ink);
      margin-bottom: 6px;
    }}
    p.s-sub {{ font-size: 16px; color: var(--ink-2); margin-bottom: 16px; line-height: 1.5; }}

    .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 16px; min-height: 0; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; align-items: stretch; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; align-items: stretch; }}
    .grid-12 {{ display: grid; grid-template-columns: 1.12fr 0.88fr; gap: 20px; align-items: stretch; }}

    .card {{
      background: var(--glass); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border); border-radius: 18px;
      padding: 20px 22px;
      box-shadow: 0 12px 30px -14px rgba(229, 110, 148, 0.2), 0 2px 6px rgba(26, 29, 36, 0.03);
      display: flex; flex-direction: column; gap: 10px;
    }}
    .card.indigo {{ border-color: rgba(99, 91, 255, 0.35); background: rgba(248, 249, 255, 0.9); }}
    .card.emerald {{ border-color: rgba(16, 185, 129, 0.35); background: rgba(240, 253, 244, 0.9); }}
    .card.rose {{ border-color: rgba(229, 110, 148, 0.45); background: rgba(255, 245, 249, 0.92); }}

    .card-kicker {{
      font-family: var(--font-mono); font-size: 12px; font-weight: 700;
      color: var(--rose-deep); letter-spacing: 0.02em;
    }}
    .card-kicker.indigo {{ color: #3730A3; }}
    .card-kicker.emerald {{ color: #047857; }}

    .card h3 {{ font-size: 19px; font-weight: 800; color: var(--ink); letter-spacing: -0.015em; }}
    .card p, .card li {{ font-size: 14.5px; color: var(--ink-2); line-height: 1.56; }}
    .card ul {{ padding-left: 18px; display: flex; flex-direction: column; gap: 6px; }}

    table.data-tbl {{
      width: 100%; border-collapse: collapse; font-size: 13.5px;
      background: rgba(255,255,255,0.9); border-radius: 14px; overflow: hidden;
      border: 1px solid var(--border);
    }}
    table.data-tbl th, table.data-tbl td {{
      padding: 11px 14px; text-align: left; border-bottom: 1px solid rgba(235, 178, 203, 0.35);
      vertical-align: top; line-height: 1.5;
    }}
    table.data-tbl th {{
      background: linear-gradient(90deg, #FFF0F5, #EEF2FF);
      font-weight: 800; color: var(--ink); font-size: 13px;
    }}
    table.data-tbl tr:last-child td {{ border-bottom: none; }}

    .fig-frame {{
      background: #FFFFFF; border: 1.4px solid var(--border); border-radius: 16px;
      padding: 10px; box-shadow: 0 10px 28px -12px rgba(99, 91, 255, 0.14);
      display: flex; align-items: center; justify-content: center; overflow: hidden;
    }}
    .fig-frame img {{ max-width: 100%; max-height: 390px; object-fit: contain; display: block; }}

    .formula-box {{
      font-family: var(--font-mono); font-size: 13.2px; font-weight: 600;
      padding: 13px 18px; border-radius: 13px;
      background: #141726; color: #F8FAFC; line-height: 1.65;
      border: 1px solid rgba(99, 91, 255, 0.38);
    }}
    .formula-box .hl {{ color: #FF7EB6; }}
    .formula-box .hl2 {{ color: #58C4DD; }}
    .formula-box .hl3 {{ color: #83C167; }}

    /* Pure Black 3Blue1Brown Neural Architecture Stage (Slide 4) */
    .stage-3b1b {{
      background: #000000; border-radius: 16px;
      border: 1px solid #222630;
      box-shadow: 0 24px 60px -18px rgba(0, 0, 0, 0.72);
      overflow: hidden; position: relative;
      display: flex; flex-direction: column;
    }}
    .nn-stage-wrap {{
      position: relative; width: 100%; height: 500px; background: #000000;
    }}
    #arch-canvas {{ width: 100%; height: 100%; display: block; background: #000000; }}
    .nn-logo-row {{
      position: absolute; top: 18px; left: 0; right: 0; z-index: 6;
      pointer-events: none;
    }}
    .nn-col-head {{
      position: absolute; transform: translateX(-50%);
      display: flex; flex-direction: column; align-items: center; gap: 6px;
      text-align: center;
    }}
    .logo-pill {{
      display: inline-flex; align-items: center; gap: 8px;
      background: #FFFFFF; padding: 6px 12px; border-radius: 10px;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.65);
    }}
    .logo-pill img {{ height: 22px; width: auto; display: block; object-fit: contain; }}
    .logo-pill.dark {{
      background: #14171F; border: 1px solid #2D3342; color: #F8FAFC;
    }}
    .logo-pill span {{
      font-family: var(--font-sans); font-size: 12px; font-weight: 800; color: #0F172A;
      white-space: nowrap;
    }}
    .logo-pill.dark span {{ color: #F8FAFC; }}
    .nn-col-sub {{
      font-family: var(--font-mono); font-size: 11px; font-weight: 600;
      color: #CBD5E1; letter-spacing: 0.01em; white-space: nowrap;
    }}
    .nn-out-badges {{
      position: absolute; right: 24px; top: 0; bottom: 0; z-index: 6;
      display: flex; flex-direction: column; justify-content: center; gap: 86px;
      pointer-events: none; padding-top: 44px;
    }}
    .hwp-mark {{
      display: inline-flex; align-items: center; justify-content: center;
      width: 24px; height: 24px; border-radius: 6px;
      background: #0095DA; color: #FFFFFF;
      font-size: 13px; font-weight: 900; font-family: var(--font-sans);
    }}
    .nn-footer-bar {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 10px 20px; background: #090B10; border-top: 1px solid #1C202A;
    }}
    .nn-legend {{ display: flex; align-items: center; gap: 18px; font-size: 12.5px; color: #CBD5E1; font-weight: 600; }}
    .leg-dot {{ display: inline-block; width: 22px; height: 3px; border-radius: 2px; margin-right: 6px; vertical-align: middle; }}
    .b1b-btns {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .b1b-btn {{
      padding: 5px 12px; border-radius: 999px;
      border: 1px solid #2C3344; background: #11151E; color: #CBD5E1;
      font-size: 12px; font-weight: 700; cursor: pointer; transition: all 0.15s ease;
    }}
    .b1b-btn:hover, .b1b-btn.active {{
      background: #1B283A; color: #FFFFFF; border-color: #29B6F6;
    }}

    /* Video Slot */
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

    .ref-list {{ display: flex; flex-direction: column; gap: 10px; list-style: none; }}
    .ref-list li {{
      background: rgba(255,255,255,0.9); border: 1px solid var(--border);
      border-radius: 12px; padding: 11px 16px; font-size: 14px; color: var(--ink-2); line-height: 1.5;
    }}
    .ref-list strong {{ color: var(--ink); }}

    .nav-bar {{
      position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 30;
      display: flex; align-items: center; gap: 10px;
      padding: 6px 16px; border-radius: 999px;
      background: rgba(255, 255, 255, 0.92); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border);
      box-shadow: 0 8px 24px rgba(229, 110, 148, 0.2);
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

    <!-- SLIDE 1: CLEAN HERO COVER -->
    <section class="slide active" data-title="표지 · EVA-Magi Multi Agent Orchestration System">
      <div class="slide-top">
        <span class="slide-idx">01 / 13</span>
      </div>
      <div class="content" style="justify-content:center;padding:0 12px;">
        <h1 class="hero-title">EVA-Magi<br/>Multi Agent Orchestration System</h1>
        <p style="font-size:21px;color:var(--ink-2);line-height:1.62;max-width:1160px;font-weight:500;">
          <strong>AI-Hub · 2022 개정 교육과정 · 교육론 원전 데이터셋</strong>을 직접 구축해 RAG로 검색하고,<br/>
          신뢰할 수 있는 정량 메트릭 평가·교정 루프를 거쳐 <strong>수업안(HWP)과 인터랙티브 수업발표자료</strong>를 자동 생성하는 멀티 에이전트 시스템
        </p>
        <div class="hero-flow">
          <div class="flow-node">AI-Hub · 교육과정 · 교육론 데이터셋</div>
          <span class="flow-arrow">→</span>
          <div class="flow-node">Fine-Tuned RAG 검색</div>
          <span class="flow-arrow">→</span>
          <div class="flow-node accent">신뢰 메트릭 평가 · 교정 (Magi)</div>
          <span class="flow-arrow">→</span>
          <div class="flow-node">수업안(HWP) &amp; 수업발표자료 생성</div>
        </div>
      </div>
    </section>

    <!-- SLIDE 2: MOTIVATION -->
    <section class="slide" data-title="1. 작품 제작 동기">
      <div class="slide-top"><span class="slide-idx">02 / 13</span></div>
      <h2 class="s-title">작품 제작 동기: 기존 제로샷 AI 수업안의 구조적 한계</h2>
      <p class="s-sub">일반 LLM에 단순 프롬프트로 수업안을 요청할 때 발생하는 3가지 핵심 문제를 분석하고 공학적 해법을 설계했습니다.</p>
      <div class="content">
        <div class="grid-3">
          <div class="card rose">
            <span class="card-kicker">문제 1 · 근거 Context 부재</span>
            <h3>교육과정·지도서 기반 결여</h3>
            <ul>
              <li>제로샷 LLM은 국가 2022 개정 성취기준과 단원별 지도 중점, 대표 오개념에 대한 검증된 컨텍스트 없이 일반 지식에 의존해 응답을 생성함.</li>
              <li>실제 교과서 흐름과 어긋나거나 환각(Hallucination)이 섞인 수업 활동이 출력됨.</li>
            </ul>
          </div>
          <div class="card indigo">
            <span class="card-kicker indigo">문제 2 · 학습자 발달단계 미반영</span>
            <h3>교육론 기반 수업 설계 부재</h3>
            <ul>
              <li>초등 학습자의 인지 발달 특성과 구체적 조작·시각화 단계를 고려하지 않고 추상적 설명이나 단순 문제 풀이 위주로 수업안을 구성함.</li>
              <li>수업안의 활동 흐름과 직관적으로 연결되는 인터랙티브 수업발표자료가 함께 제공되지 않음.</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-kicker emerald">문제 3 · 현장 문서 규격 정밀 작성</span>
            <h3>글꼴·글자 크기·수업안 양식 정합</h3>
            <ul>
              <li>학교 현장 수업안은 지정된 글꼴, 글자 크기, 표 테두리, 항목 구성을 정확히 지켜 HWP 문서로 제출해야 하지만 일반 AI는 텍스트만 출력함.</li>
              <li><strong>HOP 오픈소스 프로그램</strong>을 에이전트 파이프라인에 연동해 양식 깨짐 없이 HWP 수업안을 규격 그대로 자동 작성하도록 해결함.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 3: PURPOSE & CONTENT -->
    <section class="slide" data-title="2. 제작 목적 및 핵심 내용">
      <div class="slide-top"><span class="slide-idx">03 / 13</span></div>
      <h2 class="s-title">제작 목적 및 핵심 작품 내용</h2>
      <p class="s-sub">자연어 입력부터 검증된 수업안·수업발표자료 출력까지 4가지 핵심 목표를 중심으로 시스템을 구현했습니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card indigo">
            <span class="card-kicker indigo">목적 1 · 자연어 기반 교육과정·교육론 결합 수업안</span>
            <h3>신뢰할 수 있는 근거 중심 수업 설계</h3>
            <ul>
              <li>교사가 자연어로 원하는 수업을 입력하면, 관련 <strong>2022 개정 교육과정 내용과 성취·평가 기준(Criteria)</strong>을 데이터셋에서 자동 검색함.</li>
              <li>해당 차시에 포함되면 좋은 <strong>교육철학 및 수업론 원리</strong>를 함께 결합해 교육적 타당성이 높은 수업안을 작성함.</li>
            </ul>
          </div>
          <div class="card rose">
            <span class="card-kicker">목적 2 · 수업안 연계 수업발표자료 자동 생성</span>
            <h3>학습 흐름과 정합된 인터랙티브 발표자료</h3>
            <ul>
              <li>수업안의 도입–전개–정리 흐름과 발문 내용을 그대로 반영해 실제 교실에서 바로 활용할 수 있는 HTML 수업발표자료를 자동 구성함.</li>
              <li>교과 특성에 맞는 직관적 시각화·상호작용 요소를 Processing(<code>p5.js</code>) 기반으로 결합해 학습 몰입도를 높임.</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-kicker emerald">목적 3 · 하네싱 및 정량 메트릭 기반 출력</span>
            <h3>평가·교정 루프를 통과한 산출물 보장</h3>
            <ul>
              <li>단발성 생성 결과를 그대로 반환하지 않고, 파인튜닝된 Critic 모델이 4축 교육학·구조 메트릭으로 초안을 정량 평가함.</li>
              <li>기준 미달 항목에 대해 자동 피드백·재생성 하네싱(Harnessing)을 수행하고, 검증을 통과한 수업안(HOP HWP)과 발표자료만 최종 출력함.</li>
            </ul>
          </div>
          <div class="card">
            <span class="card-kicker">목적 4 · 로컬 분산 멀티 에이전트 파이프라인</span>
            <h3>Apple M6 로컬 ML + OpenCode Go 오케스트레이션</h3>
            <ul>
              <li><strong>Mac mini M6 (32GB)</strong>: Fine-Tuned <code>EmbeddingGemma-2 LoRA</code> 검색기와 <code>Qwen3-4B MLX LoRA</code> Critic 평가기 전담 서빙.</li>
              <li><strong>개발 호스트 + OpenCode Go</strong>: <code>deepseek-v4.1-flash</code> 기반 생성 및 전체 에이전트 오케스트레이션 수행(로컬 모델 메모리 점유 0MB).</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 4: 3BLUE1BROWN PURE-BLACK NEURAL ARCHITECTURE WITH OFFICIAL LOGOS -->
    <section class="slide" data-title="3. 시스템 전체 아키텍처 (로고 포함 3b1b 신경망 구조)">
      <div class="slide-top"><span class="slide-idx">04 / 13</span></div>
      <h2 class="s-title">EVA-Magi 멀티 에이전트 데이터 · ML · LLM 아키텍처</h2>
      <p class="s-sub">AI-Hub·교육부 교육과정·교육론 데이터가 Fine-Tuned EmbeddingGemma-2, DeepSeek 4.1, Qwen3-4B Critic을 거쳐 최종 산출물로 수렴하는 흐름</p>
      <div class="content">
        <div class="stage-3b1b">
          <div class="nn-stage-wrap">
            <canvas id="arch-canvas" width="1324" height="500"></canvas>

            <!-- Crisp Official Logos Aligned to Each Neural Layer Column -->
            <div class="nn-logo-row">
              <div class="nn-col-head" style="left: 16.5%;">
                <div class="logo-pill">
                  <img src="{logo_aihub}" alt="AI-Hub" style="height:20px;" />
                  <img src="{logo_moe}" alt="교육부" style="height:20px;" />
                  <img src="{logo_hf}" alt="HuggingFace" style="height:19px;" />
                </div>
                <span class="nn-col-sub">Input · AI-Hub / 2022 교육과정 / 교육론</span>
              </div>

              <div class="nn-col-head" style="left: 39.5%;">
                <div class="logo-pill">
                  <img src="{logo_google}" alt="Google" style="height:20px;" />
                  <img src="{logo_deepmind}" alt="Google Brain / DeepMind" style="height:20px;" />
                  <img src="{logo_gemma}" alt="Gemma" style="height:20px;" />
                  <span>Google Brain · Gemma</span>
                </div>
                <span class="nn-col-sub">EmbeddingGemma-2 LoRA (FT-RAG)</span>
              </div>

              <div class="nn-col-head" style="left: 59.0%;">
                <div class="logo-pill">
                  <img src="{logo_deepseek}" alt="DeepSeek" style="height:22px;" />
                  <span>DeepSeek 4.1</span>
                </div>
                <span class="nn-col-sub">OpenCode Go Generator</span>
              </div>

              <div class="nn-col-head" style="left: 74.5%;">
                <div class="logo-pill">
                  <img src="{logo_qwen}" alt="Qwen" style="height:21px;" />
                  <span>Qwen3-4B</span>
                </div>
                <span class="nn-col-sub">Apple M6 MLX LoRA Critic</span>
              </div>
            </div>

            <!-- Output Artifacts Next to Final Neurons -->
            <div class="nn-out-badges">
              <div class="logo-pill">
                <span class="hwp-mark">한</span>
                <span>HOP · HWP 수업안</span>
              </div>
              <div class="logo-pill">
                <img src="{logo_processing}" alt="Processing" style="height:20px;" />
                <img src="{logo_p5}" alt="p5.js" style="height:18px;" />
                <span>수업발표자료</span>
              </div>
            </div>
          </div>

          <div class="nn-footer-bar">
            <div class="nn-legend">
              <span><span class="leg-dot" style="background:#29B6F6;"></span>순방향 근거·생성 가중치 신호</span>
              <span><span class="leg-dot" style="background:#EF5350;"></span>Critic 감점·교정 피드백 가중치</span>
              <span style="display:inline-flex;align-items:center;gap:6px;color:#94A3B8;">
                <img src="{logo_apple}" alt="Apple" style="height:13px;opacity:0.85;" /> Mac mini M6 32GB (LoRA/MLX)
              </span>
            </div>
            <div class="b1b-btns">
              <button class="b1b-btn active" type="button" onclick="setArchFocus('all', this)">전체 흐름</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('rag', this)">① RAG</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('gen', this)">② DeepSeek</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('critic', this)">③ Qwen Critic</button>
              <button class="b1b-btn" type="button" id="b1b-play-btn" onclick="toggleArchPlay()">⏸ 정지</button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 5: TRUSTED DATASETS (NO T1/T2) -->
    <section class="slide" data-title="4. 신뢰도 있는 RAG 데이터셋 구축">
      <div class="slide-top"><span class="slide-idx">05 / 13</span></div>
      <h2 class="s-title">신뢰도 있는 RAG 데이터셋 원천 및 활용 목적</h2>
      <p class="s-sub">출처가 불분명한 웹 텍스트를 배제하고, 각 데이터 원천이 수업안 생성 파이프라인에서 맡는 명확한 역할에 따라 선별 구축했습니다.</p>
      <div class="content">
        <table class="data-tbl">
          <thead>
            <tr>
              <th style="width:23%">데이터 원천</th>
              <th style="width:24%">원천 출처</th>
              <th style="width:53%">구축 방식 및 핵심 활용 역할 (왜·어떻게 쓰이는가)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>AI-Hub 교과 단계별 교과 데이터 (#71855)</strong></td>
              <td>NIA AI-Hub 공식 데이터셋<br/>(<code>aihub_71855.py</code> 어댑터)</td>
              <td>성취기준·교과 본문·이미지 캡션·QA 쌍을 단일 의미 단위로 정규화해 적재. <strong>교과 단계별 핵심 개념과 학생 질문·응답 패턴을 RAG 근거로 공급</strong>하며 API Key 연동 시 대용량 풀셋으로 확장 가능.</td>
            </tr>
            <tr>
              <td><strong>2022 개정 교육과정 및 국정 교과서</strong></td>
              <td>교육부 고시 제2022-33호<br/>국정 도덕 교과서 · 통합·사회 PDF</td>
              <td>전 교과 성취기준 코드(<code>[2수03-01]</code>, <code>[4과05-01]</code>, <code>[4도02-01]</code> 등)와 교과서 원문을 <code>pdftotext</code>로 추출·정제. <strong>자연어 질의에서 정확한 단원·성취기준(Criteria)을 자동 매칭</strong>하는 기준 데이터.</td>
            </tr>
            <tr>
              <td><strong>초등 교육론 원전 &amp; 교사용 지도서</strong></td>
              <td>『2022 개정 초등수학교육론』 PDF<br/>초등 도덕 지도서 · 통합 70문항 · HWPX</td>
              <td>장문 원전 PDF(992개 원시 구간)에서 목차·페이지번호 노이즈를 제거하고 핵심 이론·오개념·지도 유의점을 균형 추출. <strong>발달단계 적합성, 발문 설계, 오개념 교정 활동 생성의 핵심 근거</strong>로 활용.</td>
            </tr>
            <tr>
              <td><strong>공개 한국어 교과 QA 코퍼스</strong></td>
              <td>HuggingFace <code>orca-math-193k-ko</code><br/><code>HAERAE-HUB/KMMLU</code> (교육·과학·사회·윤리)</td>
              <td>Datasets API로 초등 서술형 수학 풀이 및 다교과 핵심 개념 QA를 수집·병합. <strong>특정 교과 편중을 완화하고 활동 2·3 탐구 문제 및 짝 미션 문항 생성</strong>의 다양성을 보강.</td>
            </tr>
          </tbody>
        </table>
        <div class="card indigo" style="padding:12px 18px;">
          <p style="font-size:13.8px;color:var(--ink);"><strong>후속 확장 추천 공신력 데이터셋:</strong> AI-Hub #71855 원천 풀셋(87만건) · AI-Hub #71854 초중고 수학 문제풀이 · NCIC 국가교육과정 성취기준 XML · KICE 성취/평가기준 PDF</p>
        </div>
      </div>
    </section>

    <!-- SLIDE 6: ENGINEERING EDA -->
    <section class="slide" data-title="5. 데이터 엔지니어링 EDA 분석">
      <div class="slide-top"><span class="slide-idx">06 / 13</span></div>
      <h2 class="s-title">원천 데이터 엔지니어링 EDA: 정제 수율 · 임베딩 중첩 · 윈도우 분포</h2>
      <p class="s-sub">실제 파이프라인 엔지니어링 의사결정에 직결되는 3가지 데이터 특성을 정량 진단했습니다.</p>
      <div class="content">
        <div class="fig-frame">
          <img src="{fig1}" alt="엔지니어링 EDA 차트" />
        </div>
        <div class="grid-3">
          <div class="card rose" style="padding:14px 16px;">
            <span class="card-kicker">진단 ① · 원천 PDF 노이즈 &amp; 불균형 제어</span>
            <p>원천 PDF 992개 구간 중 목차 점선·페이지 번호·단문 노이즈 <strong>51건(5.1%)</strong>을 필터링하고, 특정 원전 쏠림을 방지하기 위해 교과별 균형 샘플링(최종 261 청크)을 적용했습니다.</p>
          </div>
          <div class="card indigo" style="padding:14px 16px;">
            <span class="card-kicker indigo">진단 ② · Base 임베딩 교과 간 고중첩 (0.80~0.93)</span>
            <p>사전학습 Base 임베딩은 <strong>사회↔공통(0.93)</strong>, <strong>과학↔공통(0.91)</strong>처럼 타 교과 문서도 매우 높은 코사인 유사도를 보여 단순 Dense 검색만으로는 교과 혼입 위험이 큽니다.</p>
          </div>
          <div class="card emerald" style="padding:14px 16px;">
            <span class="card-kicker emerald">진단 ③ · 512-Token 최적 청크 윈도우</span>
            <p>평균 <strong>280자</strong>, 상한 <strong>420자(overlap 60자)</strong> 슬라이딩 윈도우로 절단 시 EmbeddingGemma-2의 512-token 입력 한도 내에서 문맥 손실 없이 단일 의미 단위를 유지합니다.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 7: FEATURE ENGINEERING & CHUNKING -->
    <section class="slide" data-title="6. Feature Engineering 및 청킹·검색 전략">
      <div class="slide-top"><span class="slide-idx">07 / 13</span></div>
      <h2 class="s-title">EDA 기반 Feature Engineering · 청킹 및 Hybrid 검색 설계</h2>
      <p class="s-sub">앞선 EDA에서 확인한 교과 간 임베딩 중첩(0.80~0.93)과 멀티모달 필드 분리를 해결하는 전처리·인덱싱 파이프라인입니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose">
            <span class="card-kicker">1. 데이터 전처리 &amp; 청킹 엔지니어링</span>
            <h3>Multimodal Flattening + Metadata Prefix</h3>
            <ul>
              <li><strong>멀티모달 필드 병합:</strong> AI-Hub #71855의 분리된 <code>성취기준 · 본문 · 이미지 캡션 · Q/A</code>를 하나의 검색 단위로 평탄화해 문맥 단절 제거.</li>
              <li><strong>품질 게이트 &amp; 중복 제거:</strong> 한글 25자 미만, 목차 패턴(<code>···</code>), 앞 60자 중복 시그니처를 자동 제거 후 <code>420자 / overlap 60자</code> 분할.</li>
              <li><strong>구조 메타데이터 프리픽스 주입:</strong> 모든 문서 앞에 <code>[과목 | 출처 | 단원 | 학년 | 발달단계 | EIS]</code>를 결합해 임베딩 공간에서 교과·단원 경계를 강화.</li>
            </ul>
          </div>
          <div class="card indigo">
            <span class="card-kicker indigo">2. Retriever Feature Engineering &amp; LoRA 학습</span>
            <h3>비대칭 Task Prefix + Hard Negative Contrastive</h3>
            <ul>
              <li><strong>비대칭 임베딩 프롬프트:</strong> <code>task: search result | query:</code>(질의)와 <code>title: none | text:</code>(문서)를 분리 인코딩해 검색 정렬 최적화.</li>
              <li><strong>Hard Negative Mining:</strong> 무작위 오답 대신 <em>동일 단원 내 유사 교육론/다른 오개념</em>(쿼리당 2건)을 Hard Negative로 배치해 InfoNCE 대조학습 수행.</li>
              <li><strong>Hybrid + Subject Gate:</strong> Fine-Tuned Dense(0.75) + char n-gram Lexical(0.25) 하이브리드 점수에 교과 게이트·다양성 리랭킹 결합.</li>
            </ul>
          </div>
        </div>
        <div class="formula-box">
          <div><span class="hl">Subject Gate</span>   : d.subject ∈ {{resolved_subject, "공통"}}  (EDA 교과 중첩 0.85+ 혼입 원천 차단)</div>
          <div><span class="hl2">Hybrid Score</span>  : S(q, d) = 0.75 · cos(E_LoRA(q), E_LoRA(d)) + 0.25 · TFIDF_char(2..4)(q, d)</div>
          <div><span class="hl3">InfoNCE Loss</span>  : L = -log [ exp(sim(q, d+) / τ) / ( exp(sim(q, d+) / τ) + Σ exp(sim(q, d-_hard) / τ) ) ],  τ = 0.05</div>
        </div>
      </div>
    </section>

    <!-- SLIDE 8: EXPERIMENT 1 - RETRIEVER LORA BEFORE VS AFTER -->
    <section class="slide" data-title="7. 실험 ①: Retriever LoRA 전 vs 후 정량 비교">
      <div class="slide-top"><span class="slide-idx">08 / 13</span></div>
      <h2 class="s-title">Retriever LoRA 파인튜닝 전(Base) vs 후(FT) 정량 실험 결과</h2>
      <p class="s-sub">동일 261개 균형 실원천 코퍼스에서 Base EmbeddingGemma-2(LoRA 전)와 LoRA FT(LoRA 후)의 성능 변화를 실측했습니다.</p>
      <div class="content">
        <div class="fig-frame">
          <img src="{fig2}" alt="Retriever LoRA 전후 정량 비교 차트" />
        </div>
        <div class="grid-3">
          <div class="card indigo" style="padding:14px 16px;">
            <span class="card-kicker indigo">검색 순위 정확도 대폭 상승</span>
            <p><strong>MRR 0.681 → 0.938 (+25.6%p)</strong>, <strong>nDCG@5 0.727 → 0.954 (+22.7%p)</strong>, <strong>Recall@5 0.875 → 1.000</strong> 달성.</p>
          </div>
          <div class="card rose" style="padding:14px 16px;">
            <span class="card-kicker">경량 LoRA 효율적 수렴</span>
            <p>text-backbone 96개 Linear(<code>0.28%</code>, 2.09M 파라미터)만 학습해 10 Epoch 만에 InfoNCE Loss <strong>3.695 → 0.510 (-86.2%)</strong> 수렴.</p>
          </div>
          <div class="card emerald" style="padding:14px 16px;">
            <span class="card-kicker emerald">정례·오개념 분리 마진 4.10×</span>
            <p>Hard-Negative 코사인 유사도를 <strong>0.701 → 0.166</strong>으로 억제해 분리 마진 Δ가 <strong>0.076 → 0.310</strong>으로 4.1배 확대.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 9: EXPERIMENT 2 - PCA + CONCRETE BEFORE/AFTER DOCUMENT EXAMPLES -->
    <section class="slide" data-title="8. 실험 ②: 임베딩 공간 변화 & 실제 검색 문서 비교">
      <div class="slide-top"><span class="slide-idx">09 / 13</span></div>
      <h2 class="s-title">LoRA 전 vs 후 임베딩 공간 변화(2D PCA) 및 실제 검색 문서 비교</h2>
      <p class="s-sub">벡터 공간 재배치가 실제 교사 질의의 Top-1 검색 문서를 어떻게 바꿨는지 정성 사례와 함께 검증했습니다.</p>
      <div class="content">
        <div class="grid-12" style="align-items:stretch;">
          <div class="fig-frame" style="padding:8px;">
            <img src="{fig3}" alt="2D PCA LoRA 전후 임베딩 공간 비교" style="max-height:430px;" />
          </div>
          <div style="display:flex;flex-direction:column;gap:12px;justify-content:center;">
            {qual_cards_html}
            <div class="card indigo" style="padding:12px 15px;">
              <p style="font-size:13px;color:var(--ink);">
                <strong>요약:</strong> LoRA 전에는 유사한 키워드의 일반 교육론·성취기준이 1순위로 오검색되었으나, Hard-Negative LoRA 후 <strong>질의 의도에 정확히 부합하는 발달 원리 및 오개념 교정 문서가 1순위로 적중</strong>했습니다.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 10: EXPERIMENT 3 - QWEN3-4B CRITIC METRIC DESIGN & LOSS -->
    <section class="slide" data-title="9. 실험 ③: Qwen3-4B Critic 메트릭 설계 및 학습 검증">
      <div class="slide-top"><span class="slide-idx">10 / 13</span></div>
      <h2 class="s-title">Qwen3-4B MLX LoRA Critic: 평가 메트릭 설계 및 Loss 수렴</h2>
      <p class="s-sub">수업안 품질을 객관적으로 판정할 4축 루브릭 메트릭을 설계하고, Apple M6 MLX LoRA로 학습해 3-Way 품질 향상을 검증했습니다.</p>
      <div class="content">
        <div class="formula-box" style="font-size:12.8px;padding:11px 16px;">
          <div><span class="hl2">4-Axis Rubric Metric (1~5점)</span> :  <span class="hl">S₁ 성취기준 정합성</span> · <span class="hl">S₂ 발달단계 적합성</span> · <span class="hl">S₃ 표상 전개(EIS)</span> · <span class="hl">S₄ 수업 구성 완결성</span></div>
          <div><span class="hl3">Pass Decision Rule</span> :  Overall = (S₁ + S₂ + S₃ + S₄) / 4  ≥  4.0  AND  결함 페널티(추상 공식 선행·구조 누락) = 0  →  미달 시 자동 교정 피드백 생성</div>
        </div>
        <div class="fig-frame">
          <img src="{fig4}" alt="Qwen3-4B MLX LoRA Loss 수렴 및 3-Way 품질 비교" style="max-height:335px;" />
        </div>
        <div class="grid-2">
          <div class="card indigo" style="padding:13px 16px;">
            <span class="card-kicker indigo">실제 MLX LoRA Loss 수렴 (Apple M6 Metal)</span>
            <p><code>Qwen3-4B-Instruct-2507-4bit</code>의 16개 레이어(<code>0.182%</code>, 7.34M)만 학습해 <strong>Train Loss 1.978 → 0.065</strong>, <strong>Validation Loss 3.895 → 1.383 (-64.5%)</strong>로 안정 수렴했습니다.</p>
          </div>
          <div class="card emerald" style="padding:13px 16px;">
            <span class="card-kicker emerald">3-Way End-to-End 품질 개선 실측</span>
            <p>Zero-shot LLM(<strong>1.75</strong>) → Base RAG(<strong>4.25</strong>, 구성 완결성 2.0) → <strong>EVA-Magi Harness(5.00, 전 항목 통과율 100%)</strong>로 유의미한 향상을 확인했습니다.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 11: E2E DEMO VIDEO -->
    <section class="slide" data-title="10. E2E 실행 동영상 시연">
      <div class="slide-top"><span class="slide-idx">11 / 13</span></div>
      <h2 class="s-title">EVA-Magi 전 교과 E2E 실행 시연 동영상</h2>
      <p class="s-sub">자연어 입력 → RAG 검색 → DeepSeek 4.1 생성 → Qwen3-4B MLX Critic 평가·교정 → HOP HWP 수업안 &amp; 수업발표자료 출력</p>
      <div class="content">
        <div class="grid-12">
          <div class="video-shell" id="video-dropzone">
            <video id="demo-video" controls playsinline>
              <source src="demo.mp4" type="video/mp4" />
            </video>
            <div class="video-placeholder" id="video-placeholder">
              <div style="font-size:44px;">🎬</div>
              <div style="font-size:19px;font-weight:800;">E2E 시연 영상 슬롯 (<code>docs/demo.mp4</code>)</div>
              <p style="font-size:13.5px;color:#CBD5E1;max-width:460px;line-height:1.55;">
                녹화한 영상을 <code>docs/demo.mp4</code>로 저장하면 자동 로드됩니다.<br/>
                또는 아래 버튼으로 로컬 영상 파일을 선택하거나 드래그&amp;드롭해 바로 재생할 수 있습니다.
              </p>
              <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
                <button class="video-btn" type="button" onclick="document.getElementById('video-picker').click()">📁 녹화 영상 불러오기</button>
                <a class="video-btn secondary" href="http://127.0.0.1:7860" target="_blank" style="text-decoration:none;display:inline-flex;align-items:center;">라이브 시스템 열기 (:7860)</a>
              </div>
              <input type="file" id="video-picker" accept="video/*" style="display:none" onchange="loadLocalVideo(this.files[0])" />
            </div>
          </div>

          <div class="card">
            <span class="card-kicker">60초 E2E 시연 흐름</span>
            <h3>주요 시연 포인트</h3>
            <ul>
              <li><strong>1단계 [자연어 입력]:</strong> 과목·학년 선택 없이 교사의 자연어 요청만으로 교육과정·성취기준 자동 매칭 확인.</li>
              <li><strong>2단계 [멀티 에이전트 트레이스]:</strong> Mac M6 <code>EmbeddingGemma-2 LoRA</code> 검색 → <code>DeepSeek 4.1</code> 생성 → <code>Qwen3-4B MLX Critic</code> 4축 평가 통과 확인.</li>
              <li><strong>3단계 [인터랙티브 발표자료]:</strong> 수업안 흐름과 연동된 Processing 기반 3D/2D 시각화 자료 직접 조작.</li>
              <li><strong>4단계 [수업안 문서 출력]:</strong> 글꼴·글자 크기·표 양식이 유지된 수업안 미리보기 및 문서 내보내기.</li>
              <li><strong>5단계 [정량 벤치마크]:</strong> Retriever LoRA 전/후 및 3-Way 품질 비교 대시보드 확인.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 12: LIMITATIONS & IMPACT -->
    <section class="slide" data-title="11. 보완할 점 및 기대효과">
      <div class="slide-top"><span class="slide-idx">12 / 13</span></div>
      <h2 class="s-title">보완할 점 및 기대효과</h2>
      <p class="s-sub">현 시점의 기술적 보완 과제와 교육 현장 도입 시 기대되는 효과를 정리했습니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose">
            <span class="card-kicker">보완할 점</span>
            <h3>후속 고도화 과제</h3>
            <ul>
              <li><strong>대용량 원천 데이터 확장:</strong> AI-Hub #71855 전체 원천 데이터셋과 국어·과학·영어 전 학년 국정 교과서·지도서 PDF를 추가 적재해 전 교과 검색 밀도를 균일하게 고도화.</li>
              <li><strong>현직 교사 평가 기반 Critic 확장:</strong> 현직 초등 교사의 다교과 수업안 채점 데이터를 확충해 MLX Critic의 교과별 미세 피드백 정밀도 강화.</li>
              <li><strong>HOP HWP 양식 자동화 고도화:</strong> 세안/약안 및 학교별 커스텀 HWP 서식 템플릿을 자동 인식해 직접 <code>.hwp/.hwpx</code> 바이너리로 내보내는 파이프라인 확장.</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-kicker emerald">기대효과</span>
            <h3>교육 현장 및 기술적 파급 효과</h3>
            <ul>
              <li><strong>수업 준비 효율 극대화:</strong> 교육과정 검토, 교육론 반영, 양식 준수 수업안 작성 및 인터랙티브 발표자료 제작을 단일 자연어 워크플로우로 단축.</li>
              <li><strong>수업 설계 신뢰도 향상:</strong> 출처가 검증된 RAG 근거와 4축 메트릭 하네싱을 통해 환각을 억제하고 학습자 발달단계에 적합한 수업 품질 보장.</li>
              <li><strong>온프레미스 로컬 ML 실증:</strong> Apple Silicon 로컬 장비와 경량 LoRA 어댑터 조합만으로 개인정보 유출 없는 지속 가능한 학교용 멀티 에이전트 구조 제시.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 13: REFERENCES (AI / ML ONLY) -->
    <section class="slide" data-title="12. 참고문헌 (AI/ML)">
      <div class="slide-top"><span class="slide-idx">13 / 13</span></div>
      <h2 class="s-title">참고문헌 (AI · Machine Learning Literature)</h2>
      <p class="s-sub">EVA-Magi 시스템의 RAG, 대조 임베딩, 경량 파인튜닝 및 반복 교정 하네스 설계의 학술 근거 문헌</p>
      <div class="content">
        <ul class="ref-list">
          <li><strong>[1] Lewis, P., Perez, E., Piktus, A., et al. (2020).</strong> <em>Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.</em> NeurIPS 2020.</li>
          <li><strong>[2] Karpukhin, V., Oguz, B., Min, S., et al. (2020).</strong> <em>Dense Passage Retrieval for Open-Domain Question Answering.</em> EMNLP 2020.</li>
          <li><strong>[3] Oord, A. v. d., Li, Y., &amp; Vinyals, O. (2018).</strong> <em>Representation Learning with Contrastive Predictive Coding (InfoNCE).</em> arXiv:1807.03748.</li>
          <li><strong>[4] Xiong, L., Xiong, C., Li, Y., et al. (2021).</strong> <em>Approximate Nearest Neighbor Negative Contrastive Learning for Dense Text Retrieval (ANCE).</em> ICLR 2021.</li>
          <li><strong>[5] Hu, E. J., Shen, Y., Wallis, P., et al. (2022).</strong> <em>LoRA: Low-Rank Adaptation of Large Language Models.</em> ICLR 2022.</li>
          <li><strong>[6] Dettmers, T., Pagnoni, A., Holtzman, A., &amp; Zettlemoyer, L. (2023).</strong> <em>QLoRA: Efficient Finetuning of Quantized LLMs.</em> NeurIPS 2023.</li>
          <li><strong>[7] Madaan, A., Tandon, N., Gupta, P., et al. (2023).</strong> <em>Self-Refine: Iterative Refinement with Self-Feedback.</em> NeurIPS 2023.</li>
          <li><strong>[8] Qwen Team (2025), DeepSeek-AI (2025), &amp; Google DeepMind (2025).</strong> <em>Qwen3 / DeepSeek / EmbeddingGemma Technical Reports &amp; Apple MLX Framework.</em></li>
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
          <h3 style="font-size:20px;font-weight:800;">EVA-Magi 발표자료 목차 (13 Slides)</h3>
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

    // ── Pure-Black 3Blue1Brown Neural Network Canvas (Modeled on classic 3b1b MNIST NN) ──
    const archCanvas = document.getElementById("arch-canvas");
    const actx = archCanvas.getContext("2d");
    let archTime = 0;
    let archPlaying = true;
    let archFocus = "all";

    function setArchFocus(mode, btn) {{
      archFocus = mode;
      document.querySelectorAll(".b1b-btn").forEach((b) => {{
        if (b.id !== "b1b-play-btn") b.classList.remove("active");
      }});
      if (btn) btn.classList.add("active");
    }}
    function toggleArchPlay() {{
      archPlaying = !archPlaying;
      document.getElementById("b1b-play-btn").textContent = archPlaying ? "⏸ 정지" : "▶ 재생";
    }}

    // Build deterministic 5-layer neural topology matching 3Blue1Brown aesthetic
    const NN_LAYERS = [
      {{ x: 218, count: 10, r: 12, spread: 345, group: "rag" }},
      {{ x: 522, count: 7,  r: 15, spread: 320, group: "rag" }},
      {{ x: 781, count: 6,  r: 15, spread: 300, group: "gen" }},
      {{ x: 986, count: 5,  r: 14, spread: 270, group: "critic" }},
      {{ x: 1102, count: 2, r: 15, spread: 132, group: "out" }}
    ];
    const NN_NODES = NN_LAYERS.map((L) => {{
      const arr = [];
      const cy = 285;
      for (let i = 0; i < L.count; i++) {{
        const frac = L.count === 1 ? 0 : (i / (L.count - 1)) - 0.5;
        arr.push({{ x: L.x, y: cy + frac * L.spread, r: L.r, phase: (i * 1.37 + L.x * 0.01) }});
      }}
      return arr;
    }});

    // Deterministic pseudo-random signed weights (cyan = positive, vermilion red = negative/feedback)
    const NN_EDGES = [];
    for (let li = 0; li < NN_NODES.length - 1; li++) {{
      const src = NN_NODES[li];
      const dst = NN_NODES[li + 1];
      for (let i = 0; i < src.length; i++) {{
        for (let j = 0; j < dst.length; j++) {{
          const seed = Math.sin((li + 1) * 19.3 + i * 7.1 + j * 13.7) * 43758.5453;
          const frac = seed - Math.floor(seed);
          // Sparse-to-medium density just like 3b1b visual clarity
          if (li === 0 && frac < 0.42) continue;
          if (li > 0 && li < 3 && frac < 0.22) continue;
          const weight = (frac * 2 - 1); // -1..+1
          const strength = 0.25 + 0.75 * Math.abs(weight);
          const isPos = weight >= -0.08;
          NN_EDGES.push({{
            li, a: src[i], b: dst[j],
            isPos, strength,
            width: 0.9 + strength * 3.1,
            phase: frac * Math.PI * 2
          }});
        }}
      }}
    }}

    function drawPerspectiveInputGrid(ctx, t) {{
      // Tilted 3b1b pixel/token input plane on far left (x: 42..150, y: 120..445)
      const cols = 8, rows = 14;
      const x0 = 42, x1 = 144;
      for (let c = 0; c < cols; c++) {{
        for (let r = 0; r < rows; r++) {{
          const u0 = c / cols, u1 = (c + 1) / cols;
          const v0 = r / rows, v1 = (r + 1) / rows;
          // Perspective tilt (top right slightly higher, bottom right slightly lower)
          const mapPt = (u, v) => {{
            const px = x0 + u * (x1 - x0);
            const topY = 140 - u * 26;
            const botY = 430 + u * 26;
            return [px, topY + v * (botY - topY)];
          }};
          const p00 = mapPt(u0, v0), p10 = mapPt(u1, v0), p11 = mapPt(u1, v1), p01 = mapPt(u0, v1);
          const wave = 0.5 + 0.5 * Math.sin(t * 0.045 + r * 0.55 - c * 0.45);
          // Highlight a clean vertical "E" / semantic token silhouette in white/gray
          const inToken = (c >= 2 && c <= 5 && (r === 2 || r === 6 || r === 7 || r === 11)) || (c === 2 && r >= 2 && r <= 11);
          const lum = inToken ? Math.floor(175 + wave * 80) : Math.floor(14 + wave * 34);
          ctx.fillStyle = `rgb(${{lum}},${{lum}},${{lum}})`;
          ctx.beginPath();
          ctx.moveTo(p00[0], p00[1]); ctx.lineTo(p10[0], p10[1]);
          ctx.lineTo(p11[0], p11[1]); ctx.lineTo(p01[0], p01[1]);
          ctx.closePath();
          ctx.fill();
          ctx.strokeStyle = "rgba(180,190,205,0.28)";
          ctx.lineWidth = 0.7;
          ctx.stroke();
        }}
      }}
    }}

    function drawShadedNeuron(ctx, x, y, r, activation) {{
      // Classic 3Blue1Brown 3D-shaded white/gray sphere neuron with thin silver rim
      const g = ctx.createRadialGradient(x - r * 0.32, y - r * 0.32, r * 0.1, x, y, r);
      const bright = Math.floor(42 + activation * 213);
      const mid = Math.floor(20 + activation * 175);
      const dark = Math.floor(8 + activation * 95);
      g.addColorStop(0, `rgb(${{Math.min(255, bright + 25)}},${{Math.min(255, bright + 25)}},${{Math.min(255, bright + 25)}})`);
      g.addColorStop(0.55, `rgb(${{mid}},${{mid}},${{mid}})`);
      g.addColorStop(1, `rgb(${{dark}},${{dark}},${{dark}})`);

      ctx.save();
      if (activation > 0.72) {{
        ctx.shadowColor = "rgba(255,255,255,0.55)";
        ctx.shadowBlur = 12;
      }}
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = g;
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = `rgba(220,228,240,${{0.45 + activation * 0.45}})`;
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.restore();
    }}

    function draw3b1bFrame() {{
      const W = archCanvas.width, H = archCanvas.height;
      actx.fillStyle = "#000000";
      actx.fillRect(0, 0, W, H);

      const wavePos = (archTime * 0.014) % 4.5; // sweeping activation wave across layers 0..4
      const focusLayerIdx = {{ all: -1, rag: 0, gen: 1, critic: 2 }}[archFocus] ?? -1;

      // 1) Far-left perspective input grid
      drawPerspectiveInputGrid(actx, archTime);

      // Subtle connecting lines from tilted input plane to Layer 0 neurons
      NN_NODES[0].forEach((n, i) => {{
        actx.strokeStyle = "rgba(255,255,255,0.14)";
        actx.lineWidth = 1;
        actx.beginPath();
        actx.moveTo(146, 145 + i * 31);
        actx.lineTo(n.x - n.r, n.y);
        actx.stroke();
      }});

      // 2) Draw weighted Cyan (#29B6F6) & Vermilion-Red (#EF5350) straight neural connections
      NN_EDGES.forEach((e) => {{
        const distWave = Math.abs((e.li + 0.5) - wavePos);
        const pulse = Math.max(0, 1 - distWave * 0.9);
        const dimmed = focusLayerIdx >= 0 && e.li !== focusLayerIdx && !(focusLayerIdx === 2 && e.li === 3);
        const baseAlpha = dimmed ? 0.08 : (0.22 + e.strength * 0.42 + pulse * 0.36);

        actx.strokeStyle = e.isPos
          ? `rgba(41, 182, 246, ${{Math.min(0.95, baseAlpha)}})`
          : `rgba(239, 83, 80, ${{Math.min(0.92, baseAlpha)}})`;
        actx.lineWidth = dimmed ? 0.7 : (e.width * (0.85 + pulse * 0.4));
        actx.beginPath();
        actx.moveTo(e.a.x, e.a.y);
        actx.lineTo(e.b.x, e.b.y);
        actx.stroke();
      }});

      // 3) Draw shaded 3D-like spherical neuron nodes per layer
      NN_NODES.forEach((layer, li) => {{
        const distWave = Math.abs(li - wavePos);
        const waveBoost = Math.max(0, 1 - distWave * 0.85);
        layer.forEach((n, ni) => {{
          const osc = 0.5 + 0.5 * Math.sin(archTime * 0.035 + n.phase);
          // Final output neurons stay bright when wave reaches output
          const act = li === 4 ? (0.65 + 0.35 * waveBoost) : Math.min(1, 0.18 + osc * 0.48 + waveBoost * 0.42);
          drawShadedNeuron(actx, n.x, n.y, n.r, act);
        }});
      }});

      if (archPlaying) archTime += 1;
      requestAnimationFrame(draw3b1bFrame);
    }}

    // Video loader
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
    window.addEventListener("DOMContentLoaded", () => {{ scaleDeck(); renderSlide(); draw3b1bFrame(); }});
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(doc_html, encoding="utf-8")
    print(f"Built EVA-Magi 13-slide HTML deck: {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")
    return OUT_HTML


if __name__ == "__main__":
    build_presentation()
