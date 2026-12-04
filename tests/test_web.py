"""Tests for FastAPI web prototype endpoints and interactive UI."""

from fastapi.testclient import TestClient

from edu_harness.web.app import create_app


def test_health_and_homepage() -> None:
    client = TestClient(create_app())
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    home = client.get("/")
    assert home.status_code == 200
    assert "EduHarness" in home.text
    assert "시계 보기와 규칙 찾기" in home.text

    status = client.get("/api/status")
    assert status.status_code == 200
    st = status.json()
    assert st["corpus_total"] >= 48
    assert st["aihub_71855_count"] >= 12


def test_generate_lesson_and_slides_endpoint() -> None:
    client = TestClient(create_app())
    resp = client.post(
        "/api/generate",
        json={
            "grade": 2,
            "unit": "시계 보기와 규칙 찾기",
            "topic": "몇 시 몇 분을 알고 시계로 나타내기",
            "lesson_number": "2/6",
            "textbook_pages": "94~97쪽",
            "focus_misconception": "2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류",
            "widget_focus": "clock",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["critic_evaluation"]["passed"] is True
    assert len(data["retrieved_chunks"]) >= 3
    assert len(data["trace"]) >= 1
    assert "p5.min.js" in data["slides_html"]
    assert "배움 확인 계획" in data["lesson_plan_markdown"]
    assert "cover-page" in data["lesson_plan_html"]
    assert "retrieval_strategy" in data
    assert data["outline"]["is_pattern_focus"] is False


def test_pdf_download_endpoint_returns_valid_pdf() -> None:
    client = TestClient(create_app())
    resp = client.post(
        "/api/lesson-plan/pdf",
        json={
            "grade": 2,
            "unit": "시계 보기와 규칙 찾기",
            "topic": "몇 시 몇 분을 알고 시계로 나타내기",
            "lesson_number": "2/6",
            "textbook_pages": "94~97쪽",
            "focus_misconception": "2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류",
            "widget_focus": "clock",
        },
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content[:4] == b"%PDF"


def test_natural_language_prompt_resolves_any_subject_via_rag() -> None:
    client = TestClient(create_app())
    # Pure natural-language request with NO subject/grade/unit/widget dropdown fields
    resp = client.post(
        "/api/generate",
        json={
            "prompt": "식물이 싹트고 자라는 과정을 직접 관찰하는 4학년 수업 만들어줘",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["outline"]["resolved_subject"] == "과학"
    assert data["outline"]["resolved_grade"] == 4
    assert data["outline"]["resolved_unit"] == "식물의 한살이"
    assert data["outline"]["matched_standard_code"] == "[4과05-01]"
    assert data["outline"]["widget_mode"] == "universal"
    assert data["lesson_plan"]["subject"] == "과학"
    assert data["lesson_plan"]["grade"] == 4
    assert data["critic_evaluation"]["passed"] is True
    assert any(
        s.get("p5_widget") and s["p5_widget"]["widget_type"] == "concept3d"
        for s in data["slide_deck"]["slides"]
    )
    assert any(
        s.get("p5_widget") and s["p5_widget"]["widget_type"] == "interactive_board"
        for s in data["slide_deck"]["slides"]
    )


def test_benchmark_endpoint_returns_metrics() -> None:
    client = TestClient(create_app())
    resp = client.get("/api/benchmark")
    assert resp.status_code == 200
    data = resp.json()
    assert "retriever" in data
    assert "harness_3way" in data
    assert data["harness_3way"]["harness"]["avg_overall_score"] > data["harness_3way"]["zero_shot"]["avg_overall_score"]
