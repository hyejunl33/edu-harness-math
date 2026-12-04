"""Render a SlideDeckSchema into a 1440x900 pastel HTML presentation with 3D/2D p5.js."""

from __future__ import annotations

import html
import json
from pathlib import Path

from edu_harness.schemas.slide_deck import Slide, SlideDeckSchema

_STATIC_DIR = Path(__file__).parent / "static"

# Inline SVG pastel organic blobs matching reference classroom presentation aesthetic
_PASTEL_BG_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 900' preserveAspectRatio='none'>
  <rect width='1440' height='900' fill='#fdf2f0'/>
  <path d='M-40,120 C40,-20 220,-10 260,110 C290,190 190,260 110,250 C20,240 -80,210 -40,120 Z' fill='#fde047' opacity='0.55'/>
  <path d='M1220,-20 C1380,-40 1480,80 1450,210 C1420,300 1280,260 1220,180 C1170,110 1140,10 1220,-20 Z' fill='#fecdd3' opacity='0.65'/>
  <path d='M1280,680 C1390,620 1490,720 1470,860 L1200,920 C1180,810 1200,720 1280,680 Z' fill='#bbf7d0' opacity='0.58'/>
  <path d='M-50,740 C60,690 210,750 250,910 L-50,910 Z' fill='#bae6fd' opacity='0.58'/>
  <circle cx='1350' cy='115' r='36' fill='#fedf7b' opacity='0.7'/>
  <rect x='70' y='88' width='1300' height='740' rx='36' fill='#ffffff' opacity='0.78'/>
</svg>"""


def _load_widgets_js() -> str:
    return (_STATIC_DIR / "widgets.js").read_text(encoding="utf-8")


def _render_slide_body(slide: Slide, deck: SlideDeckSchema, idx: int) -> str:
    esc = html.escape
    if slide.slide_kind == "cover":
        stds = "".join(f"<li>{esc(b)}</li>" for b in slide.bullet_points)
        return f"""
        <div class="grid-2" style="align-items:stretch;">
          <div class="pastel-card card-yellow">
            <span class="tag tag-yellow">수업 설계 개요</span>
            <h3 class="card-h3">{esc(deck.unit)}</h3>
            <ul class="clean-list">
              <li><strong>배움 주제:</strong> {esc(deck.topic)}</li>
              <li><strong>차시:</strong> {esc(deck.lesson_number)}차시</li>
              <li><strong>대상:</strong> 초등학교 {deck.grade}학년</li>
              <li><strong>교과:</strong> {esc(deck.subject)} (2022 개정 교육과정 RAG 기반)</li>
            </ul>
            <div class="inner-callout">
              <strong>단원의 핵심 아이디어</strong>
              <p>{esc(deck.core_idea)}</p>
            </div>
          </div>
          <div class="pastel-card card-cyan">
            <span class="tag tag-cyan">교육과정 성취기준 & 교육론 근거</span>
            <ul class="clean-list">{stds}</ul>
            <div class="inner-callout dashed">
              <strong>💡 집중 교정 오개념 & 수업자 의도</strong>
              <p>{esc(slide.teaching_tip or slide.teacher_script)}</p>
            </div>
          </div>
        </div>"""

    if slide.slide_kind == "objectives":
        objs = "".join(
            f"<div class='pastel-card card-yellow' style='padding:16px 22px;'><p class='obj-text'>{esc(b)}</p></div>"
            for b in slide.bullet_points
        )
        colors = ["card-cyan", "card-yellow", "card-teal"]
        steps = "".join(
            f"<div class='pastel-card {colors[i % 3]} step-row'><span class='step-num'>{i + 1}</span><span>{esc(act)}</span></div>"
            for i, act in enumerate(slide.expected_responses)
        )
        return f"""
        <div class="grid-2" style="align-items:start;">
          <div style="display:flex;flex-direction:column;gap:12px;">
            <span class="tag tag-yellow">배움 목표</span>
            {objs}
          </div>
          <div style="display:flex;flex-direction:column;gap:12px;">
            <span class="tag tag-teal">오늘 배울 순서</span>
            {steps}
          </div>
        </div>"""

    if slide.slide_kind == "summary":
        cards = "".join(
            f"<div class='pastel-card {cls}'><span class='tag {tcls}'>판서 {i + 1}영역</span><p class='summary-p'>{esc(b)}</p></div>"
            for i, (b, cls, tcls) in enumerate(
                zip(
                    slide.bullet_points,
                    ["card-cyan", "card-yellow", "card-teal"],
                    ["tag-cyan", "tag-yellow", "tag-teal"],
                )
            )
        )
        resps = "".join(f"<li>{esc(r)}</li>" for r in slide.expected_responses)
        return f"""
        <div class="grid-3">{cards}</div>
        <div class="grid-2" style="margin-top:16px;">
          <div class="pastel-card card-pink">
            <span class="tag tag-pink">💬 생활 연결 성찰 질문</span>
            <p class="prompt-big">{esc(slide.teacher_script)}</p>
            <ul class="clean-list">{resps}</ul>
          </div>
          <div class="pastel-card card-purple">
            <span class="tag tag-purple">📅 다음 차시 예고</span>
            <p class="prompt-big">{esc(slide.teaching_tip)}</p>
          </div>
        </div>"""

    # Opener & Activity slides: 2-column layout with Teacher Inquiry/Responses on left + live p5.js 3D/2D on right
    extra_prompts = "".join(f"<li>◦ {esc(b)}</li>" for b in slide.bullet_points)
    resps = "".join(f"<li>- {esc(r)}</li>" for r in slide.expected_responses)
    widget_id = f"widget-host-{idx}"
    return f"""
    <div class="grid-activity">
      <div class="left-col">
        <div class="pastel-card card-yellow">
          <span class="tag tag-yellow">💬 교사 핵심 발문</span>
          <p class="prompt-big">{esc(slide.teacher_script)}</p>
          <ul class="clean-list">{extra_prompts}</ul>
        </div>
        <div class="pastel-card card-cyan">
          <span class="tag tag-cyan">👧👦 예상 학생 반응</span>
          <ul class="clean-list">{resps}</ul>
        </div>
        <div class="pastel-card card-pink" style="padding:12px 18px;">
          <span class="tag tag-pink">※ 지도 유의점</span>
          <p style="font-size:16px;margin-top:6px;line-height:1.45;">{esc(slide.teaching_tip)}</p>
        </div>
      </div>
      <div class="widget-stage pastel-card">
        <div id="{widget_id}"></div>
        <div id="{widget_id}-status" class="status-row"></div>
        <div id="{widget_id}-controls"></div>
      </div>
    </div>"""


def render_slide_deck_html(deck: SlideDeckSchema) -> str:
    """Build a self-contained 1440x900 pastel HTML presentation with 3D/2D p5.js."""
    esc = html.escape
    deck_json = json.dumps(deck.model_dump(mode="json"), ensure_ascii=False, indent=2).replace("</", "<\\/")
    widgets_js = _load_widgets_js()
    bg_svg_encoded = _PASTEL_BG_SVG.replace("#", "%23").replace("\n", "")

    slides_html = []
    for idx, slide in enumerate(deck.slides):
        active_cls = " active" if idx == 0 else ""
        slides_html.append(
            f"""
    <section class="slide{active_cls}" id="slide-{idx + 1}" data-title="{esc(slide.title)}">
      <div class="slide-header">
        <div class="header-badge">{esc(slide.badge or slide.phase)}</div>
        <h2 class="slide-title">{esc(slide.title)}</h2>
        <p class="slide-subtitle">{esc(slide.subtitle)}</p>
      </div>
      <div class="slide-content">
        {_render_slide_body(slide, deck, idx)}
      </div>
    </section>"""
        )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(deck.deck_title)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Gowun+Dodum&family=Jua&family=Noto+Sans+KR:wght@400;500;600;700&display=swap" rel="stylesheet">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.9.4/p5.min.js"></script>
  <style>
    :root {{
      --bg-cream: #fdf2f0;
      --pastel-yellow: #fff3c4;
      --pastel-yellow-deep: #fedf7b;
      --pastel-pink: #ffe4e6;
      --pastel-cyan: #e0f2fe;
      --pastel-teal: #ccfbf1;
      --pastel-purple: #f3e8ff;
      --text-main: #0f172a;
      --text-sub: #334155;
      --font-title: 'Jua', 'Noto Sans KR', sans-serif;
      --font-sub: 'Gowun Dodum', 'Noto Sans KR', sans-serif;
      --font-body: 'Noto Sans KR', sans-serif;
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      background: #0f172a; color: var(--text-main); font-family: var(--font-body);
      overflow: hidden; width: 100vw; height: 100vh; display: flex;
      align-items: center; justify-content: center; word-break: keep-all;
    }}
    #presentation-viewport {{
      width: 1440px; height: 900px; flex-shrink: 0; position: relative;
      background: var(--bg-cream); overflow: hidden; transform-origin: center center;
      box-shadow: 0 25px 60px -15px rgba(0, 0, 0, 0.6);
    }}
    #progress-bar {{
      position: absolute; top: 0; left: 0; height: 6px; background: #2563eb;
      transition: width 0.25s ease; z-index: 40;
    }}
    .slide {{
      position: absolute; inset: 0; display: none; flex-direction: column;
      padding: 34px 96px 86px 96px;
      background-image: url("data:image/svg+xml,{bg_svg_encoded}");
      background-size: 100% 100%;
    }}
    .slide.active {{ display: flex; }}
    .slide-header {{ text-align: center; margin-bottom: 14px; flex-shrink: 0; }}
    .header-badge {{
      display: inline-block; background: var(--pastel-yellow-deep); color: #3d3000;
      font-family: var(--font-sub); font-size: 22px; font-weight: 700;
      padding: 5px 26px; border-radius: 30px; margin-bottom: 6px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }}
    .slide-title {{ font-family: var(--font-title); font-size: 42px; line-height: 1.22; }}
    .slide-subtitle {{ font-family: var(--font-sub); font-size: 21px; color: var(--text-sub); margin-top: 4px; }}
    .slide-content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; overflow: hidden; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }}
    .grid-activity {{ display: grid; grid-template-columns: 1.02fr 0.98fr; gap: 24px; align-items: stretch; }}
    .left-col {{ display: flex; flex-direction: column; gap: 12px; justify-content: center; }}
    .pastel-card {{
      background: #ffffff; border: 2.5px solid #cbd5e1; border-radius: 22px;
      padding: 18px 22px; box-shadow: 0 8px 20px rgba(15, 23, 42, 0.05);
    }}
    .card-yellow {{ border-color: #fcd34d; background: #fffbeb; }}
    .card-cyan {{ border-color: #7dd3fc; background: #f0f9ff; }}
    .card-pink {{ border-color: #fda4af; background: #fff1f2; }}
    .card-teal {{ border-color: #5eead4; background: #f0fdfa; }}
    .card-purple {{ border-color: #d8b4fe; background: #faf5ff; }}
    .tag {{
      display: inline-block; font-size: 16px; font-weight: 700; padding: 4px 14px;
      border-radius: 999px; margin-bottom: 8px;
    }}
    .tag-yellow {{ background: #fef08a; color: #713f12; }}
    .tag-cyan {{ background: #bae6fd; color: #0c4a6e; }}
    .tag-pink {{ background: #fecdd3; color: #881337; }}
    .tag-teal {{ background: #99f6e4; color: #134e4a; }}
    .tag-purple {{ background: #e9d5ff; color: #581c87; }}
    .card-h3 {{ font-family: var(--font-title); font-size: 30px; margin-bottom: 10px; }}
    .clean-list {{ list-style: none; font-size: 18px; line-height: 1.65; color: #1e293b; }}
    .clean-list li {{ margin-bottom: 4px; }}
    .inner-callout {{
      margin-top: 14px; padding: 14px 16px; background: #ffffff;
      border: 2px solid #fbbf24; border-radius: 14px; font-size: 17px; line-height: 1.55;
    }}
    .inner-callout.dashed {{ border-style: dashed; border-color: #38bdf8; }}
    .prompt-big {{ font-size: 20px; font-weight: 700; line-height: 1.5; color: #0f172a; margin-bottom: 6px; }}
    .obj-text {{ font-size: 20px; font-weight: 600; line-height: 1.5; }}
    .summary-p {{ font-size: 19px; font-weight: 600; line-height: 1.5; }}
    .step-row {{ display: flex; align-items: center; gap: 16px; font-family: var(--font-title); font-size: 24px; padding: 16px 20px; }}
    .step-num {{
      width: 42px; height: 42px; border-radius: 50%; background: #0284c7; color: #fff;
      display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    }}
    .widget-stage {{
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      gap: 10px; background: #ffffff; border-color: #93c5fd;
    }}
    .widget-btn-row {{ display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-top: 4px; }}
    .w-btn {{
      padding: 7px 12px; border-radius: 10px; border: 1px solid #cbd5e1;
      background: #f1f5f9; color: #0f172a; font-weight: 700; font-size: 14px; cursor: pointer;
    }}
    .w-btn:hover {{ background: #e2e8f0; }}
    .w-btn.primary {{ background: #2563eb; color: #fff; border-color: #2563eb; }}
    .w-btn.secondary {{ background: #eff6ff; color: #1e40af; border-color: #bfdbfe; }}
    .status-row {{ display: flex; align-items: center; gap: 10px; min-height: 28px; flex-wrap: wrap; justify-content: center; }}
    .digital-pill {{
      display: inline-block; padding: 5px 14px; border-radius: 999px;
      background: #0f172a; color: #38bdf8; font-weight: 700; font-size: 15px;
    }}
    .feedback-msg {{ font-weight: 700; font-size: 15px; }}
    .nav-pill {{
      position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%);
      display: flex; align-items: center; gap: 12px; background: #fffbeb;
      border: 2px solid #fbbf24; border-radius: 999px; padding: 6px 18px;
      box-shadow: 0 6px 20px rgba(0,0,0,0.12); z-index: 30;
    }}
    .nav-pill button {{
      padding: 6px 14px; border-radius: 999px; border: 1px solid #cbd5e1;
      background: #ffffff; font-weight: 700; cursor: pointer; font-size: 15px;
    }}
    .nav-pill button:hover {{ background: #f1f5f9; }}
    #overview-modal {{
      position: absolute; inset: 0; background: rgba(15,23,42,0.72);
      display: none; align-items: center; justify-content: center; z-index: 50;
    }}
    #overview-modal.open {{ display: flex; }}
    .overview-box {{
      background: #ffffff; border-radius: 24px; padding: 28px; width: 1080px; max-height: 760px; overflow-y: auto;
    }}
    .overview-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 16px; }}
    .thumb-card {{
      border: 2px solid #cbd5e1; border-radius: 14px; padding: 14px; cursor: pointer; background: #f8fafc;
    }}
    .thumb-card.active-thumb {{ border-color: #2563eb; background: #eff6ff; }}
  </style>
</head>
<body>
  <div id="presentation-viewport">
    <div id="progress-bar" style="width:0%"></div>
    {"".join(slides_html)}

    <nav class="nav-pill">
      <button type="button" id="prev-slide">◀ 이전</button>
      <strong id="slide-counter">1 / {len(deck.slides)}</strong>
      <button type="button" id="next-slide">다음 ▶</button>
      <span style="color:#cbd5e1;">|</span>
      <button type="button" onclick="toggleOverview()">📋 목차</button>
      <button type="button" onclick="toggleFullScreen()">⛶ 전체화면</button>
    </nav>

    <div id="overview-modal" onclick="if(event.target===this) toggleOverview()">
      <div class="overview-box">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <h3>슬라이드 전체 목차</h3>
          <button type="button" class="w-btn" onclick="toggleOverview()">닫기</button>
        </div>
        <div class="overview-grid" id="overview-grid"></div>
      </div>
    </div>
  </div>

  <script>
{widgets_js}
    const DECK_DATA = {deck_json};
    let currentIndex = 0;
    let activeSketch = null;

    function autoScaleViewport() {{
      const vp = document.getElementById("presentation-viewport");
      if (!vp) return;
      const scale = Math.min(window.innerWidth / 1440, window.innerHeight / 900);
      vp.style.transform = `scale(${{scale}})`;
    }}

    function updateSlide() {{
      const slideEls = document.querySelectorAll(".slide");
      slideEls.forEach((el, idx) => el.classList.toggle("active", idx === currentIndex));
      document.getElementById("slide-counter").textContent = `${{currentIndex + 1}} / ${{slideEls.length}}`;
      document.getElementById("progress-bar").style.width = `${{((currentIndex + 1) / slideEls.length) * 100}}%`;

      if (activeSketch) {{
        activeSketch.remove();
        activeSketch = null;
      }}
      const sData = DECK_DATA.slides[currentIndex];
      if (sData && sData.p5_widget) {{
        const hostId = `widget-host-${{currentIndex}}`;
        const host = document.getElementById(hostId);
        const status = document.getElementById(`${{hostId}}-status`);
        if (host) host.innerHTML = "";
        if (status) {{
          const isClock = sData.p5_widget.widget_type === "clock" || sData.p5_widget.widget_type === "clock3d";
          status.innerHTML = isClock
            ? '<span data-digital class="digital-pill"></span><span data-feedback class="feedback-msg"></span>'
            : '<span data-feedback class="feedback-msg"></span>';
        }}
        activeSketch = window.mountWidgetForSlide(hostId, sData.p5_widget);
      }}
      initOverview();
    }}

    function initOverview() {{
      const grid = document.getElementById("overview-grid");
      grid.innerHTML = "";
      DECK_DATA.slides.forEach((s, idx) => {{
        const card = document.createElement("div");
        card.className = "thumb-card" + (idx === currentIndex ? " active-thumb" : "");
        card.innerHTML = `<div style="font-size:12px;color:#64748b;font-weight:700;">SLIDE ${{idx + 1}} · ${{s.badge || s.phase}}</div><div style="font-weight:700;margin-top:4px;">${{s.title}}</div>`;
        card.onclick = () => {{ currentIndex = idx; updateSlide(); toggleOverview(); }};
        grid.appendChild(card);
      }});
    }}

    function toggleOverview() {{ document.getElementById("overview-modal").classList.toggle("open"); }}
    function toggleFullScreen() {{
      if (!document.fullscreenElement) document.documentElement.requestFullscreen().catch(() => {{}});
      else document.exitFullscreen();
    }}

    document.getElementById("prev-slide").onclick = () => {{ if (currentIndex > 0) {{ currentIndex--; updateSlide(); }} }};
    document.getElementById("next-slide").onclick = () => {{ if (currentIndex < DECK_DATA.slides.length - 1) {{ currentIndex++; updateSlide(); }} }};
    window.addEventListener("keydown", (e) => {{
      if (e.key === "ArrowRight" || e.key === " ") {{ e.preventDefault(); if (currentIndex < DECK_DATA.slides.length - 1) {{ currentIndex++; updateSlide(); }} }}
      else if (e.key === "ArrowLeft") {{ e.preventDefault(); if (currentIndex > 0) {{ currentIndex--; updateSlide(); }} }}
    }});
    window.addEventListener("resize", autoScaleViewport);
    window.addEventListener("DOMContentLoaded", () => {{ autoScaleViewport(); updateSlide(); }});
  </script>
</body>
</html>"""
