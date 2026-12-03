"""Tests for interactive p5.js slide deck HTML renderer."""

from edu_harness.schemas import (
    ClockWidgetConfig,
    PatternWidgetConfig,
    Slide,
    SlideDeckSchema,
)
from edu_harness.slides.renderer import render_slide_deck_html


def test_render_slide_deck_html_embeds_p5_widgets_and_scripts() -> None:
    deck = SlideDeckSchema(
        deck_title="2학년 2학기 시계 보기와 규칙 찾기",
        unit="시계 보기와 규칙 찾기",
        topic="몇 시 몇 분 읽기와 시각 규칙",
        slides=[
            Slide(
                slide_number=1,
                phase="배움 열기",
                title="긴바늘과 짧은바늘의 약속",
                teacher_script="긴바늘을 한 바퀴 돌려보며 짧은바늘이 어떻게 움직이는지 이야기해 봅시다.",
                bullet_points=["긴바늘 1바퀴 = 60분", "짧은바늘 1칸 = 1시간"],
                p5_widget=ClockWidgetConfig(
                    hour=2,
                    minute=55,
                    gear_coupled=True,
                    show_5min_bands=True,
                    show_digital=False,
                    interactive_mode="set_time",
                    target_hour=3,
                    target_minute=15,
                ),
            ),
            Slide(
                slide_number=2,
                phase="배움 펼치기",
                title="규칙을 찾아 빈칸을 채워요",
                teacher_script="어떤 규칙으로 모양과 색이 반복되나요?",
                bullet_points=["반복되는 마디 찾기", "다음에 올 모양 예측하기"],
                p5_widget=PatternWidgetConfig(
                    pattern_type="shape_color",
                    sequence=["circle:red", "square:blue", "triangle:yellow", "circle:red"],
                    hidden_indices=[3],
                    options=["circle:red", "square:blue", "triangle:yellow"],
                ),
            ),
        ],
    )

    html = render_slide_deck_html(deck)

    assert "<!DOCTYPE html>" in html
    assert "p5.min.js" in html
    assert "2학년 2학기 시계 보기와 규칙 찾기" in html
    assert "긴바늘과 짧은바늘의 약속" in html
    assert '"widget_type": "clock"' in html
    assert '"gear_coupled": true' in html
    assert '"widget_type": "pattern"' in html
    assert "circle:red" in html
    assert "initSlidePlayer" in html
