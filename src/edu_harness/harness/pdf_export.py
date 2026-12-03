"""Export HWP-formatted LessonPlanSchema directly to A4 PDF via headless Chromium."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from edu_harness.harness.formatter import format_lesson_plan_html
from edu_harness.schemas.lesson_plan import LessonPlanSchema


def find_pdf_browser() -> str | None:
    """Locate Chromium/Google Chrome binary capable of headless A4 PDF export."""
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def export_lesson_plan_pdf(plan: LessonPlanSchema, output_path: str | Path) -> Path:
    """Render the HWP-layout HTML lesson plan to an A4 PDF file."""
    browser = find_pdf_browser()
    if browser is None:
        raise RuntimeError("No Chromium/Chrome binary found for PDF export.")

    out_pdf = Path(output_path)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    html_content = format_lesson_plan_html(plan)

    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(html_content)
        tmp_html = Path(tf.name)

    try:
        cmd = [
            browser,
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out_pdf}",
            tmp_html.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not out_pdf.exists():
            raise RuntimeError(f"PDF generation failed: {res.stderr}")
    finally:
        tmp_html.unlink(missing_ok=True)

    return out_pdf
