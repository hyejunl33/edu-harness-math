"""Build self-contained 16:9 HTML presentation for EVA-Magi Multi Agent Orchestration System.

Every slide pairs concise engineering explanations with concrete real examples and embedded
images (real HWP pages, Processing 3D/2D slides, primary textbook pages, AI-Hub #71855
multimodal records, 3Blue1Brown pure-black logo neural network, and Apple M6 charts).
"""

from __future__ import annotations

import base64
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "figures"
LOGO_DIR = ROOT / "docs" / "logos"
ASSET_DIR = ROOT / "docs" / "assets"
OUT_HTML = ROOT / "docs" / "presentation.html"


def _b64(name: str, folder: Path = FIG_DIR) -> str:
    path = folder / name
    raw = path.read_bytes()
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def build_presentation() -> Path:
    fig1 = _b64("fig1_corpus_eda.png", FIG_DIR)
    fig2 = _b64("fig2_retriever_lora_before_after.png", FIG_DIR)
    fig3 = _b64("fig3_embedding_pca_shift.png", FIG_DIR)
    fig4 = _b64("fig4_critic_ablation.png", FIG_DIR)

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

    img_hwp_cover = _b64("hwp_cover.png", ASSET_DIR)
    img_hwp_body = _b64("hwp_body.png", ASSET_DIR)
    img_slide_3d = _b64("slide_3d_demo.png", ASSET_DIR)
    img_slide_cover = _b64("slide_cover_demo.png", ASSET_DIR)
    img_textbook_moral = _b64("textbook_moral_p1-1.png", ASSET_DIR)
    img_mathed_p1 = _b64("mathed_p1-001.png", ASSET_DIR)

    lora_metrics = json.loads((ROOT / "docs" / "lora_before_after_metrics.json").read_text(encoding="utf-8"))
    qual = lora_metrics.get("qualitative_examples", [])[:2]
    esc = html.escape

    qual_cards_html = ""
    for i, ex in enumerate(qual):
        b0 = ex["before_top3"][0]
        a0 = ex["after_top3"][0]
        b_rk = f"Rank #{ex['before_rank']}" if ex["before_rank"] else "Top-3 밖"
        a_rk = f"Rank #{ex['after_rank']}" if ex["after_rank"] else "Top-3 밖"
        qual_cards_html += f"""
          <div class="card" style="padding:12px 14px;gap:7px;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
              <span style="font-size:12.2px;font-weight:800;color:#1A1D24;">예시 {i + 1} · “{esc(ex['query'])}”</span>
              <span class="mono-pill">{b_rk} → {a_rk}</span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
              <div class="ex-box warn">
                <div class="ex-head warn">LoRA 전 Top-1 (오검색 · {b0['id']})</div>
                <div class="ex-txt">{esc(b0['snippet'])}…</div>
              </div>
              <div class="ex-box ok">
                <div class="ex-head ok">LoRA 후 Top-1 (정답 적중 · {a0['id']})</div>
                <div class="ex-txt">{esc(a0['snippet'])}…</div>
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
      --glass: rgba(255, 255, 255, 0.88);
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
      padding: 34px 54px 64px 54px;
    }}
    .slide.active {{ display: flex; }}

    .slide-top {{
      display: flex; align-items: center; justify-content: flex-end;
      margin-bottom: 4px; flex-shrink: 0;
    }}
    .slide-idx {{ font-family: var(--font-mono); font-size: 12.5px; font-weight: 700; color: var(--ink-3); }}

    h1.hero-title {{
      font-size: 60px; font-weight: 900; line-height: 1.12; letter-spacing: -0.03em;
      background: linear-gradient(95deg, #1A1D24 0%, #9D174D 54%, #635BFF 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      margin-bottom: 20px;
    }}
    .hero-flow {{
      display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-top: 26px;
    }}
    .flow-node {{
      padding: 13px 20px; border-radius: 14px;
      background: rgba(255, 255, 255, 0.92); border: 1.4px solid var(--border);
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
      font-size: 31px; font-weight: 850; letter-spacing: -0.025em; color: var(--ink);
      margin-bottom: 4px;
    }}
    p.s-sub {{ font-size: 15px; color: var(--ink-2); margin-bottom: 14px; line-height: 1.48; }}

    .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 14px; min-height: 0; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: stretch; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; align-items: stretch; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; align-items: stretch; }}
    .grid-12 {{ display: grid; grid-template-columns: 1.12fr 0.88fr; gap: 18px; align-items: stretch; }}

    .card {{
      background: var(--glass); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border); border-radius: 16px;
      padding: 16px 18px;
      box-shadow: 0 10px 28px -14px rgba(229, 110, 148, 0.2), 0 2px 6px rgba(26, 29, 36, 0.03);
      display: flex; flex-direction: column; gap: 8px;
    }}
    .card.indigo {{ border-color: rgba(99, 91, 255, 0.35); background: rgba(248, 249, 255, 0.92); }}
    .card.emerald {{ border-color: rgba(16, 185, 129, 0.35); background: rgba(240, 253, 244, 0.92); }}
    .card.rose {{ border-color: rgba(229, 110, 148, 0.45); background: rgba(255, 245, 249, 0.94); }}

    .card-kicker {{ font-family: var(--font-mono); font-size: 11.5px; font-weight: 700; color: var(--rose-deep); }}
    .card-kicker.indigo {{ color: #3730A3; }}
    .card-kicker.emerald {{ color: #047857; }}

    .card h3 {{ font-size: 17.5px; font-weight: 800; color: var(--ink); letter-spacing: -0.015em; }}
    .card p, .card li {{ font-size: 13.6px; color: var(--ink-2); line-height: 1.52; }}
    .card ul {{ padding-left: 17px; display: flex; flex-direction: column; gap: 5px; }}

    /* Concrete Example Callout & Thumbnail Strip */
    .ex-box {{
      border-radius: 10px; padding: 8px 10px; font-size: 12.2px; line-height: 1.46;
      border: 1px solid rgba(235, 178, 203, 0.5); background: #FFFFFF; color: var(--ink);
    }}
    .ex-box.warn {{ background: #FFFBEB; border-color: #FDE68A; }}
    .ex-box.ok {{ background: #ECFDF5; border-color: #A7F3D0; }}
    .ex-box.dark {{
      background: #141726; border-color: rgba(99, 91, 255, 0.4); color: #E2E8F0;
      font-family: var(--font-mono); font-size: 11.4px; line-height: 1.5;
    }}
    .ex-head {{ font-size: 11px; font-weight: 800; margin-bottom: 3px; color: var(--rose-deep); }}
    .ex-head.warn {{ color: #B45309; }}
    .ex-head.ok {{ color: #047857; }}
    .ex-head.indigo {{ color: #3730A3; }}
    .ex-txt {{ font-size: 11.8px; color: var(--ink-2); line-height: 1.42; }}

    .mono-pill {{
      font-family: var(--font-mono); font-size: 10.5px; font-weight: 700;
      padding: 2px 8px; border-radius: 999px; background: var(--indigo-soft); color: #3730A3;
      white-space: nowrap;
    }}

    .thumb-card {{
      background: #FFFFFF; border: 1.2px solid var(--border); border-radius: 12px;
      padding: 8px; display: flex; gap: 10px; align-items: center;
      box-shadow: 0 6px 16px -10px rgba(15, 23, 42, 0.16);
    }}
    .thumb-img {{
      border-radius: 8px; border: 1px solid #E2E8F0; object-fit: cover; display: block; flex-shrink: 0;
    }}

    table.data-tbl {{
      width: 100%; border-collapse: collapse; font-size: 12.8px;
      background: rgba(255,255,255,0.92); border-radius: 14px; overflow: hidden;
      border: 1px solid var(--border);
    }}
    table.data-tbl th, table.data-tbl td {{
      padding: 9px 12px; text-align: left; border-bottom: 1px solid rgba(235, 178, 203, 0.35);
      vertical-align: top; line-height: 1.45;
    }}
    table.data-tbl th {{
      background: linear-gradient(90deg, #FFF0F5, #EEF2FF);
      font-weight: 800; color: var(--ink); font-size: 12.5px;
    }}
    table.data-tbl tr:last-child td {{ border-bottom: none; }}

    .fig-frame {{
      background: #FFFFFF; border: 1.4px solid var(--border); border-radius: 14px;
      padding: 8px; box-shadow: 0 10px 28px -12px rgba(99, 91, 255, 0.14);
      display: flex; align-items: center; justify-content: center; overflow: hidden;
    }}
    .fig-frame img {{ max-width: 100%; max-height: 365px; object-fit: contain; display: block; }}

    .formula-box {{
      font-family: var(--font-mono); font-size: 12.4px; font-weight: 600;
      padding: 10px 15px; border-radius: 12px;
      background: #141726; color: #F8FAFC; line-height: 1.58;
      border: 1px solid rgba(99, 91, 255, 0.38);
    }}
    .formula-box .hl {{ color: #FF7EB6; }}
    .formula-box .hl2 {{ color: #58C4DD; }}
    .formula-box .hl3 {{ color: #83C167; }}

    /* Pure-Black Manim / KGW Paper-Style Architecture Diagram (Slide 4) */
    .stage-3b1b {{
      background: #000000; border-radius: 14px;
      border: 1px solid #262A34;
      box-shadow: 0 22px 54px -18px rgba(0, 0, 0, 0.72);
      overflow: hidden; position: relative;
      display: flex; flex-direction: column;
    }}
    .manim-wrap {{
      position: relative; width: 100%; height: 500px; background: #000000;
    }}
    #arch-svg {{ width: 100%; height: 100%; display: block; }}
    .m-box {{ fill: #000000; stroke: #E2E8F0; stroke-width: 1.6; }}
    .m-box.orange {{ stroke: #D99B58; }}
    .m-box.green {{ stroke: #6DA35C; }}
    .m-box.cyan {{ stroke: #58B8D0; }}
    .m-box.coral {{ stroke: #D15B4E; }}
    .m-title {{ fill: #F8FAFC; font-family: var(--font-sans); font-size: 15px; font-weight: 700; text-anchor: middle; }}
    .m-sub {{ fill: #94A3B8; font-family: var(--font-mono); font-size: 11px; font-weight: 500; text-anchor: middle; }}
    .m-math {{ fill: #F8FAFC; font-family: 'Georgia', 'Times New Roman', serif; font-style: italic; font-size: 18px; }}
    .m-math.green {{ fill: #78B866; }}
    .m-math.orange {{ fill: #E2A35E; }}
    .m-math.coral {{ fill: #E06C60; }}
    .m-edge {{ fill: none; stroke: #CBD5E1; stroke-width: 1.5; }}
    .m-edge.orange {{ stroke: #D99B58; }}
    .m-edge.green {{ stroke: #6DA35C; }}
    .m-edge.coral {{ stroke: #D15B4E; stroke-dasharray: 6 5; }}
    .m-edge.cyan {{ stroke: #58B8D0; }}
    .m-tile {{ stroke: #E2E8F0; stroke-width: 1; }}
    .m-group {{ transition: opacity 0.25s ease; }}
    .m-group.dim {{ opacity: 0.16; }}
    .m-pulse {{ opacity: 0.95; }}
    .nn-footer-bar {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 10px 20px; background: #080A0F; border-top: 1px solid #1E222D;
    }}
    .nn-legend {{ display: flex; align-items: center; gap: 18px; font-size: 12.2px; color: #CBD5E1; font-weight: 600; }}
    .leg-dot {{ display: inline-block; width: 18px; height: 2.5px; border-radius: 2px; margin-right: 6px; vertical-align: middle; }}
    .b1b-btns {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .b1b-btn {{
      padding: 5px 12px; border-radius: 999px;
      border: 1px solid #2C3344; background: #11151E; color: #CBD5E1;
      font-size: 12px; font-weight: 700; cursor: pointer; transition: all 0.15s ease;
    }}
    .b1b-btn:hover, .b1b-btn.active {{
      background: #1B283A; color: #FFFFFF; border-color: #58B8D0;
    }}

    /* Video Slot */
    .video-shell {{
      background: #14121D; border-radius: 16px; border: 2px solid rgba(229, 110, 148, 0.55);
      overflow: hidden; display: flex; flex-direction: column; align-items: center; justify-content: center;
      min-height: 410px; position: relative;
    }}
    .video-shell video {{ width: 100%; height: 100%; max-height: 430px; object-fit: contain; display: none; background: #000; }}
    .video-placeholder {{
      text-align: center; color: #F8FAFC; padding: 26px; display: flex; flex-direction: column; align-items: center; gap: 12px;
    }}
    .video-btn {{
      padding: 9px 17px; border-radius: 11px; border: none; cursor: pointer;
      background: linear-gradient(90deg, #E56E94, #635BFF); color: #fff;
      font-weight: 700; font-size: 13.5px;
    }}
    .video-btn.secondary {{ background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.28); }}

    .ref-list {{ display: flex; flex-direction: column; gap: 8px; list-style: none; }}
    .ref-list li {{
      background: rgba(255,255,255,0.92); border: 1px solid var(--border);
      border-radius: 11px; padding: 9px 14px; font-size: 13.2px; color: var(--ink-2); line-height: 1.45;
      display: flex; justify-content: space-between; align-items: center; gap: 14px;
    }}
    .ref-list strong {{ color: var(--ink); }}
    .ref-use {{
      font-family: var(--font-mono); font-size: 11px; font-weight: 700;
      padding: 3px 9px; border-radius: 8px; background: var(--rose-soft); color: var(--rose-deep);
      white-space: nowrap; flex-shrink: 0;
    }}

    .nav-bar {{
      position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%); z-index: 30;
      display: flex; align-items: center; gap: 10px;
      padding: 5px 15px; border-radius: 999px;
      background: rgba(255, 255, 255, 0.92); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border);
      box-shadow: 0 8px 24px rgba(229, 110, 148, 0.2);
    }}
    .nav-bar button {{
      padding: 5px 12px; border-radius: 999px; border: 1px solid var(--border);
      background: #FFF7F9; color: var(--ink); font-size: 12.5px; font-weight: 700; cursor: pointer;
    }}
    .nav-bar button:hover {{ background: var(--rose-soft); color: var(--rose-deep); }}
    #counter {{ font-family: var(--font-mono); font-size: 12.5px; font-weight: 700; color: var(--ink); min-width: 62px; text-align: center; }}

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
      <div class="slide-top"><span class="slide-idx">01 / 13</span></div>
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

    <!-- SLIDE 2: MOTIVATION WITH CONCRETE VISUAL EXAMPLES -->
    <section class="slide" data-title="1. 작품 제작 동기">
      <div class="slide-top"><span class="slide-idx">02 / 13</span></div>
      <h2 class="s-title">작품 제작 동기: 기존 제로샷 AI 수업안의 구조적 한계</h2>
      <p class="s-sub">일반 LLM에 단순 프롬프트로 수업안을 요청할 때 발생하는 3가지 핵심 문제를 실제 출력 사례와 함께 진단했습니다.</p>
      <div class="content">
        <div class="grid-3">
          <div class="card rose">
            <span class="card-kicker">문제 1 · 근거 Context 부재</span>
            <h3>교육과정·지도서 기반 결여</h3>
            <ul>
              <li>제로샷 LLM은 국가 2022 개정 성취기준과 단원별 지도 중점, 대표 오개념에 대한 검증된 컨텍스트 없이 일반 지식에 의존함.</li>
              <li>실제 교과서 흐름과 어긋나거나 환각이 섞인 활동이 출력됨.</li>
            </ul>
            <div class="ex-box warn" style="margin-top:auto;">
              <div class="ex-head warn">구체 대비 예시</div>
              <div class="ex-txt"><strong>일반 LLM:</strong> 출처 없는 임의 목표·추상적 설명 나열<br/><strong>EVA-Magi RAG:</strong> <code>[4과05-01]</code> 성취기준 + <code>AI-Hub #71855</code> 변인 통제 실험 근거 직접 인용</div>
            </div>
          </div>

          <div class="card indigo">
            <span class="card-kicker indigo">문제 2 · 학습자 발달단계 미반영</span>
            <h3>교육론 기반 수업 설계 부재</h3>
            <ul>
              <li>초등 학습자의 인지 발달 특성과 구체적 조작·시각화 단계를 무시하고 추상 설명이나 단순 문제 풀이 위주로 구성함.</li>
              <li>수업안 흐름과 직관적으로 연결되는 인터랙티브 수업발표자료가 함께 제공되지 않음.</li>
            </ul>
            <div class="ex-box" style="margin-top:auto;display:flex;gap:8px;align-items:center;">
              <img src="{img_slide_3d}" class="thumb-img" style="width:94px;height:62px;" alt="수업발표자료 예시" />
              <div class="ex-txt"><strong>해결 예시:</strong> 교사 발문·예상 반응과 1:1 연동되는 3D/2D 인터랙티브 수업자료 동시 생성</div>
            </div>
          </div>

          <div class="card emerald">
            <span class="card-kicker emerald">문제 3 · 현장 문서 규격 정밀 작성</span>
            <h3>글꼴·글자 크기·수업안 양식 정합</h3>
            <ul>
              <li>현장 수업안은 지정된 글꼴, 글자 크기, 표 테두리, 항목 구성을 정확히 지켜 HWP 문서로 작성해야 함.</li>
              <li><strong>HOP 오픈소스 프로그램</strong>을 에이전트에 연동해 양식 깨짐 없이 HWP 파일을 규격대로 자동 작성함.</li>
            </ul>
            <div class="ex-box ok" style="margin-top:auto;display:flex;gap:8px;align-items:center;">
              <img src="{img_hwp_body}" class="thumb-img" style="width:66px;height:84px;" alt="실제 HWP 본문 출력 예시" />
              <div class="ex-txt"><strong>실제 출력 예시:</strong> 명조 글꼴·표 점선/실선·과정(분)·중심내용·발문·유의점(※) 칸이 정확히 정렬된 HWP 문서</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 3: PURPOSE & CONTENT WITH CONCRETE EXAMPLES & IMAGES -->
    <section class="slide" data-title="2. 제작 목적 및 핵심 내용">
      <div class="slide-top"><span class="slide-idx">03 / 13</span></div>
      <h2 class="s-title">제작 목적 및 핵심 작품 내용</h2>
      <p class="s-sub">자연어 입력부터 검증된 수업안·수업발표자료 출력까지 4가지 핵심 목표와 실제 산출 예시입니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card indigo">
            <span class="card-kicker indigo">목적 1 · 자연어 기반 교육과정·교육론 결합 수업안</span>
            <h3>신뢰할 수 있는 근거 중심 수업 설계</h3>
            <p>교사가 자연어로 수업을 요청하면 관련 <strong>2022 개정 교육과정 내용·성취기준(Criteria)</strong>과 해당 수업에 적합한 <strong>교육철학·수업론 원리</strong>를 자동 결합해 수업안을 작성합니다.</p>
            <div class="ex-box">
              <div class="ex-head indigo">실제 자연어 → 자동 매칭 예시</div>
              <div class="ex-txt"><strong>입력:</strong> “초3 도덕 생명이 소중한 까닭 탐구 수업안 만들어줘”<br/><strong>자동 결합:</strong> 국정 도덕3 교과서·지도서 + <code>[4도01-01]</code> + 공감·역할극·성찰 수업론</div>
            </div>
          </div>

          <div class="card rose">
            <span class="card-kicker">목적 2 · 수업안 연계 수업발표자료 자동 생성</span>
            <h3>학습 흐름과 정합된 인터랙티브 발표자료</h3>
            <p>수업안의 도입–전개–정리 흐름과 발문을 그대로 반영해 교실에서 즉시 활용할 수 있는 인터랙티브 수업발표자료를 자동 구성합니다.</p>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:auto;">
              <img src="{img_slide_cover}" class="thumb-img" style="width:100%;height:92px;" alt="수업발표자료 표지 예시" />
              <img src="{img_slide_3d}" class="thumb-img" style="width:100%;height:92px;" alt="수업발표자료 활동 예시" />
            </div>
          </div>

          <div class="card emerald">
            <span class="card-kicker emerald">목적 3 · 하네싱 및 정량 메트릭 기반 출력</span>
            <h3>평가·교정 루프를 통과한 산출물 보장</h3>
            <p>단발성 생성이 아닌 Critic 모델의 4축 정량 평가와 자동 교정 하네싱을 통과한 수업안(HOP HWP)과 발표자료만 최종 출력합니다.</p>
            <div class="ex-box ok" style="display:flex;gap:10px;align-items:center;margin-top:auto;">
              <img src="{img_hwp_cover}" class="thumb-img" style="width:58px;height:76px;" alt="HWP 표지 예시" />
              <div class="ex-txt"><strong>하네스 교정 예시:</strong> 초안 <code>2.5/5.0 (발문 부족·조작 누락)</code> → Critic 피드백 반영 → <strong>교정본 5.0/5.0 PASS</strong> → HOP HWP 출력</div>
            </div>
          </div>

          <div class="card">
            <span class="card-kicker">목적 4 · 로컬 분산 멀티 에이전트 파이프라인</span>
            <h3>Apple M6 로컬 ML + OpenCode Go 오케스트레이션</h3>
            <p><strong>Mac mini M6 (32GB)</strong>가 Fine-Tuned 검색기·평가기를 전담 서빙하고, 개발 호스트는 <strong>OpenCode Go DeepSeek 4.1</strong>로 생성·오케스트레이션만 수행합니다.</p>
            <div class="ex-box dark" style="margin-top:auto;">
              Mac M6 (:8095) → /v1/embeddings (EmbeddingGemma-2 LoRA)<br/>
              OpenCode Go    → deepseek-v4.1-flash (Draft/Refine JSON)<br/>
              Mac M6 (:8095) → /v1/critic/score (Qwen3-4B MLX LoRA)
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 4: MANIM / KGW PAPER-STYLE BLOCK & VECTOR ARCHITECTURE WITH OFFICIAL LOGOS -->
    <section class="slide" data-title="3. 시스템 전체 아키텍처 (Manim 블록·벡터 다이어그램)">
      <div class="slide-top"><span class="slide-idx">04 / 13</span></div>
      <h2 class="s-title">EVA-Magi 멀티 에이전트 데이터 · ML · LLM 아키텍처</h2>
      <p class="s-sub">자연어 입력(q)이 Fine-Tuned RAG 검색, DeepSeek 4.1 생성, Qwen3-4B 4축 메트릭 평가·교정을 거쳐 최종 산출물로 출력되는 실제 구조</p>
      <div class="content">
        <div class="stage-3b1b">
          <div class="manim-wrap">
            <svg id="arch-svg" viewBox="0 0 1324 500" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <marker id="arr-w" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#CBD5E1"/>
                </marker>
                <marker id="arr-o" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#D99B58"/>
                </marker>
                <marker id="arr-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#6DA35C"/>
                </marker>
                <marker id="arr-c" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#D15B4E"/>
                </marker>
                <marker id="arr-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#58B8D0"/>
                </marker>
              </defs>

              <!-- Title inside black board -->
              <text x="662" y="28" fill="#F8FAFC" font-size="19" font-weight="700" text-anchor="middle" font-family="Pretendard, sans-serif">EVA-Magi Multi Agent Orchestration Pipeline</text>

              <!-- ── GROUP 1: INPUTS + SUBJECT GATE + HYBRID RETRIEVAL ── -->
              <g class="m-group" data-group="rag">
                <!-- 1A) Natural Language Query with LABELED concrete Korean tokens -->
                <rect x="20" y="54" width="212" height="92" class="m-box"/>
                <text x="126" y="77" class="m-title" style="font-size:13.5px;">자연어 수업 요청 (입력)</text>
                <rect x="30" y="90" width="44" height="24" rx="4" fill="#4C9BB0" class="m-tile"/>
                <text x="52" y="106" fill="#FFFFFF" font-size="11.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">초3</text>
                <rect x="79" y="90" width="44" height="24" rx="4" fill="#D99B58" class="m-tile"/>
                <text x="101" y="106" fill="#FFFFFF" font-size="11.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">도덕</text>
                <rect x="128" y="90" width="44" height="24" rx="4" fill="#6DA35C" class="m-tile"/>
                <text x="150" y="106" fill="#FFFFFF" font-size="11.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">생명</text>
                <rect x="177" y="90" width="45" height="24" rx="4" fill="#8C6A9E" class="m-tile"/>
                <text x="199" y="106" fill="#FFFFFF" font-size="11" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">수업안</text>
                <text x="126" y="135" class="m-sub">자유 자연어 문장 입력</text>

                <!-- 1B) Trusted Corpus Box (LARGE Official AI-Hub + 교육부 + HF Logos) -->
                <rect x="20" y="198" width="212" height="176" class="m-box orange"/>
                <rect x="30" y="208" width="192" height="46" rx="8" fill="#FFFFFF"/>
                <image href="{logo_aihub}" x="36" y="212" width="118" height="38" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_hf}" x="172" y="212" width="40" height="38" preserveAspectRatio="xMidYMid meet"/>
                <rect x="30" y="260" width="192" height="42" rx="8" fill="#FFFFFF"/>
                <image href="{logo_moe}" x="38" y="264" width="176" height="34" preserveAspectRatio="xMidYMid meet"/>
                <text x="126" y="328" class="m-title" style="font-size:14px;">신뢰 원천 데이터셋</text>
                <text x="126" y="348" class="m-sub">전처리·청킹 완료 (261청크)</text>
                <text x="126" y="364" class="m-sub" style="fill:#D99B58;">[과목|단원|출처] 메타 태깅</text>

                <!-- Both Query & Corpus enter Subject Gate -->
                <path id="p-q-gate" d="M 232 100 L 252 100 L 252 204 L 270 204" class="m-edge" marker-end="url(#arr-w)"/>
                <path id="p-db-gate" d="M 232 286 L 252 286 L 252 246 L 270 246" class="m-edge orange" marker-end="url(#arr-o)"/>

                <!-- 1C) Subject Gate (Real-time subject filtering box) -->
                <rect x="276" y="152" width="150" height="156" class="m-box orange"/>
                <text x="351" y="178" class="m-title" style="font-size:14px;">교과 게이트</text>
                <text x="351" y="196" class="m-sub">질의 과목 자동 추출</text>
                <rect x="288" y="208" width="126" height="22" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1"/>
                <text x="351" y="223" fill="#86EFAC" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">해당 과목 (도덕) ✓</text>
                <rect x="288" y="235" width="126" height="22" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1"/>
                <text x="351" y="250" fill="#86EFAC" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">공통 교육론 ✓</text>
                <rect x="288" y="262" width="126" height="22" rx="4" fill="#3B1A1A" stroke="#D15B4E" stroke-width="1"/>
                <text x="351" y="277" fill="#FCA5A5" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">타 교과 제외 ✕</text>
                <text x="351" y="300" class="m-sub" style="fill:#D99B58;">후보 풀 1차 필터링</text>

                <!-- Subject Gate sends filtered docs + query to BOTH Dense (EmbeddingGemma-2) and Lexical (TF-IDF) -->
                <path id="p-gate-dense" d="M 426 204 L 448 204 L 448 118 L 466 118" class="m-edge cyan" marker-end="url(#arr-b)"/>
                <path id="p-gate-lex" d="M 426 254 L 448 254 L 448 312 L 466 312" class="m-edge orange" marker-end="url(#arr-o)"/>

                <!-- 1D-Top) EmbeddingGemma-2 LoRA (LARGE Official Google + Google Brain + Gemma Logos) -->
                <rect x="472" y="48" width="218" height="146" class="m-box cyan"/>
                <rect x="482" y="58" width="198" height="54" rx="8" fill="#FFFFFF"/>
                <image href="{logo_google}" x="490" y="67" width="36" height="36" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_deepmind}" x="532" y="67" width="36" height="36" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_gemma}" x="574" y="67" width="36" height="36" preserveAspectRatio="xMidYMid meet"/>
                <text x="646" y="83" fill="#0F172A" font-size="11.5" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">Google</text>
                <text x="646" y="99" fill="#3730A3" font-size="11.5" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">Brain</text>
                <text x="581" y="138" class="m-title" style="font-size:15px;">EmbeddingGemma-2</text>
                <text x="581" y="158" class="m-sub">MPS LoRA (768d 의미 검색)</text>
                <text x="581" y="177" class="m-sub" style="fill:#58B8D0;">Recall@5 1.000 · 마진 4.1×</text>

                <!-- 1D-Bottom) Korean Char TF-IDF Lexical Scorer -->
                <rect x="472" y="264" width="218" height="96" class="m-box orange"/>
                <text x="581" y="295" class="m-title" style="font-size:14.5px;">키워드 검색 (TF-IDF)</text>
                <text x="581" y="317" class="m-sub">한국어 char(2~4) 어휘 일치</text>
                <text x="581" y="336" class="m-sub" style="fill:#D99B58;">성취기준 코드·용어 정밀 매칭</text>

                <!-- Explicit Korean-labeled weighted fusion into (+) -->
                <path id="p-dense-plus" d="M 690 120 L 748 120 L 748 198" class="m-edge cyan" marker-end="url(#arr-b)"/>
                <text x="720" y="110" fill="#58B8D0" font-size="11.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">의미 ×0.75</text>

                <path id="p-lex-plus" d="M 690 312 L 748 312 L 748 250" class="m-edge orange" marker-end="url(#arr-o)"/>
                <text x="720" y="332" fill="#D99B58" font-size="11.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">어휘 ×0.25</text>

                <circle cx="748" cy="224" r="20" fill="#000000" stroke="#F8FAFC" stroke-width="1.8"/>
                <text x="748" y="231" fill="#F8FAFC" font-size="22" font-weight="600" text-anchor="middle">+</text>
                <text x="748" y="266" class="m-sub" style="fill:#86EFAC;">Top-6 근거</text>
              </g>

              <!-- ── GROUP 2: DEEPSEEK 4.1 GENERATOR (LARGE OFFICIAL DEEPSEEK LOGO) ── -->
              <g class="m-group" data-group="gen">
                <path id="p-plus-gen" d="M 768 224 L 792 224 L 792 142 L 808 142" class="m-edge green" marker-end="url(#arr-g)"/>
                <rect x="814" y="68" width="204" height="148" class="m-box green"/>
                <rect x="824" y="78" width="184" height="54" rx="8" fill="#FFFFFF"/>
                <image href="{logo_deepseek}" x="834" y="84" width="44" height="42" preserveAspectRatio="xMidYMid meet"/>
                <text x="940" y="103" fill="#0F172A" font-size="15.5" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">DeepSeek</text>
                <text x="940" y="122" fill="#2563EB" font-size="12.5" font-weight="800" text-anchor="middle" font-family="JetBrains Mono,monospace">v4.1 Flash</text>
                <text x="916" y="160" class="m-title" style="font-size:15px;">수업안·자료 생성기</text>
                <text x="916" y="182" class="m-sub">OpenCode Go CLI</text>
                <text x="916" y="200" class="m-sub" style="fill:#6DA35C;">근거 기반 초안·교정 생성</text>
              </g>

              <!-- ── GROUP 3: QWEN3-4B MLX LORA CRITIC & LABELED 4-AXIS METRICS ── -->
              <g class="m-group" data-group="critic">
                <path id="p-gen-cri" d="M 1018 142 L 1068 142" class="m-edge" marker-end="url(#arr-w)"/>
                <text x="1043" y="132" fill="#CBD5E1" font-size="11" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">초안</text>

                <rect x="1074" y="68" width="214" height="148" class="m-box"/>
                <rect x="1084" y="78" width="194" height="54" rx="8" fill="#FFFFFF"/>
                <image href="{logo_qwen}" x="1096" y="85" width="42" height="40" preserveAspectRatio="xMidYMid meet"/>
                <text x="1204" y="103" fill="#0F172A" font-size="16" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">Qwen3-4B</text>
                <text x="1204" y="122" fill="#6D28D9" font-size="11.5" font-weight="800" text-anchor="middle" font-family="JetBrains Mono,monospace">MLX LoRA</text>
                <text x="1181" y="160" class="m-title" style="font-size:15px;">Magi Critic 평가기</text>
                <text x="1181" y="182" class="m-sub">Apple M6 32GB</text>
                <text x="1181" y="200" class="m-sub">4축 루브릭 정량 채점</text>

                <!-- 4 LABELED Metric Boxes (clear Korean labels, zero mystery squares!) -->
                <path id="p-cri-s" d="M 1181 216 L 1181 240" class="m-edge"/>
                <rect x="1102" y="242" width="158" height="22" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.2"/>
                <text x="1181" y="257" fill="#86EFAC" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S1 성취기준 정합성 (1~5)</text>
                <rect x="1102" y="268" width="158" height="22" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.2"/>
                <text x="1181" y="283" fill="#86EFAC" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S2 학습자 발달적합성 (1~5)</text>
                <rect x="1102" y="294" width="158" height="22" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.2"/>
                <text x="1181" y="309" fill="#86EFAC" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S3 표상 전개 구조 (1~5)</text>
                <rect x="1102" y="320" width="158" height="22" rx="4" fill="#3B1A1A" stroke="#D15B4E" stroke-width="1.2"/>
                <text x="1181" y="335" fill="#FCA5A5" font-size="11.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S4 수업 구성 완결성 (1~5)</text>

                <!-- Iterative Refinement Feedback Loop back to DeepSeek 4.1 -->
                <path id="p-loop" d="M 1102 331 L 916 331 L 916 222" class="m-edge coral" marker-end="url(#arr-c)"/>
                <text x="1008" y="352" fill="#E06C60" font-size="12.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">평균 &lt; 4.0 : 피드백 교정 루프</text>
              </g>

              <!-- ── GROUP 4: FINAL OUTPUTS (LARGE HOP HWP + PROCESSING / P5.JS LOGOS) ── -->
              <g class="m-group" data-group="out">
                <path id="p-s-out1" d="M 1181 342 L 1181 372 L 948 372 L 948 388" class="m-edge green" marker-end="url(#arr-g)"/>
                <path id="p-s-out2" d="M 1181 342 L 1181 388" class="m-edge cyan" marker-end="url(#arr-b)"/>
                <text x="1226" y="366" fill="#86EFAC" font-size="12" font-weight="800" text-anchor="middle" font-family="JetBrains Mono,monospace">PASS ≥ 4.0</text>

                <!-- Output 1: HOP HWP Lesson Plan -->
                <rect x="814" y="394" width="256" height="88" class="m-box green"/>
                <rect x="828" y="414" width="48" height="48" rx="10" fill="#0095DA"/>
                <text x="852" y="447" fill="#FFFFFF" font-size="26" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">한</text>
                <text x="970" y="432" class="m-title" style="font-size:15px;">HOP · HWP 수업안</text>
                <text x="970" y="454" class="m-sub">글꼴·크기·표 양식 정합</text>

                <!-- Output 2: Processing + p5.js Interactive Slides -->
                <rect x="1096" y="394" width="192" height="88" class="m-box cyan"/>
                <rect x="1108" y="404" width="168" height="42" rx="8" fill="#FFFFFF"/>
                <image href="{logo_processing}" x="1120" y="409" width="34" height="32" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_p5}" x="1164" y="409" width="96" height="32" preserveAspectRatio="xMidYMid meet"/>
                <text x="1192" y="468" class="m-title" style="font-size:14.5px;">수업발표자료</text>
              </g>

              <!-- Animated signal packets traveling along the real dataflow paths -->
              <circle class="m-pulse" r="4" fill="#F8FAFC"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-q-gate"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#D99B58"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-db-gate"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#58B8D0"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#p-gate-dense"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#D99B58"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#p-gate-lex"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#58B8D0"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-dense-plus"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#6DA35C"><animateMotion dur="2.2s" repeatCount="indefinite"><mpath href="#p-plus-gen"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#F8FAFC"><animateMotion dur="2.2s" repeatCount="indefinite"><mpath href="#p-gen-cri"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#D15B4E"><animateMotion dur="3.2s" repeatCount="indefinite"><mpath href="#p-loop"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#6DA35C"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#p-s-out1"/></animateMotion></circle>
              <circle class="m-pulse" r="4" fill="#58B8D0"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-s-out2"/></animateMotion></circle>
            </svg>
          </div>

          <div class="nn-footer-bar">
            <div class="nn-legend">
              <span><span class="leg-dot" style="background:#58B8D0;"></span>Dense 임베딩 / 발표자료</span>
              <span><span class="leg-dot" style="background:#D99B58;"></span>원천 데이터 / 메타 게이트</span>
              <span><span class="leg-dot" style="background:#6DA35C;"></span>근거 합성 / PASS 출력</span>
              <span><span class="leg-dot" style="background:#D15B4E;"></span>Critic 피드백 교정 루프</span>
              <span style="display:inline-flex;align-items:center;gap:5px;color:#94A3B8;">
                <img src="{logo_apple}" alt="Apple" style="height:12px;opacity:0.85;" /> Mac M6 32GB
              </span>
            </div>
            <div class="b1b-btns">
              <button class="b1b-btn active" type="button" onclick="setArchFocus('all', this)">전체 흐름</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('rag', this)">① 데이터·RAG</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('gen', this)">② DeepSeek</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('critic', this)">③ Qwen Critic</button>
              <button class="b1b-btn" type="button" onclick="setArchFocus('out', this)">④ 최종 출력</button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 5: TRUSTED DATASETS WITH REAL SOURCE THUMBNAILS & SAMPLE SNIPPETS -->
    <section class="slide" data-title="4. 신뢰도 있는 RAG 데이터셋 구축">
      <div class="slide-top"><span class="slide-idx">05 / 13</span></div>
      <h2 class="s-title">신뢰도 있는 RAG 데이터셋 원천 · 실물 자료 및 활용 목적</h2>
      <p class="s-sub">각 원천 자료가 파이프라인에서 어떤 구체적 역할을 수행하는지 실제 적재 샘플과 함께 구성했습니다.</p>
      <div class="content">
        <table class="data-tbl">
          <thead>
            <tr>
              <th style="width:22%">데이터 원천</th>
              <th style="width:23%">원천 출처</th>
              <th style="width:55%">구축 방식 및 핵심 활용 역할 (구체적 데이터 예시 포함)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>AI-Hub 교과 단계별 교과 데이터 (#71855)</strong></td>
              <td>NIA AI-Hub 공식 데이터<br/>(<code>aihub_71855.py</code>)</td>
              <td>성취기준·본문·삽화 캡션·QA를 단일 의미 단위로 정규화. <strong>실제 예시:</strong> <code>[2수03-01]</code> 모형시계 삽화 캡션 + “긴바늘 12→4 몇 분?” QA를 발문·활동 생성 근거로 공급.</td>
            </tr>
            <tr>
              <td><strong>2022 개정 교육과정 및 국정 교과서</strong></td>
              <td>교육부 고시 제2022-33호<br/>도덕3 교과서 · 통합·사회 PDF</td>
              <td>전 교과 성취기준과 교과서 본문을 <code>pdftotext</code>로 정제 추출. <strong>실제 예시:</strong> <code>도덕3_7_1_교과서.pdf</code> “생명을 소중히 여기는 우리” 단원 원문을 자연어 질의에 자동 매핑.</td>
            </tr>
            <tr>
              <td><strong>초등 교육론 원전 &amp; 교사용 지도서</strong></td>
              <td>『초등수학교육론』 PDF<br/>도덕 지도서 · 통합 70문항</td>
              <td>원전 992구간에서 목차·OCR 노이즈 제거 후 핵심 이론·오개념·지도 유의점 추출. <strong>실제 예시:</strong> <code>구체적 조작기·EIS</code> 원리와 <code>도덕3 지도서</code> 단원 취지를 수업자 의도·유의점에 반영.</td>
            </tr>
            <tr>
              <td><strong>공개 한국어 교과 QA 코퍼스</strong></td>
              <td>HuggingFace <code>orca-math-ko</code><br/><code>HAERAE-HUB/KMMLU</code></td>
              <td>Datasets API로 초등 서술형 풀이 및 과학·사회·교육학·윤리 QA를 균형 수집. <strong>실제 예시:</strong> 다교과 핵심 개념 QA로 활동 2·3 탐구 문제와 짝 미션 문항 다양성 확보.</td>
            </tr>
          </tbody>
        </table>

        <!-- Visual Gallery of Real Ingested Primary Sources -->
        <div class="grid-4">
          <div class="thumb-card">
            <img src="{img_textbook_moral}" class="thumb-img" style="width:52px;height:68px;" alt="도덕3 교과서 원천" />
            <div>
              <div style="font-size:11.5px;font-weight:800;color:var(--ink);">도덕 3-2 국정 교과서</div>
              <div style="font-size:10.8px;color:var(--ink-2);line-height:1.35;">7단원 「생명을 소중히 여기는 우리」 실제 PDF 적재</div>
            </div>
          </div>
          <div class="thumb-card">
            <img src="{img_mathed_p1}" class="thumb-img" style="width:52px;height:68px;" alt="초등수학교육론 원전" />
            <div>
              <div style="font-size:11.5px;font-weight:800;color:var(--ink);">2022 초등수학교육론</div>
              <div style="font-size:10.8px;color:var(--ink-2);line-height:1.35;">김진호 외 원전 PDF 1~320p 핵심 이론 균형 추출</div>
            </div>
          </div>
          <div class="thumb-card">
            <img src="{logo_aihub}" style="width:64px;height:auto;flex-shrink:0;" alt="AI-Hub 로고" />
            <div>
              <div style="font-size:11.5px;font-weight:800;color:var(--ink);">AI-Hub #71855</div>
              <div style="font-size:10.8px;color:var(--ink-2);line-height:1.35;">성취기준+텍스트+삽화캡션+QA 멀티모달 정규화</div>
            </div>
          </div>
          <div class="thumb-card">
            <img src="{logo_hf}" style="width:42px;height:42px;flex-shrink:0;" alt="HuggingFace 로고" />
            <div>
              <div style="font-size:11.5px;font-weight:800;color:var(--ink);">HF OpenMath &amp; KMMLU</div>
              <div style="font-size:10.8px;color:var(--ink-2);line-height:1.35;">초등 서술형 수학 + 과학·사회·교육학 QA 보강</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 6: ENGINEERING EDA WITH CONCRETE DISCOVERED SAMPLES -->
    <section class="slide" data-title="5. 데이터 엔지니어링 EDA 분석">
      <div class="slide-top"><span class="slide-idx">06 / 13</span></div>
      <h2 class="s-title">원천 데이터 엔지니어링 EDA: 실제 발견 사례와 정량 진단</h2>
      <p class="s-sub">실제 추출 원문을 진단해 노이즈 필터링, 교과 간 중첩 차단, 청크 길이 설계로 직접 연결했습니다.</p>
      <div class="content">
        <div class="fig-frame">
          <img src="{fig1}" alt="엔지니어링 EDA 차트" style="max-height:325px;" />
        </div>
        <div class="grid-3">
          <div class="card rose" style="padding:12px 14px;">
            <span class="card-kicker">① 원천 PDF 노이즈 실례 (51건 제거)</span>
            <div class="ex-box warn" style="font-size:11.4px;">
              <strong>제거된 실제 노이즈:</strong> <code>"그림입니다. 원본 그림의 이름: CLP00007..."</code>, <code>"─── 284 제2부 각론 지도서 ───"</code>
            </div>
            <p style="font-size:12.5px;">목차 점선·이미지 메타·한글 25자 미만 단문을 정제하고 교과별 균형 샘플링(992→261)을 적용했습니다.</p>
          </div>
          <div class="card indigo" style="padding:12px 14px;">
            <span class="card-kicker indigo">② Base 임베딩 교과 중첩 실례 (0.80~0.93)</span>
            <div class="ex-box" style="font-size:11.4px;">
              <strong>실측 중첩:</strong> <code>사회↔공통 0.93</code>, <code>과학↔공통 0.91</code>, <code>수학↔통합 0.87</code> → 타 교과 청크 혼입 유발
            </div>
            <p style="font-size:12.5px;">사전학습 임베딩만으로는 교과 경계가 뭉개지므로 Subject Gate + Hard-Negative LoRA가 필수임을 확인했습니다.</p>
          </div>
          <div class="card emerald" style="padding:12px 14px;">
            <span class="card-kicker emerald">③ 512-Token 청크 윈도우 실례</span>
            <div class="ex-box ok" style="font-size:11.4px;">
              <strong>실제 청크:</strong> 도덕3 지도서 1단원 취지 문단(<code>312자</code>)이 <code>max 420 / overlap 60</code> 안에 문장 절단 없이 보존
            </div>
            <p style="font-size:12.5px;">평균 280자 분포로 EmbeddingGemma-2의 512-token 컨텍스트에 최적화된 의미 단위를 확보했습니다.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 7: FEATURE ENGINEERING & MULTIMODAL FLATTENING CONCRETE EXAMPLE -->
    <section class="slide" data-title="6. Feature Engineering 및 멀티모달 청킹 실례">
      <div class="slide-top"><span class="slide-idx">07 / 13</span></div>
      <h2 class="s-title">Feature Engineering: 멀티모달 필드 병합 &amp; Hard Negative 실례</h2>
      <p class="s-sub">실제 AI-Hub #71855 레코드가 어떻게 단일 임베딩 청크로 평탄화되고, 대조학습(InfoNCE)에 투입되는지 예시로 보여줍니다.</p>
      <div class="content">
        <div class="grid-2">
          <!-- Left: Concrete Multimodal Flattening Visual Example -->
          <div class="card rose" style="gap:8px;">
            <span class="card-kicker">1. 실제 AI-Hub #71855 멀티모달 필드 병합 예시</span>
            <div style="display:flex;gap:10px;align-items:center;">
              <img src="{img_slide_3d}" class="thumb-img" style="width:128px;height:86px;" alt="모형시계 교과 삽화/교구 예시" />
              <div class="ex-box" style="flex:1;font-size:11.4px;">
                <div><strong>성취기준:</strong> <code>[2수03-01]</code> 시계를 보고 몇 시 몇 분 읽기</div>
                <div><strong>본문:</strong> 긴바늘 큰 눈금 1칸 = 작은 눈금 5칸(5분)</div>
                <div><strong>이미지 캡션:</strong> <em>“12와 1 사이 5개 눈금이 분할된 아날로그 시계 삽화”</em></div>
                <div><strong>QA 쌍:</strong> Q. 12→4 이동 시 몇 분? A. 5씩 뛰어 세어 20분</div>
              </div>
            </div>
            <div style="text-align:center;font-family:var(--font-mono);font-size:12px;font-weight:800;color:var(--rose-deep);">
              ▼ Multimodal Flattening + Metadata Prefix (343 chars) ▼
            </div>
            <div class="ex-box dark" style="font-size:11px;">
              [수학 | AI-Hub 71855 | 시계 보기와 규칙 찾기 | 2학년 | 구체적 조작기 | Enactive-Iconic]<br/>
              [2수03-01] 모형시계의 긴바늘이 큰 눈금 1칸 움직일 때 5분이 지나간다. 아날로그 모형시계 그림에서 12와 1 사이가 5개의 작은 눈금으로 분할되어... Q: 긴바늘이 12→4 움직이면? A: 20분
            </div>
          </div>

          <!-- Right: Concrete Hard Negative Contrastive Triplet Example -->
          <div class="card indigo" style="gap:8px;">
            <span class="card-kicker indigo">2. Task Prefix + Hard Negative 대조학습 실제 쌍</span>
            <div class="ex-box" style="font-size:11.8px;">
              <div class="ex-head indigo">Query (비대칭 Task Prefix 적용)</div>
              <code>task: search result | query:</code> “2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류 지도법”
            </div>
            <div class="ex-box ok" style="font-size:11.8px;">
              <div class="ex-head ok">Positive (+) · 정확히 일치하는 오개념 문서</div>
              <code>title: none | text:</code> <strong>[guide-clock-misconception-01]</strong> 짧은바늘이 3 근처여도 아직 3을 지나지 않았으므로 2시 영역임을 시침 궤적으로 확인…
            </div>
            <div class="ex-box warn" style="font-size:11.8px;">
              <div class="ex-head warn">Hard Negative (-) · 같은 단원의 다른 오개념 (의도적 난제)</div>
              <code>title: none | text:</code> <strong>[guide-clock-misconception-02]</strong> 긴바늘이 숫자 4를 가리킬 때 ‘2시 4분’으로 읽는 분 눈금 혼동 오류…
            </div>
          </div>
        </div>

        <div class="formula-box">
          <div><span class="hl">Hybrid + Subject Gate</span> : S(q, d) = 0.75 · cos(E_LoRA(q), E_LoRA(d)) + 0.25 · TFIDF_char(2..4)(q, d),  d.subject ∈ {{resolved_subject, "공통"}}</div>
          <div><span class="hl3">InfoNCE Contrastive</span>  : L = -log [ exp(sim(q, d⁺) / τ) / ( exp(sim(q, d⁺) / τ) + Σ exp(sim(q, d⁻_hard) / τ) ) ],  τ = 0.05</div>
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
          <img src="{fig2}" alt="Retriever LoRA 전후 정량 비교 차트" style="max-height:340px;" />
        </div>
        <div class="grid-3">
          <div class="card indigo" style="padding:12px 15px;">
            <span class="card-kicker indigo">① 순위 정확도 대폭 상승</span>
            <p><strong>MRR 0.681 → 0.938 (+25.6%p)</strong>, <strong>nDCG@5 0.727 → 0.954 (+22.7%p)</strong>, <strong>Recall@5 0.875 → 1.000</strong>.</p>
            <div class="ex-box" style="font-size:11.5px;"><strong>의미:</strong> 8개 평가 질의 전원이 Top-5 안에 적중, 대부분 1순위 반환</div>
          </div>
          <div class="card rose" style="padding:12px 15px;">
            <span class="card-kicker">② 경량 LoRA 고속 수렴</span>
            <p>전체 746.5M 중 <strong>0.28%(2.09M)</strong>만 학습해 10 Epoch 만에 InfoNCE Loss <strong>3.695 → 0.510 (-86.2%)</strong> 수렴.</p>
            <div class="ex-box" style="font-size:11.5px;"><strong>대상 레이어:</strong> text-backbone 96개 <code>q/k/v/o_proj</code> (8.0MB 어댑터)</div>
          </div>
          <div class="card emerald" style="padding:12px 15px;">
            <span class="card-kicker emerald">③ 정례·오개념 분리 마진 4.10×</span>
            <p>Hard-Negative 유사도를 <strong>0.701 → 0.166</strong>으로 억제해 분리 마진 Δ가 <strong>0.076 → 0.310</strong>으로 4.1배 확대.</p>
            <div class="ex-box ok" style="font-size:11.5px;"><strong>효과:</strong> 같은 단원의 비슷한 오개념 문서와 정답 문서를 확실히 구분</div>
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
          <div style="display:flex;flex-direction:column;gap:11px;justify-content:center;">
            {qual_cards_html}
            <div class="card indigo" style="padding:11px 14px;">
              <p style="font-size:12.8px;color:var(--ink);">
                <strong>결론:</strong> LoRA 전에는 유사 키워드의 일반 교육론·성취기준이 1순위로 오검색되었으나, Hard-Negative LoRA 후 <strong>질의 의도에 정확히 부합하는 발달 원리 및 오개념 교정 문서가 Rank #1로 적중</strong>했습니다.
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 10: EXPERIMENT 3 - QWEN3-4B CRITIC METRIC DESIGN, EXAMPLE JSON & LOSS -->
    <section class="slide" data-title="9. 실험 ③: Qwen3-4B Critic 메트릭 설계 및 학습 검증">
      <div class="slide-top"><span class="slide-idx">10 / 13</span></div>
      <h2 class="s-title">Qwen3-4B MLX LoRA Critic: 메트릭 설계 · 실제 채점 예시 · Loss 수렴</h2>
      <p class="s-sub">4축 루브릭 메트릭을 설계해 MLX LoRA로 학습하고, 실제 결함 초안이 교정·통과되는 과정을 검증했습니다.</p>
      <div class="content">
        <div class="formula-box" style="font-size:12.2px;padding:9px 14px;">
          <div><span class="hl2">4-Axis Metric (1~5점)</span>: <span class="hl">S₁ 성취기준 정합성</span> · <span class="hl">S₂ 발달단계 적합성</span> · <span class="hl">S₃ 표상 전개(EIS)</span> · <span class="hl">S₄ 수업 구성 완결성</span>  |  <span class="hl3">PASS: (ΣSᵢ)/4 ≥ 4.0</span></div>
        </div>
        <div class="fig-frame">
          <img src="{fig4}" alt="Qwen3-4B MLX LoRA Loss 수렴 및 3-Way 품질 비교" style="max-height:295px;" />
        </div>
        <div class="grid-2">
          <div class="card rose" style="padding:11px 14px;gap:6px;">
            <span class="card-kicker">실제 Critic 채점 예시 · 결함 초안 (Zero-shot, FAIL)</span>
            <div class="ex-box dark" style="font-size:11px;">
              {{"scores": {{"S1": 3, "S2": 1, "S3": 1, "S4": 2}}, "overall": 1.75, "passed": false,<br/>
              &nbsp;"feedback": ["추상 공식 암기 대신 구체 조작·시각 스캐폴딩을 우선 배치하세요."]}}
            </div>
          </div>
          <div class="card emerald" style="padding:11px 14px;gap:6px;">
            <span class="card-kicker emerald">실제 Critic 채점 예시 · 하네스 교정본 (PASS · Val Loss -64.5%)</span>
            <div class="ex-box dark" style="font-size:11px;">
              {{"scores": {{"S1": 5, "S2": 5, "S3": 5, "S4": 5}}, "overall": 5.0, "passed": true,<br/>
              &nbsp;"feedback": ["성취기준·구체적 조작기·수업 구성 완결성 기준을 모두 충족함."]}}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 11: E2E DEMO VIDEO WITH REAL DELIVERABLE PREVIEWS -->
    <section class="slide" data-title="10. E2E 실행 동영상 시연">
      <div class="slide-top"><span class="slide-idx">11 / 13</span></div>
      <h2 class="s-title">EVA-Magi 전 교과 E2E 실행 시연 동영상</h2>
      <p class="s-sub">자연어 입력부터 최종 HOP HWP 수업안과 인터랙티브 수업발표자료 생성까지의 전체 실행 화면입니다.</p>
      <div class="content">
        <div class="grid-12">
          <div class="video-shell" id="video-dropzone">
            <video id="demo-video" controls playsinline>
              <source src="demo.mp4" type="video/mp4" />
            </video>
            <div class="video-placeholder" id="video-placeholder">
              <div style="font-size:42px;">🎬</div>
              <div style="font-size:18px;font-weight:800;">E2E 시연 영상 슬롯 (<code>docs/demo.mp4</code>)</div>
              <p style="font-size:13px;color:#CBD5E1;max-width:460px;line-height:1.55;">
                녹화한 영상을 <code>docs/demo.mp4</code>로 저장하면 자동 로드됩니다.<br/>
                또는 아래 버튼으로 로컬 영상 파일을 선택하거나 드래그&amp;드롭해 바로 재생하세요.
              </p>
              <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
                <button class="video-btn" type="button" onclick="document.getElementById('video-picker').click()">📁 녹화 영상 불러오기</button>
                <a class="video-btn secondary" href="http://127.0.0.1:7860" target="_blank" style="text-decoration:none;display:inline-flex;align-items:center;">라이브 시스템 열기 (:7860)</a>
              </div>
              <input type="file" id="video-picker" accept="video/*" style="display:none" onchange="loadLocalVideo(this.files[0])" />
            </div>
          </div>

          <div style="display:flex;flex-direction:column;gap:12px;">
            <div class="card" style="padding:14px 16px;">
              <span class="card-kicker">60초 E2E 시연 흐름</span>
              <ul style="font-size:13px;">
                <li><strong>1단계 [자연어 입력]:</strong> “초3 도덕 생명이 소중한 까닭” 또는 “초2 수학 시계 보기” 자유 입력 → 교육과정 자동 매칭</li>
                <li><strong>2단계 [멀티 에이전트]:</strong> M6 <code>EmbeddingGemma-2</code> 검색 → <code>DeepSeek 4.1</code> 생성 → <code>Qwen3-4B</code> 5.0 PASS</li>
                <li><strong>3단계 [산출물 확인]:</strong> 인터랙티브 발표자료 직접 조작 &amp; HOP 양식 수업안 출력</li>
              </ul>
            </div>
            <div class="grid-2" style="gap:10px;">
              <div class="thumb-card" style="flex-direction:column;align-items:stretch;gap:6px;">
                <img src="{img_slide_3d}" class="thumb-img" style="width:100%;height:112px;" alt="생성 발표자료 실물" />
                <div style="font-size:11.5px;font-weight:800;text-align:center;">실제 생성 수업발표자료</div>
              </div>
              <div class="thumb-card" style="flex-direction:column;align-items:stretch;gap:6px;">
                <img src="{img_hwp_body}" class="thumb-img" style="width:100%;height:112px;object-position:top;" alt="생성 HWP 수업안 실물" />
                <div style="font-size:11.5px;font-weight:800;text-align:center;">실제 생성 HWP 양식 수업안</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 12: LIMITATIONS & IMPACT WITH CONCRETE EXAMPLES -->
    <section class="slide" data-title="11. 보완할 점 및 기대효과">
      <div class="slide-top"><span class="slide-idx">12 / 13</span></div>
      <h2 class="s-title">보완할 점 및 기대효과</h2>
      <p class="s-sub">현 시점의 구체적 보완 과제와 교육 현장 도입 시 예상되는 실질적 변화입니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose">
            <span class="card-kicker">보완할 점</span>
            <h3>구체적 후속 고도화 과제</h3>
            <ul>
              <li><strong>대용량 전 교과 원천 확장:</strong> 현재 261개 균형 코퍼스에서 <code>AIHUB_APIKEY</code> 기반 <strong>AI-Hub #71855 원천 풀셋(87만건)</strong>과 국어·과학·영어 전 학년 국정 교과서·지도서 PDF 추가 적재.</li>
              <li><strong>현직 교사 평가 기반 Critic 확장:</strong> 현재 12개 정제 루브릭 쌍으로 학습된 MLX Critic을 현직 교사 검수 200+쌍(다교과 세안/약안)으로 확장해 세부 피드백 정밀도 고도화.</li>
              <li><strong>HOP 기반 커스텀 서식 자동 인식:</strong> 학교별 HWP 템플릿(글꼴·표 여백·결재란)을 자동 파싱해 직접 <code>.hwp/.hwpx</code> 바이너리로 내보내는 기능 고도화.</li>
            </ul>
          </div>
          <div class="card emerald">
            <span class="card-kicker emerald">기대효과</span>
            <h3>교육 현장 및 기술적 파급 효과</h3>
            <ul>
              <li><strong>교사 수업 준비 시간 혁신:</strong> 기존 2~3시간 걸리던 교육과정 검토·수업안 문서 작성·인터랙티브 슬라이드 제작을 <strong>단일 자연어 입력(~20초)</strong>으로 단축.</li>
              <li><strong>수업 설계 신뢰도·일관성 확보:</strong> 2022 성취기준·교육론 RAG 근거와 4축 메트릭 하네싱을 통해 환각을 억제하고 학습자 발달단계에 맞는 수업 품질 보장.</li>
              <li><strong>개인정보 안전한 온프레미스 AI:</strong> 외부 대형 GPU 서버 없이 학교 내 Apple Silicon 로컬 머신과 경량 LoRA(8MB/28MB)만으로 운영 가능한 지속 가능 에듀테크 모델 실증.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 13: REFERENCES (AI / ML ONLY WITH APPLIED ROLE) -->
    <section class="slide" data-title="12. 참고문헌 (AI/ML)">
      <div class="slide-top"><span class="slide-idx">13 / 13</span></div>
      <h2 class="s-title">참고문헌 (AI · Machine Learning Literature)</h2>
      <p class="s-sub">EVA-Magi의 각 ML/LLM 모듈 설계에 직접 적용된 핵심 AI·기계학습 문헌입니다.</p>
      <div class="content">
        <ul class="ref-list">
          <li><span><strong>[1] Lewis et al. (2020).</strong> <em>Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.</em> NeurIPS 2020.</span><span class="ref-use">근거 기반 RAG 파이프라인</span></li>
          <li><span><strong>[2] Karpukhin et al. (2020).</strong> <em>Dense Passage Retrieval for Open-Domain Question Answering.</em> EMNLP 2020.</span><span class="ref-use">Bi-Encoder Dense 검색</span></li>
          <li><span><strong>[3] Oord, Li, &amp; Vinyals (2018).</strong> <em>Representation Learning with Contrastive Predictive Coding (InfoNCE).</em> arXiv:1807.03748.</span><span class="ref-use">Retriever 대조학습 손실함수</span></li>
          <li><span><strong>[4] Xiong et al. (2021).</strong> <em>Approximate Nearest Neighbor Negative Contrastive Learning (ANCE).</em> ICLR 2021.</span><span class="ref-use">동일 단원 Hard Negative Mining</span></li>
          <li><span><strong>[5] Hu et al. (2022).</strong> <em>LoRA: Low-Rank Adaptation of Large Language Models.</em> ICLR 2022.</span><span class="ref-use">EmbeddingGemma-2 0.28% LoRA</span></li>
          <li><span><strong>[6] Dettmers et al. (2023).</strong> <em>QLoRA: Efficient Finetuning of Quantized LLMs.</em> NeurIPS 2023.</span><span class="ref-use">Qwen3-4B 4-bit 경량 파인튜닝</span></li>
          <li><span><strong>[7] Madaan et al. (2023).</strong> <em>Self-Refine: Iterative Refinement with Self-Feedback.</em> NeurIPS 2023.</span><span class="ref-use">Critic 기반 반복 교정 하네스</span></li>
          <li><span><strong>[8] Qwen Team, DeepSeek-AI, &amp; Google DeepMind (2025).</strong> <em>Qwen3 / DeepSeek / EmbeddingGemma &amp; Apple MLX Framework.</em></span><span class="ref-use">로컬 M6 · OpenCode Go 백본</span></li>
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

    // ── Manim / KGW Paper-Style Architecture Focus Controller (Slide 4) ──
    function setArchFocus(mode, btn) {{
      document.querySelectorAll(".b1b-btn").forEach((b) => b.classList.remove("active"));
      if (btn) btn.classList.add("active");
      document.querySelectorAll("#arch-svg .m-group").forEach((g) => {{
        const grp = g.getAttribute("data-group");
        g.classList.toggle("dim", mode !== "all" && grp !== mode);
      }});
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
    window.addEventListener("DOMContentLoaded", () => {{ scaleDeck(); renderSlide(); }});
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(doc_html, encoding="utf-8")
    print(f"Built EVA-Magi visual-example deck: {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")
    return OUT_HTML


if __name__ == "__main__":
    build_presentation()
