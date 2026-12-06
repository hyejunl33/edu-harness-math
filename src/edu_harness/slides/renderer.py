"""Render SlideDeckSchema into an authentic Korean elementary classroom presentation.

Styled after warm editorial classroom slides (#FAF6EE paper, #2F5D50 forest green, #D9695A coral,
Noto Serif KR + Pretendard): student-facing only (never exposes teacher scripts, expected student
responses, curriculum codes, or RAG citations on classroom slides), with live interactive widgets,
a working 5-minute classroom timer, and clickable self-check emojis.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from edu_harness.schemas.slide_deck import Slide, SlideDeckSchema

_STATIC_DIR = Path(__file__).parent / "static"

_COVER_ART_SVG = """<svg viewBox="0 0 600 600" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <circle cx="380" cy="360" r="210" fill="#E4EFE8"/>
  <circle cx="430" cy="180" r="88" fill="#FBE5BD" opacity="0.82"/>
  <circle cx="215" cy="430" r="64" fill="#F6D5CE" opacity="0.72"/>
  <path d="M290 520 C290 360 355 280 430 205" stroke="#2F5D50" stroke-width="6" stroke-linecap="round"/>
  <path d="M335 375 C270 355 245 305 268 258 C312 275 344 316 335 375 Z" fill="#8FB7A6"/>
  <path d="M372 308 C435 285 480 315 478 368 C425 376 382 350 372 308 Z" fill="#4F7C6C"/>
  <path d="M405 232 C372 175 405 130 458 135 C462 182 442 218 405 232 Z" fill="#D9695A" opacity="0.88"/>
  <circle cx="315" cy="215" r="14" fill="#E6B45A"/>
  <circle cx="495" cy="260" r="10" fill="#D9695A" opacity="0.7"/>
  <circle cx="240" cy="340" r="9" fill="#2F5D50" opacity="0.35"/>
</svg>"""


def _load_widgets_js() -> str:
    return (_STATIC_DIR / "widgets.js").read_text(encoding="utf-8")


def _render_topline(deck: SlideDeckSchema, right_text: str) -> str:
    esc = html.escape
    return f"""
      <div class="topline">
        <span class="unit">{esc(deck.subject)} · {esc(deck.unit)}</span>
        <span class="rule"></span>
        <span>{esc(right_text)}</span>
      </div>"""


def _render_footer(deck: SlideDeckSchema, idx: int, total: int) -> str:
    esc = html.escape
    return f"""
      <div class="foot">
        <span>{esc(deck.subject)} · {esc(deck.topic)}</span>
        <span class="pagenum">{idx + 1:02d} / {total:02d}</span>
      </div>"""


def _render_slide_section(slide: Slide, deck: SlideDeckSchema, idx: int, total: int) -> str:
    esc = html.escape
    active_cls = " active" if idx == 0 else ""

    # 1) COVER SLIDE (Warm editorial classroom cover — zero curriculum/RAG/teacher jargon)
    if slide.slide_kind == "cover":
        meta_lines = "".join(f"<div>{esc(b)}</div>" for b in slide.bullet_points)
        return f"""
    <section class="slide cover{active_cls}" id="slide-{idx + 1}" data-title="{esc(slide.title)}">
      <div class="cover-left">
        <div class="cover-kicker">{esc(slide.badge or f"{deck.subject} · {deck.grade}학년")}</div>
        <h1 class="cover-title">
          <span class="unit">{esc(deck.unit)}</span>
          <span class="topic">{esc(deck.topic)}</span>
        </h1>
        <div class="cover-line"></div>
        <div class="cover-meta">
          <div><b>{esc(slide.teacher_script or f"{deck.grade}학년 · {deck.lesson_number}차시")}</b></div>
          {meta_lines}
        </div>
      </div>
      <div class="cover-art">{_COVER_ART_SVG}</div>
      <div class="cover-pagenum">01 / {total:02d}</div>
    </section>"""

    # 2) OPENER SLIDE (Single warm student question + live interactive exploration stage)
    if slide.slide_kind == "opener":
        widget_id = f"widget-host-{idx}"
        q_text = slide.teacher_script or slide.title
        return f"""
    <section class="slide{active_cls}" id="slide-{idx + 1}" data-title="{esc(slide.title)}">
      <div class="content">
        {_render_topline(deck, f"배움주제 · {deck.topic}")}
        <div class="opener-head">
          <h2 class="q-mid">✨ {esc(q_text)}</h2>
          <p class="sub-hint">{esc(slide.subtitle)}</p>
        </div>
        <div class="opener-stage">
          <div class="widget-stage full-stage">
            <div id="{widget_id}"></div>
            <div id="{widget_id}-status" class="status-row"></div>
            <div id="{widget_id}-controls"></div>
          </div>
        </div>
      </div>
      {_render_footer(deck, idx, total)}
    </section>"""

    # 3) OBJECTIVES / LESSON ORDER SLIDE (<배움주제> + 배움순서 1·2·3)
    if slide.slide_kind == "objectives":
        step_items = slide.bullet_points or slide.expected_responses
        steps_html = "".join(
            f"""
            <div class="order-card">
              <span class="order-num">{i + 1}</span>
              <div class="order-body">
                <div class="order-kicker">활동 {i + 1}</div>
                <div class="order-text">{esc(item)}</div>
              </div>
            </div>"""
            for i, item in enumerate(step_items)
        )
        return f"""
    <section class="slide{active_cls}" id="slide-{idx + 1}" data-title="{esc(slide.title)}">
      <div class="content" style="justify-content:space-between;">
        {_render_topline(deck, "배움주제 · 배움순서")}
        <div class="topic-banner">
          <div class="topic-tag">🌱 &lt;배움주제&gt;</div>
          <h2 class="topic-big">{esc(deck.topic)}</h2>
        </div>
        <div class="order-section">
          <div class="order-heading">배움순서</div>
          <div class="order-grid">{steps_html}</div>
        </div>
        <div></div>
      </div>
      {_render_footer(deck, idx, total)}
    </section>"""

    # 4) SUMMARY SLIDE (자기점검 😊🙂🤔 + 💬 생각 나누기 + 🌱 다음 차시 예고)
    if slide.slide_kind == "summary":
        checks = slide.bullet_points[:2] or [
            f"{deck.topic}의 핵심 내용을 친구에게 설명할 수 있나요?",
            "활동에 즐겁게 참여하고 친구의 이야기를 잘 들었나요?",
        ]
        check_rows = "".join(
            f"""
            <div class="check-row">
              <span class="check-num">{i + 1}</span>
              <div class="check-q">{esc(q)}</div>
              <div class="emoji-group" data-check="{i}">
                <button type="button" class="emoji-btn" onclick="pickEmoji(this)" aria-label="매우 잘함">😊</button>
                <button type="button" class="emoji-btn" onclick="pickEmoji(this)" aria-label="잘함">🙂</button>
                <button type="button" class="emoji-btn" onclick="pickEmoji(this)" aria-label="노력">🤔</button>
              </div>
            </div>"""
            for i, q in enumerate(checks)
        )
        return f"""
    <section class="slide{active_cls}" id="slide-{idx + 1}" data-title="{esc(slide.title)}">
      <div class="content">
        {_render_topline(deck, "자기점검 · 배움 정리")}
        <div class="summary-grid">
          <div class="paper-card">
            <div class="card-badge green">자기점검</div>
            <h2 class="card-title">배운 내용을 되돌아보아요</h2>
            <p class="card-desc">스스로 잘 실천했는지 떠올리며 표정을 눌러 보세요.</p>
            <div class="check-list">{check_rows}</div>
          </div>
          <div class="summary-right">
            <div class="paper-card warm">
              <div class="card-badge coral">💬 생각 나누기</div>
              <p class="share-big">{esc(slide.teacher_script or "이 시간 배움을 통해 알게 된 점, 느낀 점을 발표해 봅시다.")}</p>
              <p class="card-desc" style="margin-top:10px;">친구의 발표를 귀 기울여 듣고 따뜻하게 격려해 줍시다.</p>
            </div>
            <div class="paper-card sage">
              <div class="card-badge gold">🌱 다음 차시 예고</div>
              <p class="next-text">{esc(slide.teaching_tip or f"다음 시간에는 '{deck.unit}'의 다음 활동을 함께 탐구해 보아요.")}</p>
            </div>
          </div>
        </div>
      </div>
      {_render_footer(deck, idx, total)}
    </section>"""

    # 5) ACTIVITY SLIDES (활동 안내 1·2 + ⏱ 5분 타이머 + LARGE live interactive stage)
    widget_id = f"widget-host-{idx}"
    guide_steps = slide.bullet_points[:2] or [
        slide.teacher_script or "화면을 직접 조작하며 탐구해 봅시다.",
        "발견한 내용을 짝이나 모둠 친구와 이야기해 봅시다.",
    ]
    step_cards = "".join(
        f"""
        <div class="method-card">
          <span class="method-num">{i + 1}</span>
          <div>
            <div class="method-label">활동 방법 {i + 1}</div>
            <div class="method-txt">{esc(step)}</div>
          </div>
        </div>"""
        for i, step in enumerate(guide_steps)
    )
    peer_note = slide.teaching_tip or "활동지와 화면을 함께 보며 짝이나 모둠 친구와 이야기해 보세요."

    return f"""
    <section class="slide{active_cls}" id="slide-{idx + 1}" data-title="{esc(slide.title)}">
      <div class="content">
        {_render_topline(deck, slide.badge or slide.phase)}
        <div class="act-top">
          <div>
            <h2 class="act-title">{esc(slide.title)}</h2>
            <p class="sub-hint">{esc(slide.subtitle)}</p>
          </div>
          <button type="button" class="timer-pill" id="timer-btn-{idx}" onclick="toggleTimer({idx})">
            ⏱ <span id="timer-val-{idx}">05:00</span> · 시작
          </button>
        </div>
        <div class="act-grid">
          <div class="act-guide">
            {step_cards}
            <div class="peer-note">💡 {esc(peer_note)}</div>
          </div>
          <div class="widget-stage">
            <div id="{widget_id}"></div>
            <div id="{widget_id}-status" class="status-row"></div>
            <div id="{widget_id}-controls"></div>
          </div>
        </div>
      </div>
      {_render_footer(deck, idx, total)}
    </section>"""


def render_slide_deck_html(deck: SlideDeckSchema) -> str:
    """Build a self-contained 1440x900 warm student-facing classroom HTML presentation."""
    esc = html.escape
    deck_json = json.dumps(deck.model_dump(mode="json"), ensure_ascii=False, indent=2).replace("</", "<\\/")
    widgets_js = _load_widgets_js()
    total = len(deck.slides)

    slides_html = [
        _render_slide_section(slide, deck, idx, total)
        for idx, slide in enumerate(deck.slides)
    ]

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(deck.deck_title)}</title>
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;700&display=swap" rel="stylesheet" />
  <script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.9.4/p5.min.js"></script>
  <style>
    :root {{
      --paper: #FAF6EE;
      --white: #FFFDF8;
      --ink: #1F2D28;
      --muted: #5F6F68;
      --green: #2F5D50;
      --green2: #4F7C6C;
      --green-soft: #EAF4EE;
      --coral: #D9695A;
      --coral2: #B94E41;
      --coral-soft: #FDF0ED;
      --gold: #E6B45A;
      --gold-soft: #FDF6E3;
      --line: #DED2BE;
      --serif: 'Noto Serif KR', 'NanumMyeongjo', serif;
      --sans: 'Pretendard', 'Malgun Gothic', -apple-system, sans-serif;
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
      background: #0E1A16; color: var(--ink); font-family: var(--sans);
      overflow: hidden; width: 100vw; height: 100vh;
      display: flex; align-items: center; justify-content: center;
      word-break: keep-all; -webkit-font-smoothing: antialiased;
    }}
    #presentation-viewport {{
      width: 1440px; height: 900px; flex-shrink: 0; position: relative;
      background: var(--paper); overflow: hidden; transform-origin: center center;
      box-shadow: 0 30px 90px rgba(0, 0, 0, 0.52);
    }}
    #progress-bar {{
      position: absolute; top: 0; left: 0; height: 5px;
      background: linear-gradient(90deg, var(--green), var(--coral));
      transition: width 0.25s ease; z-index: 40;
    }}
    .slide {{
      position: absolute; inset: 0; display: none; flex-direction: column;
      background: var(--paper);
    }}
    .slide.active {{ display: flex; }}

    /* Frame */
    .content {{
      position: absolute; inset: 0;
      padding: 44px 72px 74px;
      display: flex; flex-direction: column; gap: 18px;
    }}
    .topline {{
      display: flex; align-items: center; gap: 16px;
      color: var(--muted); font-size: 17px; font-weight: 800; flex-shrink: 0;
    }}
    .topline .rule {{ flex: 1; height: 1.5px; background: var(--line); }}
    .topline .unit {{ color: #8B7E6A; }}
    .foot {{
      position: absolute; left: 72px; right: 72px; bottom: 26px;
      display: flex; align-items: center; justify-content: space-between;
      color: #9A8D79; font-size: 15px; font-weight: 700;
    }}
    .foot .pagenum {{ font-variant-numeric: tabular-nums; }}

    /* Slide 1: Cover */
    .slide.cover {{
      display: none;
      grid-template-columns: 1.12fr 0.88fr;
      background: linear-gradient(135deg, #FBF7EF 0%, #F5EDDF 56%, #EAF5F0 100%);
    }}
    .slide.cover.active {{ display: grid; }}
    .cover-left {{
      padding: 84px 20px 68px 86px;
      display: flex; flex-direction: column; justify-content: center; z-index: 2;
    }}
    .cover-kicker {{
      font-size: 18px; font-weight: 800; letter-spacing: 0.14em; color: var(--coral2);
    }}
    .cover-title {{ margin-top: 24px; font-family: var(--serif); font-weight: 700; }}
    .cover-title .unit {{
      display: block; font-size: 38px; line-height: 1.32; color: var(--green);
    }}
    .cover-title .topic {{
      display: block; margin-top: 18px; font-size: 56px; line-height: 1.16;
      letter-spacing: -0.03em; color: var(--coral);
    }}
    .cover-line {{
      width: 68px; height: 4px; background: var(--gold); margin-top: 30px; border-radius: 999px;
    }}
    .cover-meta {{
      margin-top: 28px; font-size: 18px; line-height: 1.9; color: #5F6F68; font-weight: 600;
    }}
    .cover-meta b {{ color: var(--green); font-weight: 800; }}
    .cover-art {{ position: relative; overflow: hidden; display: flex; align-items: flex-end; justify-content: flex-end; }}
    .cover-art svg {{ width: 610px; height: 610px; margin-right: -12px; margin-bottom: -10px; }}
    .cover-pagenum {{
      position: absolute; left: 86px; bottom: 28px; color: #9A8D79; font-size: 15px; font-weight: 700;
    }}

    /* Slide 2: Opener */
    .opener-head {{ text-align: center; margin-top: 4px; }}
    .q-mid {{
      font-family: var(--serif); font-size: 34px; line-height: 1.38;
      color: var(--green); font-weight: 700;
    }}
    .sub-hint {{ font-size: 18px; color: var(--muted); margin-top: 6px; font-weight: 600; }}
    .opener-stage {{ flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; }}
    .full-stage {{ width: 92%; max-width: 1080px; height: 100%; }}

    /* Slide 3: Objectives / Order */
    .topic-banner {{
      background: var(--white); border: 2px solid var(--line); border-radius: 26px;
      padding: 34px 44px; text-align: center;
      box-shadow: 0 12px 30px rgba(47, 93, 80, 0.08);
    }}
    .topic-tag {{ font-size: 20px; font-weight: 800; color: var(--green2); margin-bottom: 12px; }}
    .topic-big {{
      font-family: var(--serif); font-size: 46px; line-height: 1.28; color: var(--coral); font-weight: 700;
    }}
    .order-section {{ display: flex; flex-direction: column; gap: 16px; }}
    .order-heading {{ font-family: var(--serif); font-size: 26px; font-weight: 700; color: var(--green); }}
    .order-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }}
    .order-card {{
      background: var(--white); border: 2px solid var(--line); border-radius: 22px;
      padding: 24px 24px; display: flex; align-items: flex-start; gap: 16px;
      box-shadow: 0 8px 22px rgba(47, 93, 80, 0.06);
    }}
    .order-num {{
      width: 44px; height: 44px; border-radius: 50%; background: var(--green); color: #fff;
      font-size: 22px; font-weight: 800; display: inline-flex; align-items: center; justify-content: center;
      flex-shrink: 0;
    }}
    .order-kicker {{ font-size: 14.5px; font-weight: 800; color: var(--coral2); margin-bottom: 6px; }}
    .order-text {{ font-size: 21px; font-weight: 700; color: var(--ink); line-height: 1.45; }}

    /* Slides 4-6: Activity */
    .act-top {{
      display: flex; align-items: center; justify-content: space-between; gap: 20px; flex-shrink: 0;
    }}
    .act-title {{
      font-family: var(--serif); font-size: 32px; color: var(--green); font-weight: 700; line-height: 1.25;
    }}
    .timer-pill {{
      padding: 12px 22px; border-radius: 999px; border: 2px solid var(--coral);
      background: var(--coral-soft); color: var(--coral2);
      font-size: 19px; font-weight: 800; cursor: pointer; white-space: nowrap;
      font-variant-numeric: tabular-nums; transition: all 0.15s ease;
    }}
    .timer-pill:hover {{ background: var(--coral); color: #fff; }}
    .timer-pill.running {{ background: var(--green); border-color: var(--green); color: #fff; }}
    .act-grid {{
      flex: 1; display: grid; grid-template-columns: 0.72fr 1.28fr; gap: 24px;
      align-items: stretch; min-height: 0;
    }}
    .act-guide {{ display: flex; flex-direction: column; justify-content: center; gap: 16px; }}
    .method-card {{
      background: var(--white); border: 2px solid var(--line); border-radius: 20px;
      padding: 20px 22px; display: flex; gap: 14px; align-items: flex-start;
      box-shadow: 0 6px 18px rgba(47, 93, 80, 0.05);
    }}
    .method-num {{
      width: 36px; height: 36px; border-radius: 50%; background: var(--green); color: #fff;
      font-size: 18px; font-weight: 800; display: inline-flex; align-items: center; justify-content: center;
      flex-shrink: 0; margin-top: 2px;
    }}
    .method-label {{ font-size: 14.5px; font-weight: 800; color: var(--coral2); margin-bottom: 6px; }}
    .method-txt {{ font-size: 19px; font-weight: 600; color: var(--ink); line-height: 1.52; }}
    .peer-note {{
      background: var(--gold-soft); border: 1.8px solid var(--gold); border-radius: 16px;
      padding: 14px 18px; font-size: 16.5px; font-weight: 700; color: #6E4F12; line-height: 1.48;
    }}

    /* Interactive Widget Stage */
    .widget-stage {{
      background: #FFFFFF; border: 2px solid var(--line); border-radius: 24px;
      padding: 16px 20px; display: flex; flex-direction: column;
      align-items: center; justify-content: center; gap: 10px;
      box-shadow: 0 10px 28px rgba(47, 93, 80, 0.08);
    }}
    .widget-btn-row {{ display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-top: 4px; }}
    .w-btn {{
      padding: 8px 14px; border-radius: 11px; border: 1.5px solid var(--line);
      background: var(--paper); color: var(--ink); font-weight: 700; font-size: 15px; cursor: pointer;
    }}
    .w-btn:hover {{ background: var(--green-soft); border-color: var(--green2); }}
    .w-btn.primary {{ background: var(--green); color: #fff; border-color: var(--green); }}
    .w-btn.secondary {{ background: var(--coral-soft); color: var(--coral2); border-color: var(--coral); }}
    .status-row {{ display: flex; align-items: center; gap: 12px; min-height: 30px; flex-wrap: wrap; justify-content: center; }}
    .digital-pill {{
      display: inline-block; padding: 6px 16px; border-radius: 999px;
      background: var(--green); color: #FAF6EE; font-weight: 800; font-size: 17px;
    }}
    .feedback-msg {{ font-weight: 700; font-size: 16.5px; color: var(--green); }}

    /* Slide 7: Summary (자기점검 · 생각 나누기 · 다음 차시 예고) */
    .summary-grid {{
      flex: 1; display: grid; grid-template-columns: 1.08fr 0.92fr; gap: 24px; align-items: stretch;
    }}
    .summary-right {{ display: flex; flex-direction: column; gap: 20px; }}
    .paper-card {{
      background: var(--white); border: 2px solid var(--line); border-radius: 24px;
      padding: 28px 30px; display: flex; flex-direction: column; justify-content: center;
      box-shadow: 0 8px 24px rgba(47, 93, 80, 0.06);
    }}
    .paper-card.warm {{ background: var(--coral-soft); border-color: #EAB4A9; flex: 1.15; }}
    .paper-card.sage {{ background: var(--green-soft); border-color: #B4D3C4; flex: 0.85; }}
    .card-badge {{
      display: inline-block; align-self: flex-start; padding: 5px 15px; border-radius: 999px;
      font-size: 15px; font-weight: 800; margin-bottom: 12px;
    }}
    .card-badge.green {{ background: var(--green); color: #fff; }}
    .card-badge.coral {{ background: var(--coral); color: #fff; }}
    .card-badge.gold {{ background: var(--gold); color: #4A3205; }}
    .card-title {{ font-family: var(--serif); font-size: 30px; color: var(--green); margin-bottom: 6px; }}
    .card-desc {{ font-size: 16.5px; color: var(--muted); font-weight: 600; }}
    .check-list {{ display: flex; flex-direction: column; gap: 16px; margin-top: 22px; }}
    .check-row {{
      background: var(--paper); border: 1.5px solid var(--line); border-radius: 16px;
      padding: 16px 18px; display: flex; align-items: center; gap: 14px;
    }}
    .check-num {{
      width: 34px; height: 34px; border-radius: 50%; background: var(--green2); color: #fff;
      font-size: 17px; font-weight: 800; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    }}
    .check-q {{ flex: 1; font-size: 18px; font-weight: 700; color: var(--ink); line-height: 1.45; }}
    .emoji-group {{ display: flex; gap: 6px; }}
    .emoji-btn {{
      font-size: 26px; background: #fff; border: 2px solid var(--line); border-radius: 12px;
      padding: 4px 8px; cursor: pointer; transition: transform 0.12s ease, border-color 0.12s ease;
    }}
    .emoji-btn:hover {{ transform: scale(1.1); }}
    .emoji-btn.picked {{ border-color: var(--coral); background: var(--coral-soft); transform: scale(1.14); }}
    .share-big {{ font-family: var(--serif); font-size: 26px; line-height: 1.48; color: var(--ink); font-weight: 700; }}
    .next-text {{ font-size: 21px; line-height: 1.55; color: var(--green); font-weight: 700; }}

    /* Bottom Floating Classroom Nav Bar (toggle with H) */
    .nav-pill {{
      position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%);
      display: flex; align-items: center; gap: 10px; background: rgba(255, 253, 248, 0.94);
      border: 1.5px solid var(--line); border-radius: 999px; padding: 6px 16px;
      box-shadow: 0 8px 24px rgba(31, 45, 40, 0.14); z-index: 30;
      transition: opacity 0.2s ease;
    }}
    .nav-pill.hidden {{ opacity: 0; pointer-events: none; }}
    .nav-pill button {{
      padding: 5px 13px; border-radius: 999px; border: 1px solid var(--line);
      background: var(--paper); color: var(--ink); font-weight: 700; cursor: pointer; font-size: 14px;
    }}
    .nav-pill button:hover {{ background: var(--green-soft); color: var(--green); }}
    #slide-counter {{ font-size: 14.5px; color: var(--green); min-width: 56px; text-align: center; }}

    #overview-modal {{
      position: absolute; inset: 0; background: rgba(14, 26, 22, 0.72);
      display: none; align-items: center; justify-content: center; z-index: 50;
    }}
    #overview-modal.open {{ display: flex; }}
    .overview-box {{
      background: var(--white); border-radius: 24px; padding: 28px; width: 1080px;
      max-height: 760px; overflow-y: auto; border: 2px solid var(--line);
    }}
    .overview-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 16px; }}
    .thumb-card {{
      border: 2px solid var(--line); border-radius: 14px; padding: 14px; cursor: pointer; background: var(--paper);
    }}
    .thumb-card.active-thumb {{ border-color: var(--green); background: var(--green-soft); }}
  </style>
</head>
<body>
  <div id="presentation-viewport">
    <div id="progress-bar" style="width:0%"></div>
    {"".join(slides_html)}

    <nav class="nav-pill" id="nav-pill">
      <button type="button" id="prev-slide">◀ 이전</button>
      <strong id="slide-counter">1 / {total}</strong>
      <button type="button" id="next-slide">다음 ▶</button>
      <span style="color:#DED2BE;">|</span>
      <button type="button" onclick="toggleOverview()">📋 목차</button>
      <button type="button" onclick="toggleFullScreen()">⛶ 전체화면</button>
    </nav>

    <div id="overview-modal" onclick="if(event.target===this) toggleOverview()">
      <div class="overview-box">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <h3 style="font-family:var(--serif);color:var(--green);font-size:22px;">수업 발표자료 목차</h3>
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
    const timers = {{}};

    function autoScaleViewport() {{
      const vp = document.getElementById("presentation-viewport");
      if (!vp) return;
      const scale = Math.min(window.innerWidth / 1440, window.innerHeight / 900);
      vp.style.transform = `scale(${{scale}})`;
    }}

    function toggleTimer(idx) {{
      const btn = document.getElementById(`timer-btn-${{idx}}`);
      const val = document.getElementById(`timer-val-${{idx}}`);
      if (!btn || !val) return;
      if (!timers[idx]) timers[idx] = {{ left: 300, handle: null }};
      const t = timers[idx];
      if (t.handle) {{
        clearInterval(t.handle);
        t.handle = null;
        btn.classList.remove("running");
        btn.innerHTML = `⏱ <span id="timer-val-${{idx}}">${{formatSec(t.left)}}</span> · 계속`;
        return;
      }}
      if (t.left <= 0) t.left = 300;
      btn.classList.add("running");
      btn.innerHTML = `⏱ <span id="timer-val-${{idx}}">${{formatSec(t.left)}}</span> · 일시정지`;
      t.handle = setInterval(() => {{
        t.left = Math.max(0, t.left - 1);
        const span = document.getElementById(`timer-val-${{idx}}`);
        if (span) span.textContent = formatSec(t.left);
        if (t.left === 0) {{
          clearInterval(t.handle);
          t.handle = null;
          btn.classList.remove("running");
          btn.innerHTML = `⏱ <span id="timer-val-${{idx}}">00:00</span> · 완료!`;
        }}
      }}, 1000);
    }}
    function formatSec(s) {{
      const m = String(Math.floor(s / 60)).padStart(2, "0");
      const r = String(s % 60).padStart(2, "0");
      return `${{m}}:${{r}}`;
    }}
    function pickEmoji(btn) {{
      const grp = btn.parentElement;
      if (!grp) return;
      grp.querySelectorAll(".emoji-btn").forEach((b) => b.classList.remove("picked"));
      btn.classList.add("picked");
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
        card.innerHTML = `<div style="font-size:12px;color:#5F6F68;font-weight:700;">SLIDE ${{idx + 1}} · ${{s.badge || s.phase}}</div><div style="font-weight:700;margin-top:4px;color:#1F2D28;">${{s.title}}</div>`;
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
      else if (e.key === "f" || e.key === "F") {{ toggleFullScreen(); }}
      else if (e.key === "h" || e.key === "H") {{ document.getElementById("nav-pill").classList.toggle("hidden"); }}
    }});
    window.addEventListener("resize", autoScaleViewport);
    window.addEventListener("DOMContentLoaded", () => {{ autoScaleViewport(); updateSlide(); }});
  </script>
</body>
</html>"""
