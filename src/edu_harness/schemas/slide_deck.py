"""Pydantic schemas for interactive presentation slides with embedded p5.js widgets."""

from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field


class ClockWidgetConfig(BaseModel):
    """Configuration for the p5.js gear-coupled model clock widget."""

    widget_type: Literal["clock"] = "clock"
    hour: int = Field(default=3, ge=1, le=12)
    minute: int = Field(default=0, ge=0, le=59)
    gear_coupled: bool = Field(
        default=True, description="분침 회전 시 시침 1:12 기어비 연동 여부"
    )
    show_5min_bands: bool = Field(
        default=True, description="5분 단위 색띠 시각적 스캐폴딩 표시 여부"
    )
    show_digital: bool = Field(
        default=False, description="디지털 시각 표시 여부 (발문용 숨김 지원)"
    )
    interactive_mode: Literal["explore", "set_time", "read_time"] = "explore"
    target_hour: int | None = Field(default=None, ge=1, le=12)
    target_minute: int | None = Field(default=None, ge=0, le=59)


class PatternWidgetConfig(BaseModel):
    """Configuration for the p5.js pattern-finding block widget."""

    widget_type: Literal["pattern"] = "pattern"
    pattern_type: Literal["shape_color", "number_sequence", "clock_sequence"] = (
        "shape_color"
    )
    sequence: list[str] = Field(
        ..., min_length=3, description="규칙 배열 항목 (예: ['circle:red', 'square:blue', ...])"
    )
    hidden_indices: list[int] = Field(
        default_factory=list, description="학생이 맞출 빈칸 인덱스"
    )
    options: list[str] = Field(
        default_factory=list, description="선택지 목록"
    )


P5WidgetConfig = Annotated[
    Union[ClockWidgetConfig, PatternWidgetConfig],
    Field(discriminator="widget_type"),
]


class Slide(BaseModel):
    """Single presentation slide optionally paired with a live p5.js manipulative."""

    slide_number: int = Field(..., ge=1)
    phase: Literal["배움 열기", "배움 펼치기", "배움 나누기"]
    title: str = Field(..., min_length=2)
    teacher_script: str = Field(..., min_length=5, description="교사 발문/진행 대본")
    bullet_points: list[str] = Field(default_factory=list)
    p5_widget: P5WidgetConfig | None = None


class SlideDeckSchema(BaseModel):
    """Full interactive slide deck generated alongside a LessonPlanSchema."""

    deck_title: str = Field(..., min_length=2)
    unit: str = Field(..., min_length=2)
    topic: str = Field(..., min_length=2)
    slides: list[Slide] = Field(..., min_length=1)
