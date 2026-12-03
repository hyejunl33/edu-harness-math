"""Render a SlideDeckSchema into an interactive HTML + p5.js classroom player."""

from __future__ import annotations

import html
import json
from pathlib import Path

from edu_harness.schemas.slide_deck import SlideDeckSchema

_STATIC_DIR = Path(__file__).parent / "static"


def _load_widgets_js() -> str:
    return (_STATIC_DIR / "widgets.js").read_text(encoding="utf-8")


def render_slide_deck_html(deck: SlideDeckSchema) -> str:
    """Build a self-contained HTML presentation embedding p5.js interactive widgets."""
    deck_json = json.dumps(deck.model_dump(mode="json"), ensure_ascii=False, indent=2)
    # Escape closing script tags if any appear in user content
    safe_deck_json = deck_json.replace("</", "<\\/")
    widgets_js = _load_widgets_js()
    escaped_title = html.escape(deck.deck_title)
    escaped_meta = html.escape(f"{deck.unit} · {deck.topic}")

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escaped_title}</title>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.9.4/p5.min.js"></script>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
      background: #0F172A; color: #F8FAFC; min-height: 100vh;
      display: flex; flex-direction: column;
    }}
    header {{
      display: flex; justify-content: space-between; align-items: center;
      padding: 14px 28px; background: #1E293B; border-bottom: 1px solid #334155;
    }}
    .deck-meta {{ font-size: 13px; color: #94A3B8; }}
    main {{
      flex: 1; display: grid; grid-template-columns: 1fr 1.1fr; gap: 24px;
      padding: 28px; max-width: 1320px; width: 100%; margin: 0 auto; align-items: center;
    }}
    @media (max-width: 900px) {{ main {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: #1E293B; border-radius: 16px; padding: 28px;
      border: 1px solid #334155; box-shadow: 0 12px 32px rgba(0,0,0,0.3);
    }}
    .phase-badge {{
      display: inline-block; padding: 4px 12px; border-radius: 999px;
      background: #2563EB; color: #EFF6FF; font-size: 13px; font-weight: 700; margin-bottom: 12px;
    }}
    h1#slide-title {{ margin: 0 0 16px; font-size: 28px; line-height: 1.3; }}
    .script-box {{
      background: #0F172A; border-left: 4px solid #38BDF8; padding: 14px 16px;
      border-radius: 8px; color: #E2E8F0; line-height: 1.65; margin-bottom: 18px;
    }}
    ul#slide-bullets {{ padding-left: 20px; color: #CBD5E1; line-height: 1.8; }}
    #widget-panel {{
      display: flex; flex-direction: column; align-items: center; gap: 12px;
      background: #FFFFFF; color: #0F172A; border-radius: 16px; padding: 20px;
    }}
    .widget-btn-row {{ display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }}
    .w-btn {{
      padding: 8px 14px; border-radius: 8px; border: 1px solid #CBD5E1;
      background: #F1F5F9; color: #0F172A; font-weight: 600; cursor: pointer;
    }}
    .w-btn:hover {{ background: #E2E8F0; }}
    .w-btn.primary {{ background: #2563EB; color: #FFFFFF; border-color: #2563EB; }}
    .w-btn.secondary {{ background: #EFF6FF; color: #1E40AF; border-color: #BFDBFE; }}
    .digital-pill {{
      display: inline-block; padding: 6px 14px; border-radius: 999px;
      background: #0F172A; color: #38BDF8; font-weight: 700; margin-right: 10px;
    }}
    .feedback-msg {{ font-weight: 600; font-size: 14px; }}
    footer {{
      display: flex; justify-content: center; align-items: center; gap: 16px;
      padding: 16px; background: #1E293B; border-top: 1px solid #334155;
    }}
    footer button {{
      padding: 10px 20px; border-radius: 10px; border: none;
      background: #2563EB; color: white; font-weight: 700; cursor: pointer;
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <strong>{escaped_title}</strong>
      <div class="deck-meta">{escaped_meta}</div>
    </div>
    <span id="slide-counter">1 / 1</span>
  </header>

  <main>
    <section class="card">
      <span id="slide-phase" class="phase-badge">배움 열기</span>
      <h1 id="slide-title"></h1>
      <div class="script-box">
        <strong>교사 발문 가이드</strong>
        <p id="slide-script" style="margin:8px 0 0;"></p>
      </div>
      <ul id="slide-bullets"></ul>
    </section>

    <section id="widget-panel">
      <div id="p5-canvas-host"></div>
      <div id="p5-canvas-host-status"></div>
      <div id="p5-canvas-host-controls"></div>
    </section>
  </main>

  <footer>
    <button id="prev-slide" type="button">이전 슬라이드</button>
    <button id="next-slide" type="button">다음 슬라이드</button>
  </footer>

  <script>
{widgets_js}
    const DECK_DATA = {safe_deck_json};
    window.addEventListener("DOMContentLoaded", () => window.initSlidePlayer(DECK_DATA));
  </script>
</body>
</html>
"""
