"""Build self-contained 16:9 HTML presentation for EVA-Magi Multi Agent Orchestration System.

High-legibility 21-slide edition: large typography (17px-24px body/cards, 36px-40px headings),
full-bleed high-visibility charts (490px-550px height), large real-artifact screenshots
(HWP pages, Processing 3D/2D slides, primary textbooks), and Manim/KGW paper-style SVG architecture.
"""

from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / "docs" / "figures"
LOGO_DIR = ROOT / "docs" / "logos"
ASSET_DIR = ROOT / "docs" / "assets"
OUT_HTML = ROOT / "docs" / "presentation.html"


def _b64(name: str, folder: Path = FIG_DIR) -> str:
    path = folder / name
    raw = path.read_bytes()
    suf = path.suffix.lower()
    mime = "image/svg+xml" if suf == ".svg" else ("image/jpeg" if suf in {".jpg", ".jpeg"} else "image/png")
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
    img_moral_p2 = _b64("textbook_moral_p2-2.jpg", ASSET_DIR)
    img_moral_guide = _b64("guide_moral_p1-1.jpg", ASSET_DIR)
    img_mathed_p1 = _b64("mathed_p1-001.png", ASSET_DIR)
    img_aihub_table = _b64("aihub_71855_sample_table.jpg", ASSET_DIR)
    img_teacher_meme = _b64("teacher_ai_meme.jpg", ASSET_DIR)
    img_growth_team = _b64("growth_team_fde.jpg", ASSET_DIR)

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
          <div class="card" style="padding:20px 24px;gap:14px;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:14px;">
              <span style="font-size:20px;font-weight:850;color:#1A1D24;">질의 예시 {i + 1} · “{esc(ex['query'])}”</span>
              <span class="mono-pill" style="font-size:15px;padding:5px 14px;">정답 순위: {b_rk} → {a_rk}</span>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
              <div class="ex-box warn" style="padding:14px 18px;">
                <div class="ex-head warn" style="font-size:15px;margin-bottom:6px;">LoRA 전 Top-1 (오검색 · {b0['id']})</div>
                <div class="ex-txt" style="font-size:16px;line-height:1.55;">{esc(b0['snippet'])}…</div>
              </div>
              <div class="ex-box ok" style="padding:14px 18px;">
                <div class="ex-head ok" style="font-size:15px;margin-bottom:6px;">LoRA 후 Top-1 (정답 적중 · {a0['id']})</div>
                <div class="ex-txt" style="font-size:16px;line-height:1.55;">{esc(a0['snippet'])}…</div>
              </div>
            </div>
          </div>"""

    slides_html = f"""
    <!-- SLIDE 01: CLEAN HERO COVER -->
    <section class="slide active" data-title="표지 · EVA-Magi Multi Agent Orchestration System">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <div class="content" style="justify-content:center;padding:0 16px;">
        <h1 class="hero-title">EVA-Magi<br/>Multi Agent Orchestration System</h1>
        <p style="font-size:24px;color:var(--ink-2);line-height:1.62;max-width:1240px;font-weight:500;">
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

    <!-- SLIDE 02: INTRO VIDEO + MEME (교사 + AI = 개꿀쌉야르 교사) -->
    <section class="slide" data-title="0. 교사 + AI = 개꿀쌉야르 교사" data-intro-slide="1">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title" style="text-align:center;font-size:42px;margin-bottom:14px;">교사 + AI = 개꿀쌉야르 교사</h2>
      <div class="content" style="justify-content:center;align-items:center;">
        <div style="display:flex;align-items:flex-start;justify-content:center;gap:42px;">
          <div style="display:flex;flex-direction:column;align-items:center;gap:14px;">
            <div class="intro-video-frame" style="width:520px;height:520px;">
              <video id="intro-video" muted loop playsinline controls preload="auto">
                <source src="intro_clip.mp4" type="video/mp4" />
              </video>
            </div>
            <div style="display:flex;align-items:center;gap:12px;">
              <button type="button" id="intro-mute-btn" class="video-btn" style="padding:8px 18px;font-size:15px;" onclick="toggleIntroMute()">🔊 소리 켜기</button>
              <button type="button" class="video-btn secondary" style="padding:8px 16px;font-size:14.5px;color:var(--ink);background:#FFFFFF;border:1.2px solid var(--border);" onclick="restartIntroVideo()">↺ 처음부터</button>
            </div>
          </div>

          <div class="intro-video-frame" style="width:440px;height:520px;background:#FFFFFF;">
            <img src="{img_teacher_meme}" style="width:100%;height:100%;object-fit:cover;display:block;" alt="개꿀쌉야르인 상황" />
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 03: MOTIVATION STORY (COMPANY FDE EXPERIENCE) -->
    <section class="slide" data-title="1. 제작 동기 (회사 경험) · 현업 페인포인트와 FDE의 역할" style="padding:20px 36px 56px 36px;">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title" style="font-size:33px;margin-bottom:10px;">제작 동기 (현업 경험): 왜 FDE(Forward Deployed Engineer)인가?</h2>
      <div class="content">
        <div class="grid-12" style="grid-template-columns:1.18fr 0.82fr;gap:20px;align-items:stretch;">
          <div style="position:relative;border-radius:18px;overflow:hidden;border:2px solid var(--border);background:#000;box-shadow:0 16px 38px -12px rgba(15,23,42,0.28);height:615px;">
            <img src="{img_growth_team}" style="width:100%;height:100%;object-fit:cover;object-position:center 78%;display:block;" alt="그로스 마케팅팀 팀원 사진" />
            <div style="position:absolute;bottom:14px;left:50%;transform:translateX(-50%);background:rgba(20,18,29,0.84);color:#FFF;padding:8px 22px;border-radius:999px;font-size:18px;font-weight:850;white-space:nowrap;border:1.5px solid rgba(255,183,197,0.75);backdrop-filter:blur(8px);">
              여기서 개발자는 단 두 명
            </div>
          </div>

          <div style="display:flex;flex-direction:column;gap:14px;justify-content:space-between;">
            <div class="card" style="padding:18px 20px;gap:10px;">
              <span class="card-kicker">실제 현업에서 겪은 대화</span>
              <div class="chat-wrap">
                <div class="chat-bubble left">
                  <span class="chat-who">마케터</span>
                  “혜준! 클로드 이용해서 ○○한 에이전트 만들었어요! 어때요?”
                </div>
                <div class="chat-bubble right">
                  <span class="chat-who">혜준</span>
                  “오 아이디어 좋은데요? 빅쿼리에서 데이터는 어떻게 받아와요? 배포는 어떻게 하실 건가요?”
                </div>
                <div class="chat-bubble left" style="max-width:44%;">
                  <span class="chat-who">마케터</span>
                  “네?”
                </div>
                <div class="chat-bubble right" style="max-width:44%;">
                  <span class="chat-who">혜준</span>
                  “네?”
                </div>
              </div>
            </div>

            <div class="card indigo" style="padding:18px 20px;gap:10px;">
              <span class="card-kicker indigo">FDE(Forward Deployed Engineer)의 역할</span>
              <ul style="font-size:16px;gap:8px;">
                <li>현업 마케터가 직접 에이전트를 만들었지만, <strong>DB 연동(BigQuery) · 모델 오케스트레이션 · 도메인 FT 오픈소스 모델 적용 · 배포</strong>에서 벽에 부딪힘.</li>
                <li><strong>핵심 목표:</strong> 현업자는 개발을 모르고, 개발자는 현업을 모른다 → <strong>FDE(Forward Deployed Engineer) 시점으로 교실 문제 해결</strong>.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 04: MOTIVATION STORY (STUDENT-TEACHING PRACTICUM EXPERIENCE) -->
    <section class="slide" data-title="1. 제작 동기 (교생실습 경험) · 반복 수정 리소스 낭비">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">제작 동기 (교생실습 경험): 수업안·수업자료 반복 수정의 비효율</h2>
      <p class="s-sub">실제 초등 교생실습에서 수업안과 발표자료를 직접 제작하며 겪은 극심한 수정 절차와 시간 리소스 낭비</p>
      <div class="content">
        <div class="grid-2" style="gap:22px;">
          <div class="card rose" style="justify-content:space-between;padding:22px 24px;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker">실제 교생실습 현장의 페인포인트</span>
              <h3>비효율적인 수정 절차와 시간 소모</h3>
              <ul style="font-size:17.2px;gap:10px;">
                <li>교육과정 성취기준·지도서 확인 → 수업안(HWP) 작성 → 지도교사 피드백 반영 → 발문·유의점 전면 수정 → 발표자료 재제작의 <strong>끝없는 반복 루프</strong>.</li>
                <li>수업 본질(학생과의 상호작용)에 써야 할 시간과 에너지를 <strong>문서 수정·서식 맞추기·자료 동기화</strong>에 소모함.</li>
              </ul>
            </div>
            <div class="ex-box dark" style="padding:15px 18px;font-size:14.2px;line-height:1.72;">
              <div style="color:#FF7EB6;font-weight:700;margin-bottom:4px;">실제 교생실습 폴더 속 수업안 수정 이력</div>
              <div>📄 1차수정_3-2_이혜준_배움중심수업안.hwp</div>
              <div>📄 3차수정_3-2_이혜준_도덕_배움중심수업안.hwp</div>
              <div>📄 4차수정_3-2_이혜준_도덕_배움중심수업안-피드백(1022수정).hwp</div>
              <div style="color:#86EFAC;">📄 5차수정_시나리오_3-2_이혜준_도덕_배움중심수업안-피드백(최종)(1).hwp</div>
            </div>
          </div>

          <div class="card emerald" style="justify-content:space-between;padding:22px 24px;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker emerald">에반게리온 MAGI에서 영감을 받은 해법 → EVA-Magi</span>
              <h3>다중 에이전트 합의·검증으로 우수한 수업안·수업자료 생성</h3>
              <p style="font-size:16.8px;line-height:1.58;">
                서로 다른 역할을 맡은 3개 모듈이 상호 검증·합의하는 <strong>에반게리온 MAGI 시스템</strong>의 개념에서 영감을 받아, <strong>신뢰할 수 있는 교육 데이터셋을 RAG</strong>하고 정량 평가·교정을 거쳐 <strong>우수한 수업안(A4 HWP)과 수업발표자료</strong>를 자동 생성하는 에이전트를 개발했습니다.
              </p>
              <div class="ex-box ok" style="padding:12px 16px;">
                <div class="ex-head ok">EVA-Magi 3-에이전트 구조 (Retriever · Generator · Critic)</div>
                <div class="ex-txt" style="font-size:15.2px;">① 신뢰 교육 데이터셋 FT-RAG 검색 → ② 근거 기반 수업안·자료 생성 → ③ 4축 메트릭 교차 검증·교정 후 최종 출력</div>
              </div>
            </div>
            <div class="grid-2" style="gap:10px;">
              <div class="img-showcase" style="padding:8px;">
                <img src="{img_hwp_body}" style="width:100%;height:150px;object-fit:cover;object-position:top;border-radius:8px;border:1px solid #E2E8F0;" alt="자동 생성 A4 HWP" />
                <div class="img-cap" style="font-size:13.5px;">규격 정합 A4 HWP 수업안</div>
              </div>
              <div class="img-showcase" style="padding:8px;">
                <img src="{img_slide_3d}" style="width:100%;height:150px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;background:#FAF6EE;" alt="자동 생성 교실 발표자료" />
                <div class="img-cap" style="font-size:13.5px;">학생용 인터랙티브 발표자료</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 02: MOTIVATION (1/2) -->
    <section class="slide" data-title="1. 작품 제작 동기 (1/2) · 근거 및 교육론 부재">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">작품 제작 동기 (1/2): 제로샷 LLM 수업안의 내용적 한계</h2>
      <p class="s-sub">단순 프롬프트로 수업안을 생성할 때 반복되는 근거 부재와 발달단계 미반영 문제입니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker">문제 1 · 근거 Context 부재</span>
              <h3>교육과정·지도서 기반 결여</h3>
              <ul>
                <li>제로샷 LLM은 2022 개정 성취기준과 단원별 지도 중점, 대표 오개념에 대한 검증된 컨텍스트 없이 일반 지식에 의존합니다.</li>
                <li>실제 교과서 흐름과 어긋나거나 환각이 섞인 활동이 그대로 출력됩니다.</li>
              </ul>
            </div>
            <div class="ex-box warn" style="padding:16px 18px;">
              <div class="ex-head warn">구체 대비 예시</div>
              <div class="ex-txt" style="line-height:1.6;">
                <strong>일반 LLM:</strong> 출처 없는 임의 목표·추상적 설명 나열<br/>
                <strong>EVA-Magi RAG:</strong> <code>[4과05-01]</code> 성취기준 + <code>AI-Hub #71855</code> 변인 통제 실험 근거 직접 인용
              </div>
            </div>
          </div>

          <div class="card indigo" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker indigo">문제 2 · 학습자 발달단계 미반영</span>
              <h3>교육론 기반 설계·시각 자료 부재</h3>
              <ul>
                <li>초등 학습자의 인지 발달 특성과 구체적 조작·시각화 단계를 무시하고 추상 설명 위주로 구성합니다.</li>
                <li>수업안 흐름과 연동되는 인터랙티브 수업발표자료가 함께 제공되지 않습니다.</li>
              </ul>
            </div>
            <div class="img-showcase">
              <img src="{img_slide_3d}" style="width:100%;height:240px;object-fit:contain;border-radius:10px;border:1px solid #CBD5E1;background:#FAF6EE;" alt="수업발표자료 해결 예시" />
              <div class="img-cap">해결 예시: 학생 활동 안내·타이머·인터랙티브 교구로 구성된 교실용 수업발표자료 동시 생성</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 03: MOTIVATION (2/2) - LARGE REAL HWP PREVIEWS -->
    <section class="slide" data-title="1. 작품 제작 동기 (2/2) · HOP 기반 HWP 양식 정밀 작성">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">작품 제작 동기 (2/2): 현장 수업안 양식 정밀 작성 (HOP 연동)</h2>
      <p class="s-sub">글꼴·글자 크기·표 양식을 정확히 지키는 HOP 오픈소스 기반 HWP 자동 생성 구조와 실제 출력물입니다.</p>
      <div class="content">
        <div class="grid-12" style="grid-template-columns:0.86fr 1.14fr;">
          <div class="card emerald" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:14px;">
              <span class="card-kicker emerald">문제 3 · 현장 문서 규격 정밀 작성</span>
              <h3>글꼴·글자 크기·수업안 양식 정합</h3>
              <ul>
                <li>현장 수업안은 지정된 <strong>글꼴(명조 계열), 글자 크기, 표 테두리(실선/점선), 항목 구성</strong>을 정확히 지켜 HWP 문서로 작성해야 합니다.</li>
                <li>일반 LLM의 마크다운 출력은 한글(HWP)에 옮길 때 표와 서식이 무너져 교사가 전면 재편집해야 합니다.</li>
                <li><strong>HOP 오픈소스 프로그램</strong>을 에이전트에 연동해 양식 깨짐 없이 HWP 파일을 규격대로 자동 작성합니다.</li>
              </ul>
            </div>
            <div class="ex-box ok" style="padding:16px 18px;">
              <div class="ex-head ok">실제 자동 작성 항목</div>
              <div class="ex-txt">표지(단원·일시·장소·대상·지도교사) + 본문(과정·시간·중심내용·교사 발문·학생 반응·자료 및 유의점 <code>※</code>)</div>
            </div>
          </div>

          <div class="grid-2" style="gap:16px;">
            <div class="img-showcase" style="background:#FFFFFF;justify-content:space-between;">
              <img src="{img_hwp_cover}" style="width:100%;height:460px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;background:#FFF;" alt="실제 HWP 표지 출력" />
              <div class="img-cap">실제 생성 HWP 표지 (양식·글꼴 정합)</div>
            </div>
            <div class="img-showcase" style="background:#FFFFFF;justify-content:space-between;">
              <img src="{img_hwp_body}" style="width:100%;height:460px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;background:#FFF;" alt="실제 HWP 본문 출력" />
              <div class="img-cap">실제 생성 HWP 본문 (과정·발문·유의점 표)</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 04: PURPOSE (1/2) -->
    <section class="slide" data-title="2. 제작 목적 (1/2) · 교육과정 결합 & 발표자료 생성">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">제작 목적 및 핵심 내용 (1/2): 근거 결합 수업안 &amp; 발표자료</h2>
      <p class="s-sub">자연어 한 문장으로 교육과정·교육론 기반 수업안과 교실용 수업발표자료를 동시에 생성합니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card indigo" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker indigo">목적 1 · 자연어 기반 교육과정·교육론 결합</span>
              <h3>신뢰할 수 있는 근거 중심 수업 설계</h3>
              <p>교사가 자연어로 수업을 요청하면 관련 <strong>2022 개정 교육과정 내용·성취기준(Criteria)</strong>과 해당 수업에 적합한 <strong>교육철학·수업론 원리</strong>를 자동 결합해 수업안을 작성합니다.</p>
            </div>
            <div class="ex-box" style="padding:18px 20px;">
              <div class="ex-head indigo">실제 자연어 입력 → 자동 매칭 예시</div>
              <div class="ex-txt" style="line-height:1.68;">
                <strong>입력:</strong> “초3 도덕 생명이 소중한 까닭 탐구 수업안 만들어줘”<br/>
                <strong>자동 결합 원천:</strong> 국정 도덕3 교과서·지도서 + <code>[4도01-01]</code> 성취기준 + 공감·역할극·성찰 수업론 원리
              </div>
            </div>
          </div>

          <div class="card rose" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:10px;">
              <span class="card-kicker">목적 2 · 수업안 연계 수업발표자료 자동 생성</span>
              <h3>학습 흐름과 정합된 인터랙티브 발표자료</h3>
              <p>수업안의 도입–전개–정리 흐름과 교사 발문을 그대로 반영해 교실에서 즉시 활용할 수 있는 인터랙티브 수업발표자료를 자동 구성합니다.</p>
            </div>
            <div class="grid-2" style="gap:12px;">
              <div class="img-showcase" style="padding:8px;">
                <img src="{img_slide_cover}" style="width:100%;height:200px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;background:#FAF6EE;" alt="수업발표자료 표지" />
                <div class="img-cap">자동 생성 발표자료 표지</div>
              </div>
              <div class="img-showcase" style="padding:8px;">
                <img src="{img_slide_3d}" style="width:100%;height:200px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;background:#FAF6EE;" alt="수업발표자료 활동" />
                <div class="img-cap">자동 생성 활동 화면</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 05: PURPOSE (2/2) -->
    <section class="slide" data-title="2. 제작 목적 (2/2) · 메트릭 하네싱 & 분산 파이프라인">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">제작 목적 및 핵심 내용 (2/2): 정량 하네싱 &amp; 분산 파이프라인</h2>
      <p class="s-sub">단발성 LLM 출력을 배제하고, 로컬 ML 평가·교정 루프를 통과한 산출물만 최종 발행합니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card emerald" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker emerald">목적 3 · 하네싱 및 정량 메트릭 기반 출력</span>
              <h3>평가·교정 루프를 통과한 산출물 보장</h3>
              <p>단발성 생성이 아닌 Critic 모델의 4축 정량 평가와 자동 교정 하네싱을 통과한 수업안(HOP HWP)과 발표자료만 최종 출력합니다.</p>
            </div>
            <div class="ex-box ok" style="padding:18px 20px;">
              <div class="ex-head ok">실제 하네스 자동 교정 흐름</div>
              <div class="ex-txt" style="line-height:1.7;">
                ① 초안 채점: <code>2.5 / 5.0</code> (발문 부족 · 조작 활동 누락 → FAIL)<br/>
                ② 피드백 주입: Critic 교정 지시를 Generator에 재전달<br/>
                ③ 교정본 채점: <strong><code>5.0 / 5.0 PASS</code></strong> → HOP HWP &amp; 발표자료 최종 출력
              </div>
            </div>
          </div>

          <div class="card" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker">목적 4 · 로컬 분산 멀티 에이전트 파이프라인</span>
              <h3>Apple M6 로컬 ML + OpenCode Go 오케스트레이션</h3>
              <p><strong>Mac mini M6 (32GB)</strong>가 Fine-Tuned 검색기·평가기를 전담 서빙하고, 개발 호스트는 <strong>OpenCode Go DeepSeek 4.1</strong>로 생성·오케스트레이션만 수행합니다.</p>
            </div>
            <div class="ex-box dark" style="padding:18px 20px;font-size:15.5px;line-height:1.75;">
              <div><span style="color:#58C4DD;">[Mac M6 :8095]</span> /v1/embeddings → EmbeddingGemma-2 LoRA</div>
              <div><span style="color:#83C167;">[OpenCode Go] </span> deepseek-v4.1-flash → Draft / Refine JSON</div>
              <div><span style="color:#FF7EB6;">[Mac M6 :8095]</span> /v1/critic/score → Qwen3-4B MLX LoRA</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 06: MANIM / KGW ARCHITECTURE (MAXIMIZED CANVAS & LARGER FONTS) -->
    <section class="slide" data-title="3. 시스템 전체 아키텍처 (Manim 블록·벡터 다이어그램)" style="padding:24px 36px 56px 36px;">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title" style="font-size:32px;margin-bottom:4px;">EVA-Magi 멀티 에이전트 데이터 · ML · LLM 아키텍처</h2>
      <p class="s-sub" style="font-size:16.5px;margin-bottom:10px;">자연어 입력과 원천 데이터셋이 교과 게이트·병렬 하이브리드 RAG·DeepSeek 4.1·Qwen3-4B 4축 평가·교정을 거쳐 최종 출력되는 구조</p>
      <div class="content" style="gap:0;">
        <div class="stage-3b1b">
          <div class="manim-wrap">
            <svg id="arch-svg" viewBox="0 0 1324 510" xmlns="http://www.w3.org/2000/svg">
              <defs>
                <marker id="arr-w" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#CBD5E1"/>
                </marker>
                <marker id="arr-o" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#D99B58"/>
                </marker>
                <marker id="arr-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#6DA35C"/>
                </marker>
                <marker id="arr-c" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#D15B4E"/>
                </marker>
                <marker id="arr-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M0 1 L10 5 L0 9 z" fill="#58B8D0"/>
                </marker>
              </defs>

              <text x="662" y="28" fill="#F8FAFC" font-size="20" font-weight="800" text-anchor="middle" font-family="Pretendard, sans-serif">EVA-Magi Multi Agent Orchestration Pipeline</text>

              <!-- ── GROUP 1: INPUTS + SUBJECT GATE + HYBRID RETRIEVAL ── -->
              <g class="m-group" data-group="rag">
                <!-- 1A) Natural Language Query -->
                <rect x="16" y="48" width="218" height="102" class="m-box"/>
                <text x="125" y="74" class="m-title" style="font-size:15.5px;">자연어 수업 요청 (입력)</text>
                <rect x="26" y="88" width="46" height="28" rx="5" fill="#4C9BB0" class="m-tile"/>
                <text x="49" y="107" fill="#FFFFFF" font-size="13" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">초3</text>
                <rect x="77" y="88" width="46" height="28" rx="5" fill="#D99B58" class="m-tile"/>
                <text x="100" y="107" fill="#FFFFFF" font-size="13" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">도덕</text>
                <rect x="128" y="88" width="46" height="28" rx="5" fill="#6DA35C" class="m-tile"/>
                <text x="151" y="107" fill="#FFFFFF" font-size="13" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">생명</text>
                <rect x="179" y="88" width="46" height="28" rx="5" fill="#8C6A9E" class="m-tile"/>
                <text x="202" y="107" fill="#FFFFFF" font-size="12.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">수업</text>
                <text x="125" y="139" class="m-sub" style="font-size:12.5px;">자유 자연어 문장 입력</text>

                <!-- 1B) Trusted Corpus Box -->
                <rect x="16" y="190" width="218" height="196" class="m-box orange"/>
                <rect x="26" y="200" width="198" height="50" rx="8" fill="#FFFFFF"/>
                <image href="{logo_aihub}" x="32" y="204" width="122" height="42" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_hf}" x="172" y="204" width="44" height="42" preserveAspectRatio="xMidYMid meet"/>
                <rect x="26" y="258" width="198" height="46" rx="8" fill="#FFFFFF"/>
                <image href="{logo_moe}" x="34" y="262" width="182" height="38" preserveAspectRatio="xMidYMid meet"/>
                <text x="125" y="332" class="m-title" style="font-size:15.5px;">신뢰 원천 데이터셋</text>
                <text x="125" y="354" class="m-sub" style="font-size:12.5px;">전처리·청킹 완료 (261청크)</text>
                <text x="125" y="374" class="m-sub" style="fill:#D99B58;font-size:12.5px;">[과목|단원|출처] 태깅</text>

                <!-- Arrows to Subject Gate -->
                <path id="p-q-gate" d="M 234 99 L 252 99 L 252 204 L 268 204" class="m-edge" marker-end="url(#arr-w)"/>
                <path id="p-db-gate" d="M 234 288 L 252 288 L 252 250 L 268 250" class="m-edge orange" marker-end="url(#arr-o)"/>

                <!-- 1C) Subject Gate -->
                <rect x="274" y="148" width="156" height="168" class="m-box orange"/>
                <text x="352" y="176" class="m-title" style="font-size:16px;">교과 게이트</text>
                <text x="352" y="196" class="m-sub" style="font-size:12px;">룰·RAG 과목 판별</text>
                <rect x="284" y="208" width="136" height="25" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.2"/>
                <text x="352" y="225" fill="#86EFAC" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">해당 과목 (도덕) ✓</text>
                <rect x="284" y="238" width="136" height="25" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.2"/>
                <text x="352" y="255" fill="#86EFAC" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">공통 교육론 ✓</text>
                <rect x="284" y="268" width="136" height="25" rx="4" fill="#3B1A1A" stroke="#D15B4E" stroke-width="1.2"/>
                <text x="352" y="285" fill="#FCA5A5" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">타 교과 차단</text>
                <text x="352" y="309" class="m-sub" style="fill:#D99B58;font-size:12px;">후보 풀 1차 필터링</text>

                <!-- Subject Gate -> Parallel Dense + Lexical -->
                <path id="p-gate-dense" d="M 430 204 L 448 204 L 448 122 L 464 122" class="m-edge cyan" marker-end="url(#arr-b)"/>
                <path id="p-gate-lex" d="M 430 256 L 448 256 L 448 320 L 464 320" class="m-edge orange" marker-end="url(#arr-o)"/>

                <!-- 1D-Top) EmbeddingGemma-2 LoRA -->
                <rect x="470" y="46" width="222" height="156" class="m-box cyan"/>
                <rect x="480" y="56" width="202" height="58" rx="8" fill="#FFFFFF"/>
                <image href="{logo_google}" x="488" y="66" width="38" height="38" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_deepmind}" x="530" y="66" width="38" height="38" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_gemma}" x="572" y="66" width="38" height="38" preserveAspectRatio="xMidYMid meet"/>
                <text x="646" y="83" fill="#0F172A" font-size="12.5" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">Google</text>
                <text x="646" y="100" fill="#3730A3" font-size="12.5" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">Brain</text>
                <text x="581" y="142" class="m-title" style="font-size:16.5px;">EmbeddingGemma-2</text>
                <text x="581" y="164" class="m-sub" style="font-size:12.5px;">MPS LoRA (768d 의미 검색)</text>
                <text x="581" y="186" class="m-sub" style="fill:#58B8D0;font-size:12.5px;font-weight:700;">Recall@5 1.000 · 마진 4.1×</text>

                <!-- 1D-Bottom) TF-IDF -->
                <rect x="470" y="266" width="222" height="108" class="m-box orange"/>
                <text x="581" y="299" class="m-title" style="font-size:16px;">키워드 검색 (TF-IDF)</text>
                <text x="581" y="324" class="m-sub" style="font-size:12.5px;">한국어 char(2~4) 어휘 일치</text>
                <text x="581" y="348" class="m-sub" style="fill:#D99B58;font-size:12.5px;">성취기준 코드·용어 정밀 매칭</text>

                <!-- Weighted Fusion into (+) -->
                <path id="p-dense-plus" d="M 692 124 L 748 124 L 748 198" class="m-edge cyan" marker-end="url(#arr-b)"/>
                <text x="724" y="112" fill="#58B8D0" font-size="13" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">의미 ×0.75</text>

                <path id="p-lex-plus" d="M 692 320 L 748 320 L 748 254" class="m-edge orange" marker-end="url(#arr-o)"/>
                <text x="724" y="342" fill="#D99B58" font-size="13" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">어휘 ×0.25</text>

                <circle cx="748" cy="226" r="22" fill="#000000" stroke="#F8FAFC" stroke-width="2"/>
                <text x="748" y="234" fill="#F8FAFC" font-size="24" font-weight="700" text-anchor="middle">+</text>
                <text x="748" y="272" class="m-sub" style="fill:#86EFAC;font-size:12.5px;font-weight:700;">Top-6 근거</text>
              </g>

              <!-- ── GROUP 2: DEEPSEEK 4.1 GENERATOR ── -->
              <g class="m-group" data-group="gen">
                <path id="p-plus-gen" d="M 770 226 L 792 226 L 792 136 L 806 136" class="m-edge green" marker-end="url(#arr-g)"/>
                <rect x="812" y="56" width="206" height="158" class="m-box green"/>
                <rect x="822" y="66" width="186" height="58" rx="8" fill="#FFFFFF"/>
                <image href="{logo_deepseek}" x="832" y="72" width="46" height="46" preserveAspectRatio="xMidYMid meet"/>
                <text x="942" y="93" fill="#0F172A" font-size="17" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">DeepSeek</text>
                <text x="942" y="113" fill="#2563EB" font-size="13.5" font-weight="800" text-anchor="middle" font-family="JetBrains Mono,monospace">v4.1 Flash</text>
                <text x="915" y="152" class="m-title" style="font-size:16px;">수업안·자료 생성기</text>
                <text x="915" y="176" class="m-sub" style="font-size:12.5px;">OpenCode Go CLI</text>
                <text x="915" y="198" class="m-sub" style="fill:#6DA35C;font-size:12.5px;">근거 기반 초안·교정</text>
              </g>

              <!-- ── GROUP 3: QWEN3-4B MLX LORA CRITIC & LABELED 4-AXIS METRICS ── -->
              <g class="m-group" data-group="critic">
                <path id="p-gen-cri" d="M 1018 136 L 1068 136" class="m-edge" marker-end="url(#arr-w)"/>
                <text x="1043" y="124" fill="#CBD5E1" font-size="12.5" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">초안</text>

                <rect x="1074" y="56" width="230" height="158" class="m-box"/>
                <rect x="1084" y="66" width="210" height="58" rx="8" fill="#FFFFFF"/>
                <image href="{logo_qwen}" x="1096" y="73" width="46" height="44" preserveAspectRatio="xMidYMid meet"/>
                <text x="1214" y="93" fill="#0F172A" font-size="17.5" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">Qwen3-4B</text>
                <text x="1214" y="113" fill="#6D28D9" font-size="13" font-weight="800" text-anchor="middle" font-family="JetBrains Mono,monospace">MLX LoRA</text>
                <text x="1189" y="152" class="m-title" style="font-size:16px;">Magi Critic 평가기</text>
                <text x="1189" y="176" class="m-sub" style="font-size:12.5px;">Apple M6 32GB</text>
                <text x="1189" y="198" class="m-sub" style="font-size:12.5px;">4축 루브릭 정량 채점</text>

                <!-- 4 LABELED Metric Boxes -->
                <path id="p-cri-s" d="M 1189 214 L 1189 234" class="m-edge"/>
                <rect x="1094" y="236" width="190" height="25" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.3"/>
                <text x="1189" y="253" fill="#86EFAC" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S1 성취기준 정합성 (1~5)</text>
                <rect x="1094" y="265" width="190" height="25" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.3"/>
                <text x="1189" y="282" fill="#86EFAC" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S2 학습자 발달적합성 (1~5)</text>
                <rect x="1094" y="294" width="190" height="25" rx="4" fill="#1B3A24" stroke="#6DA35C" stroke-width="1.3"/>
                <text x="1189" y="311" fill="#86EFAC" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S3 표상 전개 구조 (1~5)</text>
                <rect x="1094" y="323" width="190" height="25" rx="4" fill="#3B1A1A" stroke="#D15B4E" stroke-width="1.3"/>
                <text x="1189" y="340" fill="#FCA5A5" font-size="13" font-weight="700" text-anchor="middle" font-family="Pretendard,sans-serif">S4 수업 구성 완결성 (1~5)</text>

                <!-- Feedback Loop -->
                <path id="p-loop" d="M 1094 335 L 915 335 L 915 220" class="m-edge coral" marker-end="url(#arr-c)"/>
                <text x="1002" y="358" fill="#E06C60" font-size="13.5" font-weight="800" text-anchor="middle" font-family="Pretendard,sans-serif">평균 &lt; 4.0 : 피드백 교정 루프</text>
              </g>

              <!-- ── GROUP 4: FINAL OUTPUTS ── -->
              <g class="m-group" data-group="out">
                <path id="p-s-out1" d="M 1189 348 L 1189 378 L 948 378 L 948 394" class="m-edge green" marker-end="url(#arr-g)"/>
                <path id="p-s-out2" d="M 1189 348 L 1189 394" class="m-edge cyan" marker-end="url(#arr-b)"/>
                <text x="1244" y="372" fill="#86EFAC" font-size="13" font-weight="800" text-anchor="middle" font-family="JetBrains Mono,monospace">PASS ≥ 4.0</text>

                <!-- Output 1: HOP HWP -->
                <rect x="812" y="400" width="260" height="94" class="m-box green"/>
                <rect x="826" y="422" width="52" height="52" rx="10" fill="#0095DA"/>
                <text x="852" y="457" fill="#FFFFFF" font-size="28" font-weight="900" text-anchor="middle" font-family="Pretendard,sans-serif">한</text>
                <text x="974" y="440" class="m-title" style="font-size:16.5px;">HOP · HWP 수업안</text>
                <text x="974" y="465" class="m-sub" style="font-size:12.5px;">글꼴·크기·표 양식 정합</text>

                <!-- Output 2: Processing + p5.js -->
                <rect x="1096" y="400" width="208" height="94" class="m-box cyan"/>
                <rect x="1108" y="410" width="184" height="46" rx="8" fill="#FFFFFF"/>
                <image href="{logo_processing}" x="1122" y="416" width="36" height="34" preserveAspectRatio="xMidYMid meet"/>
                <image href="{logo_p5}" x="1168" y="416" width="106" height="34" preserveAspectRatio="xMidYMid meet"/>
                <text x="1200" y="480" class="m-title" style="font-size:16px;">수업발표자료</text>
              </g>

              <!-- Signal Packets -->
              <circle class="m-pulse" r="4.5" fill="#F8FAFC"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-q-gate"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#D99B58"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-db-gate"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#58B8D0"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#p-gate-dense"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#D99B58"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#p-gate-lex"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#58B8D0"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-dense-plus"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#6DA35C"><animateMotion dur="2.2s" repeatCount="indefinite"><mpath href="#p-plus-gen"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#F8FAFC"><animateMotion dur="2.2s" repeatCount="indefinite"><mpath href="#p-gen-cri"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#D15B4E"><animateMotion dur="3.2s" repeatCount="indefinite"><mpath href="#p-loop"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#6DA35C"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#p-s-out1"/></animateMotion></circle>
              <circle class="m-pulse" r="4.5" fill="#58B8D0"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#p-s-out2"/></animateMotion></circle>
            </svg>
          </div>

          <div class="nn-footer-bar">
            <div class="nn-legend">
              <span><span class="leg-dot" style="background:#58B8D0;"></span>Dense 임베딩 / 발표자료</span>
              <span><span class="leg-dot" style="background:#D99B58;"></span>원천 데이터 / 교과 게이트</span>
              <span><span class="leg-dot" style="background:#6DA35C;"></span>근거 합성 / PASS 출력</span>
              <span><span class="leg-dot" style="background:#D15B4E;"></span>Critic 피드백 교정 루프</span>
              <span style="display:inline-flex;align-items:center;gap:6px;color:#CBD5E1;">
                <img src="{logo_apple}" alt="Apple" style="height:14px;opacity:0.9;" /> Mac M6 32GB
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

    <!-- SLIDE 07: TRUSTED DATASETS (1/2) - LARGE READABLE TABLE -->
    <section class="slide" data-title="4. 신뢰도 있는 RAG 데이터셋 (1/2) · 원천 및 역할">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">신뢰도 있는 RAG 데이터셋 (1/2): 원천 출처 및 핵심 활용 역할</h2>
      <p class="s-sub">4대 신뢰 원천 자료가 파이프라인 내에서 어떤 역할을 수행하는지 구체적 데이터 예시와 함께 정리했습니다.</p>
      <div class="content">
        <table class="data-tbl">
          <thead>
            <tr>
              <th style="width:23%">데이터 원천</th>
              <th style="width:22%">원천 출처</th>
              <th style="width:55%">구축 방식 및 핵심 활용 역할 (구체적 데이터 예시)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>AI-Hub 교과 단계별<br/>교과 데이터 (#71855)</strong></td>
              <td>NIA AI-Hub 공식 데이터<br/>(<code>aihub_71855.py</code>)</td>
              <td>성취기준·본문·삽화 캡션·QA를 단일 의미 단위로 정규화.<br/><strong>예시:</strong> <code>[2수03-01]</code> 모형시계 삽화 캡션 + “긴바늘 12→4 몇 분?” QA를 발문·활동 근거로 공급.</td>
            </tr>
            <tr>
              <td><strong>2022 개정 교육과정 및<br/>국정 교과서</strong></td>
              <td>교육부 고시 제2022-33호<br/>도덕3·통합·사회 PDF</td>
              <td>전 교과 성취기준과 교과서 본문을 <code>pdftotext</code>로 정제 추출.<br/><strong>예시:</strong> <code>도덕3_7_1_교과서.pdf</code> “생명을 소중히 여기는 우리” 원문을 자연어 질의에 자동 매핑.</td>
            </tr>
            <tr>
              <td><strong>초등 교육론 원전 &amp;<br/>교사용 지도서</strong></td>
              <td>『초등수학교육론』 PDF<br/>도덕 지도서 · 통합 70문항</td>
              <td>원전 992구간에서 목차·OCR 노이즈 제거 후 핵심 이론·오개념·지도 유의점 추출.<br/><strong>예시:</strong> <code>구체적 조작기·EIS</code> 원리와 <code>도덕3 지도서</code> 단원 취지를 수업자 의도·유의점에 반영.</td>
            </tr>
            <tr>
              <td><strong>공개 한국어 교과 QA<br/>코퍼스</strong></td>
              <td>HuggingFace<br/><code>orca-math-ko</code> · <code>KMMLU</code></td>
              <td>Datasets API로 초등 서술형 풀이 및 과학·사회·교육학·윤리 QA를 균형 수집.<br/><strong>예시:</strong> 다교과 핵심 개념 QA로 활동 2·3 탐구 문제와 짝 미션 문항 다양성 확보.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- SLIDE 08: TRUSTED DATASETS (2/2) - LARGE VISUAL SOURCE GALLERY -->
    <section class="slide" data-title="4. 신뢰도 있는 RAG 데이터셋 (2/2) · 실제 적재 자료">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">신뢰도 있는 RAG 데이터셋 (2/2): 실제 적재 원천 자료 예시</h2>
      <p class="s-sub">실제 로컬 파이프라인에 적재된 국정 교과서·교육론 원전 PDF 및 공식 API 데이터셋 실물입니다.</p>
      <div class="content">
        <div class="grid-4" style="gap:18px;">
          <div class="card" style="padding:16px;align-items:center;text-align:center;justify-content:space-between;">
            <img src="{img_textbook_moral}" style="width:100%;height:330px;object-fit:contain;border-radius:10px;border:1px solid #E2E8F0;background:#FFF;" alt="도덕 3-2 국정 교과서" />
            <div>
              <h3 style="font-size:20px;margin-bottom:6px;">도덕 3-2 국정 교과서</h3>
              <p style="font-size:15.5px;">7단원 「생명을 소중히 여기는 우리」 실제 PDF 원문·활동 추출 적재</p>
            </div>
          </div>
          <div class="card" style="padding:16px;align-items:center;text-align:center;justify-content:space-between;">
            <img src="{img_mathed_p1}" style="width:100%;height:330px;object-fit:contain;border-radius:10px;border:1px solid #E2E8F0;background:#FFF;" alt="2022 초등수학교육론" />
            <div>
              <h3 style="font-size:20px;margin-bottom:6px;">2022 초등수학교육론</h3>
              <p style="font-size:15.5px;">김진호 외 원전 PDF 1~320p에서 핵심 교육이론·발달원리 균형 추출</p>
            </div>
          </div>
          <div class="card rose" style="padding:20px;align-items:center;text-align:center;justify-content:space-between;">
            <div style="width:100%;height:190px;background:#FFF;border-radius:12px;border:1px solid #E2E8F0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;padding:16px;">
              <img src="{logo_aihub}" style="width:88%;max-height:72px;object-fit:contain;" alt="AI-Hub 로고" />
              <img src="{logo_moe}" style="width:88%;max-height:52px;object-fit:contain;" alt="교육부 로고" />
            </div>
            <div>
              <h3 style="font-size:20px;margin-bottom:8px;">AI-Hub #71855 &amp; 교육부</h3>
              <p style="font-size:15.5px;">성취기준 코드 + 교과 본문 + 삽화 캡션 + QA 멀티모달 레코드 정규화</p>
            </div>
          </div>
          <div class="card indigo" style="padding:20px;align-items:center;text-align:center;justify-content:space-between;">
            <div style="width:100%;height:190px;background:#FFF;border-radius:12px;border:1px solid #E2E8F0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:16px;">
              <img src="{logo_hf}" style="width:96px;height:96px;object-fit:contain;" alt="HuggingFace 로고" />
              <span style="font-family:var(--font-mono);font-size:15px;font-weight:800;color:#3730A3;">Datasets API</span>
            </div>
            <div>
              <h3 style="font-size:20px;margin-bottom:8px;">OpenMath &amp; KMMLU</h3>
              <p style="font-size:15.5px;">초등 서술형 수학 24건 + 교육학·생물·역사·사회 QA 70건 자동 적재</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 09: ACTUAL DATA ANNOTATIONS & IMAGES (1/2) - AI-HUB & MOE -->
    <section class="slide" data-title="4. 실제 데이터 어노테이션 (1/2) · AI-Hub #71855 & 교육부 교과서">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실제 데이터 어노테이션 · 이미지 · 텍스트 (1/2): AI-Hub &amp; 교육부</h2>
      <p class="s-sub">실제 코퍼스에 적재된 AI-Hub #71855 JSON 어노테이션과 교육부 국정 교과서·지도서 실물 추출 데이터입니다.</p>
      <div class="content">
        <div class="grid-2">
          <!-- AI-Hub #71855 (REAL OFFICIAL NIA DATASET SAMPLE & JSON) -->
          <div class="card rose" style="padding:18px 20px;justify-content:space-between;gap:10px;">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
              <div style="display:flex;align-items:center;gap:10px;">
                <div style="background:#FFF;padding:5px 10px;border-radius:8px;border:1px solid #E2E8F0;display:flex;align-items:center;">
                  <img src="{logo_aihub}" style="height:28px;object-fit:contain;" alt="AI-Hub" />
                </div>
                <h3 style="font-size:20px;">AI-Hub #71855 공식 실제 샘플</h3>
              </div>
              <span class="mono-pill">S1_초등_6_국어_IMG_009431</span>
            </div>
            <div style="background:#FFF;border:1px solid #E2E8F0;border-radius:10px;padding:8px;text-align:center;">
              <img src="{img_aihub_table}" style="width:100%;height:175px;object-fit:contain;border-radius:6px;" alt="AI-Hub #71855 실제 원천 이미지(표)" />
              <div style="font-size:12.5px;font-weight:800;color:var(--ink);margin-top:4px;">AI-Hub #71855 실제 원천 이미지 · 초등 6학년 국어 「1. 비유하는 표현」 (class: 이미지(표))</div>
            </div>
            <div class="ex-box dark" style="padding:12px 15px;font-size:13.3px;line-height:1.52;">
              {{<br/>
              &nbsp;&nbsp;"raw_data_info": {{"school": "초등학교", "grade": "6학년", "subject": "국어"}},<br/>
              &nbsp;&nbsp;"source_data_info": {{"2022_achievement_standard": ["<span style="color:#FF7EB6;">[6국05-02] 비유적 표현의 효과에 유의하여 작품을 감상한다.</span>"]}},<br/>
              &nbsp;&nbsp;"learning_data_info": {{"class_name": "이미지(표)", "bounding_box": [[18.95, 46.98, 932.95, 378.98]],<br/>
              &nbsp;&nbsp;&nbsp;&nbsp;"text_qa": "<span style="color:#58C4DD;">비유하는 표현 능력을 기르는 단계는 어떻게 되나요?</span>",<br/>
              &nbsp;&nbsp;&nbsp;&nbsp;"text_an": "<span style="color:#83C167;">우선 비유 표현을 살펴보고 직접 생각·표현한 뒤 낭송회로 실천합니다.</span>"}}<br/>
              }}
            </div>
          </div>

          <!-- MOE 2022 Curriculum & Textbook/Guide -->
          <div class="card indigo" style="padding:18px 20px;justify-content:space-between;gap:10px;">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;">
              <div style="display:flex;align-items:center;gap:10px;">
                <div style="background:#FFF;padding:5px 10px;border-radius:8px;border:1px solid #E2E8F0;display:flex;align-items:center;">
                  <img src="{logo_moe}" style="height:26px;object-fit:contain;" alt="교육부" />
                </div>
                <h3 style="font-size:20px;">교육부 국정 교과서·지도서</h3>
              </div>
              <span class="mono-pill">textbook-moral3-01</span>
            </div>
            <div class="grid-2" style="gap:10px;">
              <div style="background:#FFF;border:1px solid #E2E8F0;border-radius:10px;padding:6px;text-align:center;">
                <img src="{img_moral_p2}" style="width:100%;height:185px;object-fit:contain;border-radius:6px;" alt="도덕3 교과서 본문 페이지" />
                <div style="font-size:12.5px;font-weight:800;color:var(--ink);margin-top:4px;">도덕 3-2 교과서 (생명은 왜 소중할까요?)</div>
              </div>
              <div style="background:#FFF;border:1px solid #E2E8F0;border-radius:10px;padding:6px;text-align:center;">
                <img src="{img_moral_guide}" style="width:100%;height:185px;object-fit:contain;border-radius:6px;" alt="도덕3 교사용 지도서 페이지" />
                <div style="font-size:12.5px;font-weight:800;color:var(--ink);margin-top:4px;">도덕 3-2 교사용 지도서 (단원 취지·지도법)</div>
              </div>
            </div>
            <div class="ex-box dark" style="padding:12px 15px;font-size:13.6px;line-height:1.52;">
              {{<br/>
              &nbsp;&nbsp;"subject": "도덕", "unit": "<span style="color:#58C4DD;">생명을 소중히 여기는 우리</span>", "grade": "3-4",<br/>
              &nbsp;&nbsp;"citation": "교육부 고시 제2022-33호 · 초등 3-2 도덕 국정 교과서",<br/>
              &nbsp;&nbsp;"text": "<span style="color:#83C167;">생명은 왜 소중할까요? 다음 시를 읽고 생명의 소중함을 생각해 봅시다...</span>"<br/>
              }}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 10: ACTUAL DATA ANNOTATIONS & TEXT (2/2) - OPENMATH & KMMLU -->
    <section class="slide" data-title="4. 실제 데이터 어노테이션 (2/2) · OpenMath & KMMLU">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실제 데이터 어노테이션 · 텍스트 (2/2): OpenMath &amp; KMMLU</h2>
      <p class="s-sub">HuggingFace Datasets API로 수집·정규화해 RAG 코퍼스에 실제 적재한 서술형 수학 및 다교과 QA 어노테이션입니다.</p>
      <div class="content">
        <div class="grid-2">
          <!-- OpenMath Korean -->
          <div class="card emerald" style="padding:20px 22px;justify-content:space-between;gap:12px;">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
              <div style="display:flex;align-items:center;gap:10px;">
                <img src="{logo_hf}" style="height:36px;object-fit:contain;" alt="HuggingFace" />
                <div>
                  <h3 style="font-size:20px;">OpenMath Korean (24건 적재)</h3>
                  <div style="font-family:var(--font-mono);font-size:12.5px;color:#047857;">kuotient/orca-math-word-problems-193k-korean</div>
                </div>
              </div>
              <span class="mono-pill">hf-orca-math</span>
            </div>

            <div class="ex-box dark" style="padding:14px 16px;font-size:14.2px;line-height:1.6;">
              {{<br/>
              &nbsp;&nbsp;"id": "hf-orca-math-005", "subject": "수학", "eis": "Iconic-Symbolic",<br/>
              &nbsp;&nbsp;"category": "hf_open_math", "unit": "초등 수학 서술형 문제 해결",<br/>
              &nbsp;&nbsp;"text": "<span style="color:#58C4DD;">문제: 진서의 한 스팬의 길이는 약 12cm입니다. 책장의 짧은 쪽 길이가 두 스팬 정도일 때 몇 cm입니까?</span><br/>
              &nbsp;&nbsp;&nbsp;&nbsp;| <span style="color:#83C167;">풀이 단계: 2스팬 × 12cm/스팬 = 24cm</span>"<br/>
              }}
            </div>

            <div class="ex-box ok" style="padding:12px 16px;">
              <div class="ex-head ok">추가 적재 실례 (hf-orca-math-001 · 순서수 서술형)</div>
              <div class="ex-txt" style="font-size:15px;">
                <strong>문제:</strong> “정국이 5위입니다. 정국보다 결승선을 먼저 통과한 사람의 수는?”<br/>
                <strong>풀이:</strong> “정국이 5위라면 4명이 먼저 통과한 셈입니다.” → <em>활동 2·3 짝 미션 문항으로 활용</em>
              </div>
            </div>
          </div>

          <!-- KMMLU -->
          <div class="card indigo" style="padding:20px 22px;justify-content:space-between;gap:12px;">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
              <div style="display:flex;align-items:center;gap:10px;">
                <img src="{logo_hf}" style="height:36px;object-fit:contain;" alt="HuggingFace" />
                <div>
                  <h3 style="font-size:20px;">KMMLU 다교과 QA (70건 적재)</h3>
                  <div style="font-family:var(--font-mono);font-size:12.5px;color:#3730A3;">HAERAE-HUB/KMMLU (Education·Bio·History·Soc)</div>
                </div>
              </div>
              <span class="mono-pill">hf-kmmlu</span>
            </div>

            <div class="ex-box dark" style="padding:14px 16px;font-size:14.2px;line-height:1.6;">
              {{<br/>
              &nbsp;&nbsp;"id": "hf-kmmlu-educatio-01", "subject": "공통",<br/>
              &nbsp;&nbsp;"source": "HAERAE-HUB/KMMLU (Education)",<br/>
              &nbsp;&nbsp;"text": "[공통 핵심 탐구 개념] <span style="color:#58C4DD;">질문: 항존주의 교육철학에 대한 설명으로 옳은 것은?</span><br/>
              &nbsp;&nbsp;&nbsp;&nbsp;| <span style="color:#83C167;">핵심 개념 정답: 지식이나 진리의 영원성을 강조한다.</span>"<br/>
              }}
            </div>

            <div class="ex-box" style="padding:12px 16px;">
              <div class="ex-head indigo">추가 적재 실례 (hf-kmmlu-korean-h-01 · 사회/역사)</div>
              <div class="ex-txt" style="font-size:15px;">
                <strong>질문:</strong> “노론·소론·남인 두루 등용, 초계문신제·규장각 검서관 시행 왕의 재위 사실은?”<br/>
                <strong>정답:</strong> “신해통공이 시행되었다.” → <em>교육철학·과학·사회·도덕 다교과 지식 기반 확장</em>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 09: EDA (1/2) - FULL-SIZE CHART -->
    <section class="slide" data-title="5. 데이터 엔지니어링 EDA (1/2) · 정량 분석 차트">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">원천 데이터 엔지니어링 EDA (1/2): 정량 진단 차트</h2>
      <p class="s-sub">노이즈 정제 수율(좌), Base 임베딩 교과 간 유사도 중첩 히트맵(중), 청크 길이 분포(우) 실측 결과입니다.</p>
      <div class="content">
        <div class="fig-frame fig-large">
          <img src="{fig1}" alt="엔지니어링 EDA 차트" />
        </div>
        <div class="metric-strip">
          <span><strong>원천 노이즈 제거:</strong> 992구간 중 51건(5.14%) 자동 필터링 → 261개 균형 코퍼스</span>
          <span><strong>교과 중첩 발견:</strong> Base 임베딩 교과 간 유사도 <code>0.80 ~ 0.93</code></span>
          <span><strong>청크 최적화:</strong> 평균 280자 (512-token 안전 구간)</span>
        </div>
      </div>
    </section>

    <!-- SLIDE 10: EDA (2/2) - CONCRETE DISCOVERED SAMPLES -->
    <section class="slide" data-title="5. 데이터 엔지니어링 EDA (2/2) · 실제 발견 사례">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">원천 데이터 엔지니어링 EDA (2/2): 실제 발견 사례 및 대응</h2>
      <p class="s-sub">실제 추출 원문에서 발견한 3가지 데이터 결함을 파이프라인 엔지니어링 설계로 직접 해결했습니다.</p>
      <div class="content">
        <div class="grid-3">
          <div class="card rose" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker">① 원천 PDF 노이즈 실례 (51건 제거)</span>
              <h3>목차·OCR 잔여 텍스트 정제</h3>
              <p>PDF 텍스트 추출 직후 목차 점선, 그림 파일 메타문자, 한글 25자 미만 파편이 대거 혼입됨을 확인하고 정규식 정제기를 적용했습니다.</p>
            </div>
            <div class="ex-box warn">
              <div class="ex-head warn">제거된 실제 노이즈 문장</div>
              <div class="ex-txt"><code>"그림입니다. 원본 그림의 이름: CLP00007..."</code><br/><code>"─── 284 제2부 각론 지도서 ───"</code></div>
            </div>
          </div>

          <div class="card indigo" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker indigo">② Base 임베딩 교과 중첩 (0.80~0.93)</span>
              <h3>Subject Gate + LoRA 필수성 입증</h3>
              <p>사전학습 임베딩만으로는 교육 용어가 비슷해 타 교과 문서가 상위권에 혼입됩니다. 이에 <strong>교과 게이트 + Hard-Negative LoRA</strong>를 도입했습니다.</p>
            </div>
            <div class="ex-box">
              <div class="ex-head indigo">실측 교과 간 코사인 유사도</div>
              <div class="ex-txt"><code>사회 ↔ 공통 : 0.93</code><br/><code>과학 ↔ 공통 : 0.91</code> · <code>수학 ↔ 통합 : 0.87</code></div>
            </div>
          </div>

          <div class="card emerald" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker emerald">③ 512-Token 청크 윈도우 설계</span>
              <h3>문장 절단 없는 의미 단위 보존</h3>
              <p>EmbeddingGemma-2의 512-token 입력 한계에 맞춰 <code>max 420자 / overlap 60자</code> 슬라이딩 윈도우로 단원 취지 문단을 온전히 보존했습니다.</p>
            </div>
            <div class="ex-box ok">
              <div class="ex-head ok">실제 보존 청크 예시</div>
              <div class="ex-txt">도덕3 지도서 1단원 취지 문단(<strong>312자</strong>)이 문장 절단 없이 단일 청크로 인코딩됨</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 11: FEATURE ENGINEERING (1/2) - MULTIMODAL FLATTENING EXAMPLE (REAL AI-HUB #71855) -->
    <section class="slide" data-title="6. Feature Engineering (1/2) · 멀티모달 필드 병합 실례">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">Feature Engineering (1/2): AI-Hub #71855 멀티모달 필드 병합</h2>
      <p class="s-sub">실제 AI-Hub #71855 공식 레코드(<code>S1_초등_6_국어_IMG_009431</code>)의 원천 이미지·HTML 표·성취기준·QA를 단일 검색 청크로 병합합니다.</p>
      <div class="content" style="gap:14px;">
        <div class="card rose" style="padding:18px 22px;">
          <div style="display:grid;grid-template-columns:430px 1fr;gap:20px;align-items:center;">
            <div class="img-showcase" style="padding:10px;background:#FFF;">
              <img src="{img_aihub_table}" style="width:100%;height:195px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;" alt="AI-Hub #71855 실제 원천 표 이미지" />
              <div class="img-cap">AI-Hub #71855 실제 원천 이미지 (bbox: 18.95, 46.98, 932.95, 378.98)</div>
            </div>
            <div style="display:flex;flex-direction:column;gap:10px;font-size:17px;line-height:1.54;">
              <div><strong style="color:var(--rose-deep);">① 2022 성취기준:</strong> <code>[6국05-02]</code> 비유적 표현의 효과에 유의하여 작품을 감상한다.</div>
              <div><strong style="color:var(--rose-deep);">② 클래스·위치:</strong> <code>class_name: "이미지(표)"</code> + Bounding Box 좌표 메타데이터</div>
              <div><strong style="color:var(--rose-deep);">③ HTML 표 정제(<code>text_description</code>):</strong> <code>&lt;table&gt;</code> 태그 제거 → 단원·차시 학습목표(1~9차시) 추출</div>
              <div><strong style="color:var(--rose-deep);">④ QA 쌍(<code>text_qa / text_an</code>):</strong> Q. 비유 표현 능력을 기르는 단계는? → A. 살펴보기→직접 표현→낭송회 실천</div>
            </div>
          </div>
        </div>

        <div style="text-align:center;font-family:var(--font-mono);font-size:17.5px;font-weight:800;color:var(--rose-deep);">
          ▼ HTML Tag Stripping + Multimodal Flattening + Metadata Prefix (aihub_71855.py) ▼
        </div>

        <div class="ex-box dark" style="padding:18px 22px;font-size:15.5px;line-height:1.65;">
          <div style="color:#FF7EB6;font-weight:700;margin-bottom:5px;">[국어 | AI-Hub 71855 | 1. 비유하는 표현 | 6학년 | 구체적 조작기 | Enactive-Iconic]</div>
          <div>[6국05-02] 비유적 표현의 효과에 유의하여 작품을 감상한다. [이미지(표)] 1. 비유하는 표현 · 1~2차시 준비학습 → 3~6차시 기본학습(시 읽기·쓰기) → 7~9차시 시 낭송회 실천학습. Q: 비유하는 표현 능력을 기르는 단계는? A: 비유 표현 살펴보기 → 직접 표현 → 낭송회 실천.</div>
        </div>
      </div>
    </section>

    <!-- SLIDE 12: FEATURE ENGINEERING (2/2) - HARD NEGATIVE & HYBRID FORMULA -->
    <section class="slide" data-title="6. Feature Engineering (2/2) · Hard Negative & 하이브리드 수식">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">Feature Engineering (2/2): Hard Negative 대조학습 실례 &amp; 수식</h2>
      <p class="s-sub">같은 단원의 서로 다른 오개념 문서를 Hard Negative로 배치해 미세한 교육적 차이를 분리 학습합니다.</p>
      <div class="content" style="gap:16px;">
        <div class="ex-box" style="padding:16px 22px;border-width:1.5px;">
          <div class="ex-head indigo" style="font-size:15.5px;">Query (비대칭 Task Prefix 적용)</div>
          <div class="ex-txt" style="font-size:18px;color:var(--ink);"><code>task: search result | query:</code> “2시 55분을 3시 55분으로 잘못 읽는 시침 경계 오류 지도법”</div>
        </div>

        <div class="grid-2">
          <div class="ex-box ok" style="padding:18px 22px;border-width:1.5px;">
            <div class="ex-head ok" style="font-size:16px;margin-bottom:8px;">Positive (+) · 정확히 일치하는 오개념 교정 문서</div>
            <div class="ex-txt" style="font-size:16.5px;line-height:1.6;">
              <code>title: none | text:</code> <strong>[guide-clock-misconception-01]</strong><br/>
              짧은바늘이 3 근처에 있더라도 아직 3을 지나지 않았으므로 2시 영역임을 시침 궤적으로 먼저 확인시킨다.
            </div>
          </div>
          <div class="ex-box warn" style="padding:18px 22px;border-width:1.5px;">
            <div class="ex-head warn" style="font-size:16px;margin-bottom:8px;">Hard Negative (-) · 같은 단원의 다른 오개념 (의도적 난제)</div>
            <div class="ex-txt" style="font-size:16.5px;line-height:1.6;">
              <code>title: none | text:</code> <strong>[guide-clock-misconception-02]</strong><br/>
              긴바늘이 숫자 4를 가리킬 때 ‘2시 4분’으로 읽는 분 눈금 혼동 오류는 5씩 뛰어 세기 모델로 교정한다.
            </div>
          </div>
        </div>

        <div class="formula-box" style="font-size:16px;padding:16px 22px;line-height:1.75;">
          <div><span class="hl">Hybrid + Subject Gate</span> : S(q, d) = 0.75 · cos(E_LoRA(q), E_LoRA(d)) + 0.25 · TFIDF_char(2..4)(q, d),  d.subject ∈ {{resolved_subject, "공통"}}</div>
          <div><span class="hl3">InfoNCE Contrastive</span>  : L = -log [ exp(sim(q, d⁺) / τ) / ( exp(sim(q, d⁺) / τ) + Σ exp(sim(q, d⁻_hard) / τ) ) ],  τ = 0.05</div>
        </div>
      </div>
    </section>

    <!-- SLIDE 13: EXPERIMENT 1 (1/2) - LARGE CHART -->
    <section class="slide" data-title="7. 실험 ① (1/2) · Retriever LoRA 전 vs 후 정량 차트">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ① (1/2): Retriever LoRA 전(Base) vs 후(FT) 정량 비교 차트</h2>
      <p class="s-sub">동일 261개 균형 실원천 코퍼스에서 Base EmbeddingGemma-2와 LoRA 파인튜닝 후 성능을 실측했습니다.</p>
      <div class="content">
        <div class="fig-frame fig-large">
          <img src="{fig2}" alt="Retriever LoRA 전후 정량 비교 차트" />
        </div>
        <div class="metric-strip">
          <span><strong>MRR:</strong> <code>0.681 → 0.938 (+25.6%p)</code></span>
          <span><strong>Recall@5:</strong> <code>0.875 → 1.000</code></span>
          <span><strong>InfoNCE Loss:</strong> <code>3.695 → 0.510 (-86.2%)</code></span>
          <span><strong>분리 마진 Δ:</strong> <code>0.076 → 0.310 (4.10×)</code></span>
        </div>
      </div>
    </section>

    <!-- SLIDE 14: EXPERIMENT 1 (2/2) - KEY ENGINEERING TAKEAWAYS -->
    <section class="slide" data-title="7. 실험 ① (2/2) · Retriever LoRA 정량 분석 요약">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ① (2/2): Retriever LoRA 핵심 성과 분석</h2>
      <p class="s-sub">전체 파라미터의 0.28%만 학습하는 경량 어댑터로 순위 정확도와 오개념 분리력을 크게 끌어올렸습니다.</p>
      <div class="content">
        <div class="grid-3">
          <div class="card indigo" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker indigo">① 순위 정확도 대폭 상승</span>
              <h3>MRR +25.6%p · Recall@5 1.000</h3>
              <p>평가 질의 전원이 Top-5 안에 적중했으며, 대부분 1순위(Rank #1)로 반환되어 LLM 프롬프트의 근거 밀도가 극대화되었습니다.</p>
            </div>
            <div class="ex-box">
              <div class="ex-head indigo">실측 지표 변화</div>
              <div class="ex-txt">Recall@5: <code>0.875 → 1.000</code><br/>MRR: <code>0.681 → 0.938</code><br/>nDCG@5: <code>0.727 → 0.954</code></div>
            </div>
          </div>

          <div class="card rose" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker">② 경량 LoRA 고속 수렴</span>
              <h3>전체 중 0.28%(2.09M)만 학습</h3>
              <p>EmbeddingGemma-2(746.5M)의 text-backbone 96개 Linear 레이어(<code>q/k/v/o_proj</code>)만 Apple M6 MPS로 학습해 10 Epoch 만에 수렴했습니다.</p>
            </div>
            <div class="ex-box">
              <div class="ex-head">학습 효율</div>
              <div class="ex-txt">InfoNCE Loss: <code>3.695 → 0.510 (-86.2%)</code><br/>어댑터 용량: <strong>8.0 MB</strong> (로컬 즉시 서빙)</div>
            </div>
          </div>

          <div class="card emerald" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker emerald">③ 정례·오개념 분리 마진 4.10×</span>
              <h3>Hard-Negative 유사도 강제 억제</h3>
              <p>같은 단원의 유사 오개념 문서와 정답 문서의 코사인 유사도 격차(Δ)를 4.1배 벌려 헷갈리는 교육 이론 오검색을 차단했습니다.</p>
            </div>
            <div class="ex-box ok">
              <div class="ex-head ok">유사도 마진 변화</div>
              <div class="ex-txt">Hard-Neg 유사도: <code>0.701 → 0.166</code><br/>분리 마진 Δ: <code>0.076 → 0.310 (4.10×)</code></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 15: EXPERIMENT 2 (1/2) - FULL-SIZE 2D PCA CHART -->
    <section class="slide" data-title="8. 실험 ② (1/2) · 2D PCA 임베딩 공간 변화">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ② (1/2): LoRA 전 vs 후 임베딩 공간 변화 &amp; 정답–오답 격차(Δ)</h2>
      <p class="s-sub"><strong>구분 격차 Δ = (정답 유사도) − (오답 유사도)</strong>는 오차가 아니라 분리 여유폭으로, <strong>클수록 정답·오답 구분력이 우수</strong>합니다.</p>
      <div class="content">
        <div class="fig-frame fig-large">
          <img src="{fig3}" alt="2D PCA LoRA 전후 임베딩 공간 비교" />
        </div>
        <div class="metric-strip">
          <span><strong>LoRA 전 (좌):</strong> 정답 <code>0.777</code> vs 오답 <code>0.701</code> (격차 Δ=<code>0.076</code> · 문서 오른쪽 밀집→혼동)</span>
          <span><strong>LoRA 후 (우):</strong> 정답 <code>0.476</code> vs 오답 <code>0.166</code> (격차 Δ=<code>0.310</code> · <strong>4.10× 확대</strong> · 주제별 분산)</span>
        </div>
      </div>
    </section>

    <!-- SLIDE 16: EXPERIMENT 2 (2/2) - LARGE QUALITATIVE BEFORE/AFTER EXAMPLES -->
    <section class="slide" data-title="8. 실험 ② (2/2) · 실제 검색 문서 Before vs After 비교">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ② (2/2): 실제 교사 질의 검색 문서 Before vs After 비교</h2>
      <p class="s-sub">임베딩 공간 재배치가 실제 교사 자연어 질의의 Top-1 검색 결과를 어떻게 개선했는지 원문으로 비교했습니다.</p>
      <div class="content" style="gap:16px;">
        {qual_cards_html}
        <div class="card indigo" style="padding:14px 22px;">
          <p style="font-size:17.5px;color:var(--ink);">
            <strong>정성 검증 결론:</strong> LoRA 전에는 유사 키워드의 일반 교육론·성취기준이 1순위로 오검색되었으나, Hard-Negative LoRA 후 <strong>질의 의도에 정확히 부합하는 발달 원리 및 오개념 교정 문서가 Rank #1로 적중</strong>했습니다.
          </p>
        </div>
      </div>
    </section>

    <!-- SLIDE 19: EXPERIMENT 3 (1/3) - 4-AXIS METRIC SCORING CRITERIA & REAL EXAMPLES -->
    <section class="slide" data-title="9. 실험 ③ (1/3) · Magi Critic 4축 채점 기준 & 구체 예시">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ③ (1/3): Magi Critic 4축 메트릭 채점 기준 &amp; 실제 예시</h2>
      <p class="s-sub">Qwen3-4B MLX LoRA 채점과 결정론적 규칙 감사(<code>audit_rules</code>)를 결합해 4개 축(각 1~5점)을 판정합니다.</p>
      <div class="content">
        <div class="grid-2" style="gap:16px;">
          <div class="card indigo" style="padding:18px 20px;gap:10px;">
            <span class="card-kicker indigo">S1 · 성취기준 정합성 (curriculum_alignment)</span>
            <h3 style="font-size:20px;">2022 성취기준·단원 개념·오개념 반영 여부</h3>
            <p style="font-size:15.5px;">국가 교육과정 성취기준과 단원 수준에 맞는지, 대표 오개념 교정 전략이 포함됐는지 채점합니다.</p>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:auto;">
              <div class="ex-box ok" style="padding:10px 12px;">
                <div class="ex-head ok">5점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;"><code>[2수03-01]</code> 명시 + 2시 55분 시침 경계 오개념 기어 연동 교정 포함</div>
              </div>
              <div class="ex-box warn" style="padding:10px 12px;">
                <div class="ex-head warn">1~2점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;">성취기준 누락 · 초2에 중등 수준 <code>30°×시+0.5°×분</code> 각도식/등차수열 도입</div>
              </div>
            </div>
          </div>

          <div class="card rose" style="padding:18px 20px;gap:10px;">
            <span class="card-kicker">S2 · 학습자 발달적합성 (developmental_appropriateness)</span>
            <h3 style="font-size:20px;">초등 구체적 조작기·실생활 탐구 적합도</h3>
            <p style="font-size:15.5px;">추상 공식 암기·강의식이 아닌 실생활 맥락·직접 조작·짝 토의 중심으로 설계됐는지 채점합니다.</p>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:auto;">
              <div class="ex-box ok" style="padding:10px 12px;">
                <div class="ex-head ok">5점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;">등교·급식 시간 맥락에서 모형시계 직접 조작 + 정례/비례 비교 활동</div>
              </div>
              <div class="ex-box warn" style="padding:10px 12px;">
                <div class="ex-head warn">1점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;">교구 조작 없이 칠판에 <code>5×4=20</code> 공식 암기 후 문제지 20문제 풀이</div>
              </div>
            </div>
          </div>

          <div class="card" style="padding:18px 20px;gap:10px;">
            <span class="card-kicker indigo">S3 · 표상 전개 구조 (eis_progression)</span>
            <h3 style="font-size:20px;">작동적(E) → 영상적(I) → 상징적(S) 순차 연결</h3>
            <p style="font-size:15.5px;">실물·교구 조작(E)과 시각 스캐폴딩(I)을 거쳐 기호·언어 정리(S)로 단계적 전환이 이뤄지는지 채점합니다.</p>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:auto;">
              <div class="ex-box ok" style="padding:10px 12px;">
                <div class="ex-head ok">5점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;">모형시계 돌리기(E) → 5분 색띠 시각화(I) → 디지털 시각 표기 연결(S)</div>
              </div>
              <div class="ex-box warn" style="padding:10px 12px;">
                <div class="ex-head warn">1점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;">구체물·그림 단계(E·I)를 모두 건너뛰고 추상 수식·기호 변환으로 직행</div>
              </div>
            </div>
          </div>

          <div class="card emerald" style="padding:18px 20px;gap:10px;">
            <span class="card-kicker emerald">S4 · 수업 구성 완결성 (lesson_format_compliance)</span>
            <h3 style="font-size:20px;">수업안 필수 구조 + 결정론적 감사(<code>audit_rules</code>)</h3>
            <p style="font-size:15.5px;">총 40분·발문 17~18개·목표 3영역·핵심아이디어 평서문·판서 3등분·유의점·평가 3단계를 자동 검증합니다.</p>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:auto;">
              <div class="ex-box ok" style="padding:10px 12px;">
                <div class="ex-head ok">5점 실례</div>
                <div class="ex-txt" style="font-size:14.2px;">40분·발문 17개·3영역 목표·평서문·판서 3등분·유의점 1:1 매칭 완비</div>
              </div>
              <div class="ex-box warn" style="padding:10px 12px;">
                <div class="ex-head warn">1~2점 강제 감점</div>
                <div class="ex-txt" style="font-size:14.2px;">발문 4~5개 · ‘~수 있다’ 혼용 · 유의점/판서 누락 → <code>S4≤2, FAIL</code></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 20: EXPERIMENT 3 (2/3) - CRITIC METRIC & LARGE LOSS CHART -->
    <section class="slide" data-title="9. 실험 ③ (2/3) · Qwen3-4B Critic 학습 곡선 & 품질 비교">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ③ (2/3): Qwen3-4B MLX LoRA Critic 학습 곡선 &amp; 3-Way 비교</h2>
      <p class="s-sub">4축 루브릭 데이터로 Apple M6 MLX LoRA를 학습해 Train/Val Loss 수렴과 3-Way 품질 향상을 실측했습니다.</p>
      <div class="content" style="gap:12px;">
        <div class="formula-box" style="font-size:16px;padding:12px 20px;">
          <div><span class="hl2">4-Axis Metric (1~5점)</span>: <span class="hl">S₁ 성취기준 정합성</span> · <span class="hl">S₂ 발달적합성</span> · <span class="hl">S₃ 표상 전개(EIS)</span> · <span class="hl">S₄ 수업 완결성</span>  |  <span class="hl3">PASS: 평균 ≥ 4.0 &amp; 감사 통과</span></div>
        </div>
        <div class="fig-frame" style="flex:1;padding:10px;">
          <img src="{fig4}" alt="Qwen3-4B MLX LoRA Loss 수렴 및 3-Way 품질 비교" style="max-height:475px;" />
        </div>
      </div>
    </section>

    <!-- SLIDE 21: EXPERIMENT 3 (3/3) - LARGE ACTUAL CRITIC JSON EXAMPLES -->
    <section class="slide" data-title="9. 실험 ③ (3/3) · Critic 실제 채점 JSON (FAIL → PASS)">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">실험 ③ (3/3): Qwen3-4B Critic 실제 채점 예시 (FAIL → PASS)</h2>
      <p class="s-sub">결함 초안을 1.75점으로 기각하고 구체적 교정 피드백을 생성해 최종 5.00 PASS로 끌어올린 실제 JSON 출력입니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker">실제 Critic 출력 · 결함 초안 (Zero-shot, FAIL)</span>
              <h3>평균 1.75 / 5.0 → 자동 교정 루프 진입</h3>
              <p>추상 공식 암기 위주 초안에 대해 <code>S2 발달적합성(1점)</code>과 <code>S3 표상 전개(1점)</code> 결함을 정확히 포착해 구체적 수정 지시를 반환합니다.</p>
            </div>
            <div class="ex-box dark" style="padding:18px 20px;font-size:15.5px;line-height:1.7;">
              {{<br/>
              &nbsp;&nbsp;"scores": {{"S1": 3, "S2": 1, "S3": 1, "S4": 2}},<br/>
              &nbsp;&nbsp;"overall": <span style="color:#FCA5A5;font-weight:700;">1.75</span>, "passed": <span style="color:#FCA5A5;font-weight:700;">false</span>,<br/>
              &nbsp;&nbsp;"feedback": [<br/>
              &nbsp;&nbsp;&nbsp;&nbsp;"추상 공식 암기 대신 구체 조작·시각 스캐폴딩을 우선 배치하세요."<br/>
              &nbsp;&nbsp;]<br/>
              }}
            </div>
          </div>

          <div class="card emerald" style="justify-content:space-between;">
            <div style="display:flex;flex-direction:column;gap:12px;">
              <span class="card-kicker emerald">실제 Critic 출력 · 하네스 교정본 (PASS)</span>
              <h3>평균 5.00 / 5.0 → 최종 산출물 발행</h3>
              <p>Train Loss <code>1.978 → 0.065</code>, Val Loss <code>3.895 → 1.383 (-64.5%)</code>으로 수렴한 Critic이 교정본의 4축 기준 충족을 최종 승인합니다.</p>
            </div>
            <div class="ex-box dark" style="padding:18px 20px;font-size:15.5px;line-height:1.7;">
              {{<br/>
              &nbsp;&nbsp;"scores": {{"S1": 5, "S2": 5, "S3": 5, "S4": 5}},<br/>
              &nbsp;&nbsp;"overall": <span style="color:#86EFAC;font-weight:700;">5.00</span>, "passed": <span style="color:#86EFAC;font-weight:700;">true</span>,<br/>
              &nbsp;&nbsp;"feedback": [<br/>
              &nbsp;&nbsp;&nbsp;&nbsp;"성취기준·구체적 조작기·수업 구성 완결성 기준을 모두 충족함."<br/>
              &nbsp;&nbsp;]<br/>
              }}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 19: E2E DEMO VIDEO WITH LARGE OUTPUT PREVIEWS -->
    <section class="slide" data-title="10. E2E 실행 동영상 시연" data-demo-slide="1">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">EVA-Magi 전 교과 E2E 실행 시연 동영상</h2>
      <p class="s-sub">자연어 입력부터 Mac M6 RAG·DeepSeek 4.1·Qwen3-4B 5.0 PASS, 학생용 수업발표자료, 4쪽 A4 HWP 수업안까지의 실제 실행 녹화입니다.</p>
      <div class="content">
        <div class="grid-12" style="grid-template-columns:1.28fr 0.72fr;">
          <div class="video-shell" id="video-dropzone">
            <video id="demo-video" controls muted playsinline preload="auto">
              <source src="demo.mp4" type="video/mp4" />
            </video>
            <div class="video-placeholder" id="video-placeholder" style="display:none;">
              <div style="font-size:42px;">🎬</div>
              <div style="font-size:18px;font-weight:800;">시연 영상 불러오기 (<code>docs/demo.mp4</code>)</div>
              <button class="video-btn" type="button" onclick="document.getElementById('video-picker').click()">📁 로컬 영상 선택</button>
              <input type="file" id="video-picker" accept="video/*" style="display:none" onchange="loadLocalVideo(this.files[0])" />
            </div>
          </div>

          <div style="display:flex;flex-direction:column;gap:14px;">
            <div class="card" style="padding:16px 20px;">
              <span class="card-kicker">실제 49초 E2E 시연 구성</span>
              <ul style="font-size:15px;gap:7px;">
                <li><strong>① 자연어 입력 · 실시간 실행:</strong> 초2 시계 경계 오개념 요청 → M6 + DeepSeek 4.1 <code>5.0 PASS</code></li>
                <li><strong>② 학생용 수업발표자료:</strong> 표지 → 생각 열기 → 배움순서 → 3D/2D 시계 조작·타이머 → 자기점검</li>
                <li><strong>③ 4쪽 A4 HWP &amp; RAG·벤치마크:</strong> 표지·개요·활동 1~3·판서·배움확인 스크롤 &amp; 근거·점수 확인</li>
              </ul>
            </div>
            <div class="grid-2" style="gap:10px;flex:1;">
              <div class="img-showcase" style="padding:8px;justify-content:space-between;">
                <img src="{img_slide_3d}" style="width:100%;height:175px;object-fit:contain;border-radius:8px;border:1px solid #E2E8F0;background:#FAF6EE;" alt="생성 발표자료 실물" />
                <div class="img-cap" style="font-size:13.5px;">생성 수업발표자료</div>
              </div>
              <div class="img-showcase" style="padding:8px;justify-content:space-between;">
                <img src="{img_hwp_body}" style="width:100%;height:175px;object-fit:cover;object-position:top;border-radius:8px;border:1px solid #E2E8F0;" alt="생성 HWP 수업안 실물" />
                <div class="img-cap" style="font-size:13.5px;">생성 A4 HWP 수업안</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 20: LIMITATIONS & IMPACT -->
    <section class="slide" data-title="11. 보완할 점 및 기대효과">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
      <h2 class="s-title">보완할 점 및 기대효과</h2>
      <p class="s-sub">현 시점의 구체적 고도화 과제와 교육 현장 도입 시 기대되는 실질적 변화입니다.</p>
      <div class="content">
        <div class="grid-2">
          <div class="card rose" style="gap:14px;">
            <span class="card-kicker">보완할 점</span>
            <h3>구체적 후속 고도화 과제</h3>
            <ul style="gap:14px;">
              <li><strong>대용량 전 교과 원천 확장:</strong> 현재 261개 균형 코퍼스에서 <code>AIHUB_APIKEY</code> 기반 <strong>AI-Hub #71855 풀셋(87만건)</strong>과 국어·과학·영어 전 학년 국정 교과서·지도서 추가 적재.</li>
              <li><strong>현직 교사 평가 기반 Critic 확장:</strong> 현재 12개 정제 루브릭 쌍으로 학습된 MLX Critic을 현직 교사 검수 200+쌍으로 확장해 세부 피드백 정밀도 고도화.</li>
              <li><strong>HOP 커스텀 서식 자동 인식:</strong> 학교별 HWP 템플릿(글꼴·표 여백·결재란)을 자동 파싱해 직접 <code>.hwp/.hwpx</code> 바이너리로 내보내는 기능 고도화.</li>
            </ul>
          </div>
          <div class="card emerald" style="gap:14px;">
            <span class="card-kicker emerald">기대효과</span>
            <h3>교육 현장 및 기술적 파급 효과</h3>
            <ul style="gap:14px;">
              <li><strong>교사 수업 준비 시간 혁신:</strong> 기존 2~3시간 걸리던 교육과정 검토·수업안 문서 작성·발표자료 제작을 <strong>단일 자연어 입력(~20초)</strong>으로 단축.</li>
              <li><strong>수업 설계 신뢰도·일관성 확보:</strong> 2022 성취기준·교육론 RAG 근거와 4축 메트릭 하네싱으로 환각을 억제하고 발달단계에 맞는 품질 보장.</li>
              <li><strong>개인정보 안전한 온프레미스 AI:</strong> 대형 클라우드 GPU 없이 Apple Silicon 로컬 머신과 경량 LoRA(8MB/28MB)만으로 운영 가능한 에듀테크 모델 실증.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- SLIDE 21: REFERENCES (AI / ML ONLY) -->
    <section class="slide" data-title="12. 참고문헌 (AI/ML)">
      <div class="slide-top"><span class="slide-idx">__IDX__</span></div>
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
"""

    total_slides = slides_html.count("__IDX__")
    counter = {"n": 0}

    def _replace_idx(_m: re.Match[str]) -> str:
        counter["n"] += 1
        return f"{counter['n']:02d} / {total_slides:02d}"

    slides_html = re.sub(r"__IDX__", _replace_idx, slides_html)
    init_pct = round(100.0 / total_slides, 2)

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
      --glass: rgba(255, 255, 255, 0.90);
      --border: rgba(235, 178, 203, 0.58);
      --ink: #1A1D24;
      --ink-2: #334155;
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
      padding: 28px 48px 62px 48px;
    }}
    .slide.active {{ display: flex; }}

    .slide-top {{
      display: flex; align-items: center; justify-content: flex-end;
      margin-bottom: 2px; flex-shrink: 0;
    }}
    .slide-idx {{ font-family: var(--font-mono); font-size: 14px; font-weight: 700; color: var(--ink-3); }}

    h1.hero-title {{
      font-size: 68px; font-weight: 900; line-height: 1.12; letter-spacing: -0.03em;
      background: linear-gradient(95deg, #1A1D24 0%, #9D174D 54%, #635BFF 100%);
      -webkit-background-clip: text; -webkit-text-fill-color: transparent;
      margin-bottom: 24px;
    }}
    .hero-flow {{
      display: flex; align-items: center; gap: 14px; flex-wrap: wrap; margin-top: 30px;
    }}
    .flow-node {{
      padding: 15px 22px; border-radius: 14px;
      background: rgba(255, 255, 255, 0.94); border: 1.5px solid var(--border);
      font-size: 18px; font-weight: 800; color: var(--ink);
      box-shadow: 0 10px 24px -14px rgba(229, 110, 148, 0.32);
    }}
    .flow-node.accent {{
      border-color: rgba(99, 91, 255, 0.48);
      background: linear-gradient(135deg, #FFF5F9, #EEF2FF);
      color: #312E81;
    }}
    .flow-arrow {{ font-family: var(--font-mono); font-size: 24px; font-weight: 800; color: var(--rose); }}

    h2.s-title {{
      font-size: 36px; font-weight: 850; letter-spacing: -0.025em; color: var(--ink);
      margin-bottom: 6px; line-height: 1.18;
    }}
    p.s-sub {{ font-size: 18.5px; color: var(--ink-2); margin-bottom: 16px; line-height: 1.48; }}

    .content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 16px; min-height: 0; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; align-items: stretch; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; align-items: stretch; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; align-items: stretch; }}
    .grid-12 {{ display: grid; grid-template-columns: 1.12fr 0.88fr; gap: 20px; align-items: stretch; }}

    .card {{
      background: var(--glass); backdrop-filter: blur(16px);
      border: 1.4px solid var(--border); border-radius: 18px;
      padding: 22px 24px;
      box-shadow: 0 10px 28px -14px rgba(229, 110, 148, 0.2), 0 2px 6px rgba(26, 29, 36, 0.03);
      display: flex; flex-direction: column; gap: 12px;
    }}
    .card.indigo {{ border-color: rgba(99, 91, 255, 0.38); background: rgba(248, 249, 255, 0.94); }}
    .card.emerald {{ border-color: rgba(16, 185, 129, 0.38); background: rgba(240, 253, 244, 0.94); }}
    .card.rose {{ border-color: rgba(229, 110, 148, 0.48); background: rgba(255, 245, 249, 0.95); }}

    .card-kicker {{ font-family: var(--font-mono); font-size: 14.5px; font-weight: 800; color: var(--rose-deep); }}
    .card-kicker.indigo {{ color: #3730A3; }}
    .card-kicker.emerald {{ color: #047857; }}

    .card h3 {{ font-size: 23px; font-weight: 850; color: var(--ink); letter-spacing: -0.018em; line-height: 1.28; }}
    .card p, .card li {{ font-size: 17.8px; color: var(--ink-2); line-height: 1.56; }}
    .card ul {{ padding-left: 20px; display: flex; flex-direction: column; gap: 10px; }}

    code {{
      font-family: var(--font-mono); font-size: 0.92em;
      background: rgba(99, 91, 255, 0.08); color: #3730A3;
      padding: 1px 6px; border-radius: 5px;
    }}
    .ex-box.dark code {{ background: transparent; color: inherit; padding: 0; }}

    /* Concrete Example Callout & Large Image Showcase */
    .ex-box {{
      border-radius: 12px; padding: 14px 16px; font-size: 16px; line-height: 1.54;
      border: 1.2px solid rgba(235, 178, 203, 0.55); background: #FFFFFF; color: var(--ink);
    }}
    .ex-box.warn {{ background: #FFFBEB; border-color: #FCD34D; }}
    .ex-box.ok {{ background: #ECFDF5; border-color: #6EE7B7; }}
    .ex-box.dark {{
      background: #141726; border-color: rgba(99, 91, 255, 0.45); color: #F1F5F9;
      font-family: var(--font-mono); font-size: 15px; line-height: 1.62;
    }}
    .ex-head {{ font-size: 14.5px; font-weight: 850; margin-bottom: 5px; color: var(--rose-deep); }}
    .ex-head.warn {{ color: #B45309; }}
    .ex-head.ok {{ color: #047857; }}
    .ex-head.indigo {{ color: #3730A3; }}
    .ex-txt {{ font-size: 15.8px; color: var(--ink-2); line-height: 1.54; }}

    .img-showcase {{
      background: rgba(255, 255, 255, 0.94); border: 1.4px solid var(--border);
      border-radius: 14px; padding: 12px; display: flex; flex-direction: column; gap: 8px;
      box-shadow: 0 8px 22px -12px rgba(15, 23, 42, 0.16);
    }}
    .img-cap {{ font-size: 14.5px; font-weight: 800; color: var(--ink); text-align: center; }}

    .mono-pill {{
      font-family: var(--font-mono); font-size: 13.5px; font-weight: 800;
      padding: 4px 12px; border-radius: 999px; background: var(--indigo-soft); color: #3730A3;
      white-space: nowrap;
    }}

    table.data-tbl {{
      width: 100%; border-collapse: collapse; font-size: 17px;
      background: rgba(255,255,255,0.94); border-radius: 16px; overflow: hidden;
      border: 1.4px solid var(--border);
    }}
    table.data-tbl th, table.data-tbl td {{
      padding: 16px 18px; text-align: left; border-bottom: 1px solid rgba(235, 178, 203, 0.4);
      vertical-align: top; line-height: 1.55;
    }}
    table.data-tbl th {{
      background: linear-gradient(90deg, #FFF0F5, #EEF2FF);
      font-weight: 850; color: var(--ink); font-size: 17.5px;
    }}
    table.data-tbl tr:last-child td {{ border-bottom: none; }}

    .fig-frame {{
      background: #FFFFFF; border: 1.5px solid var(--border); border-radius: 16px;
      padding: 12px; box-shadow: 0 12px 32px -12px rgba(99, 91, 255, 0.16);
      display: flex; align-items: center; justify-content: center; overflow: hidden;
    }}
    .fig-frame img {{ max-width: 100%; max-height: 525px; object-fit: contain; display: block; }}
    .fig-frame.fig-large {{ flex: 1; }}
    .fig-frame.fig-large img {{ max-height: 530px; width: 100%; }}

    .metric-strip {{
      display: flex; align-items: center; justify-content: space-around; flex-wrap: wrap; gap: 14px;
      background: rgba(255, 255, 255, 0.94); border: 1.4px solid var(--border); border-radius: 14px;
      padding: 12px 20px; font-size: 16.5px; color: var(--ink);
    }}

    .formula-box {{
      font-family: var(--font-mono); font-size: 15.5px; font-weight: 600;
      padding: 14px 20px; border-radius: 14px;
      background: #141726; color: #F8FAFC; line-height: 1.65;
      border: 1.2px solid rgba(99, 91, 255, 0.42);
    }}
    .formula-box .hl {{ color: #FF7EB6; }}
    .formula-box .hl2 {{ color: #58C4DD; }}
    .formula-box .hl3 {{ color: #83C167; }}

    /* Pure-Black Manim / KGW Paper-Style Architecture Diagram (Slide 6) */
    .stage-3b1b {{
      background: #000000; border-radius: 14px;
      border: 1px solid #262A34;
      box-shadow: 0 22px 54px -18px rgba(0, 0, 0, 0.72);
      overflow: hidden; position: relative;
      display: flex; flex-direction: column;
    }}
    .manim-wrap {{
      position: relative; width: 100%; height: 558px; background: #000000;
    }}
    #arch-svg {{ width: 100%; height: 100%; display: block; }}
    .m-box {{ fill: #000000; stroke: #E2E8F0; stroke-width: 1.8; }}
    .m-box.orange {{ stroke: #D99B58; }}
    .m-box.green {{ stroke: #6DA35C; }}
    .m-box.cyan {{ stroke: #58B8D0; }}
    .m-box.coral {{ stroke: #D15B4E; }}
    .m-title {{ fill: #F8FAFC; font-family: var(--font-sans); font-size: 16px; font-weight: 800; text-anchor: middle; }}
    .m-sub {{ fill: #CBD5E1; font-family: var(--font-mono); font-size: 12.5px; font-weight: 500; text-anchor: middle; }}
    .m-edge {{ fill: none; stroke: #CBD5E1; stroke-width: 1.8; }}
    .m-edge.orange {{ stroke: #D99B58; }}
    .m-edge.green {{ stroke: #6DA35C; }}
    .m-edge.coral {{ stroke: #D15B4E; stroke-dasharray: 6 5; }}
    .m-edge.cyan {{ stroke: #58B8D0; }}
    .m-tile {{ stroke: #E2E8F0; stroke-width: 1.1; }}
    .m-group {{ transition: opacity 0.25s ease; }}
    .m-group.dim {{ opacity: 0.16; }}
    .m-pulse {{ opacity: 0.95; }}
    .nn-footer-bar {{
      display: flex; align-items: center; justify-content: space-between;
      padding: 10px 20px; background: #080A0F; border-top: 1px solid #1E222D;
    }}
    .nn-legend {{ display: flex; align-items: center; gap: 18px; font-size: 13.5px; color: #E2E8F0; font-weight: 600; }}
    .leg-dot {{ display: inline-block; width: 18px; height: 3px; border-radius: 2px; margin-right: 6px; vertical-align: middle; }}
    .b1b-btns {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    .b1b-btn {{
      padding: 6px 14px; border-radius: 999px;
      border: 1px solid #2C3344; background: #11151E; color: #E2E8F0;
      font-size: 13px; font-weight: 700; cursor: pointer; transition: all 0.15s ease;
    }}
    .b1b-btn:hover, .b1b-btn.active {{
      background: #1B283A; color: #FFFFFF; border-color: #58B8D0;
    }}

    /* Intro Cropped Video Frame (Slide 2) & Chat Bubbles (Slide 3) */
    .chat-wrap {{ display: flex; flex-direction: column; gap: 9px; }}
    .chat-bubble {{
      padding: 10px 15px; border-radius: 14px; font-size: 16.5px; line-height: 1.48;
      max-width: 92%; font-weight: 600; color: var(--ink);
    }}
    .chat-bubble.left {{
      align-self: flex-start; background: #FFF1F2; border: 1.2px solid #FDA4AF; border-bottom-left-radius: 4px;
    }}
    .chat-bubble.right {{
      align-self: flex-end; background: #EEF2FF; border: 1.2px solid #A5B4FC; border-bottom-right-radius: 4px;
    }}
    .chat-who {{
      display: block; font-size: 12.5px; font-weight: 800; margin-bottom: 2px; color: var(--rose-deep);
    }}
    .chat-bubble.right .chat-who {{ color: #3730A3; }}

    .intro-video-frame {{
      width: 500px; height: 500px; max-width: 100%;
      border-radius: 22px; overflow: hidden; background: #000000;
      border: 2.5px solid rgba(229, 110, 148, 0.55);
      box-shadow: 0 24px 56px -16px rgba(26, 29, 36, 0.35), 0 0 0 6px rgba(255, 255, 255, 0.6);
      display: flex; align-items: center; justify-content: center;
    }}
    .intro-video-frame video {{
      width: 100%; height: 100%; object-fit: cover; display: block;
    }}

    /* Video Slot (Slide 22) */
    .video-shell {{
      background: #14121D; border-radius: 16px; border: 2px solid rgba(229, 110, 148, 0.58);
      overflow: hidden; display: flex; flex-direction: column; align-items: center; justify-content: center;
      min-height: 500px; position: relative;
      box-shadow: 0 18px 42px -14px rgba(20, 18, 29, 0.45);
    }}
    .video-shell video {{ width: 100%; height: 100%; max-height: 540px; object-fit: contain; display: block; background: #000; }}
    .video-placeholder {{
      text-align: center; color: #F8FAFC; padding: 28px; display: flex; flex-direction: column; align-items: center; gap: 16px;
    }}
    .video-btn {{
      padding: 11px 20px; border-radius: 12px; border: none; cursor: pointer;
      background: linear-gradient(90deg, #E56E94, #635BFF); color: #fff;
      font-weight: 800; font-size: 15.5px;
    }}
    .video-btn.secondary {{ background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.3); }}

    .ref-list {{ display: flex; flex-direction: column; gap: 10px; list-style: none; }}
    .ref-list li {{
      background: rgba(255,255,255,0.94); border: 1.2px solid var(--border);
      border-radius: 12px; padding: 12px 18px; font-size: 16px; color: var(--ink-2); line-height: 1.48;
      display: flex; justify-content: space-between; align-items: center; gap: 16px;
    }}
    .ref-list strong {{ color: var(--ink); }}
    .ref-use {{
      font-family: var(--font-mono); font-size: 13.5px; font-weight: 700;
      padding: 5px 12px; border-radius: 8px; background: var(--rose-soft); color: var(--rose-deep);
      white-space: nowrap; flex-shrink: 0;
    }}

    .nav-bar {{
      position: absolute; bottom: 12px; left: 50%; transform: translateX(-50%); z-index: 30;
      display: flex; align-items: center; gap: 10px;
      padding: 5px 16px; border-radius: 999px;
      background: rgba(255, 255, 255, 0.94); backdrop-filter: blur(16px);
      border: 1.2px solid var(--border);
      box-shadow: 0 8px 24px rgba(229, 110, 148, 0.22);
    }}
    .nav-bar button {{
      padding: 6px 14px; border-radius: 999px; border: 1px solid var(--border);
      background: #FFF7F9; color: var(--ink); font-size: 13.5px; font-weight: 700; cursor: pointer;
    }}
    .nav-bar button:hover {{ background: var(--rose-soft); color: var(--rose-deep); }}
    #counter {{ font-family: var(--font-mono); font-size: 13.5px; font-weight: 800; color: var(--ink); min-width: 70px; text-align: center; }}

    #toc-modal {{
      position: absolute; inset: 0; z-index: 60; background: rgba(20, 18, 29, 0.65);
      backdrop-filter: blur(8px); display: none; align-items: center; justify-content: center;
    }}
    #toc-modal.open {{ display: flex; }}
    .toc-box {{
      width: 1180px; max-height: 720px; overflow-y: auto; background: #FFFFFF;
      border-radius: 20px; padding: 24px 28px; border: 1.5px solid var(--border);
    }}
    .toc-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }}
    .toc-item {{
      padding: 11px 14px; border-radius: 12px; border: 1px solid var(--border);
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
    <div id="progress" style="width: {init_pct}%"></div>
{slides_html}
    <nav class="nav-bar">
      <button type="button" onclick="prevSlide()">◀ 이전</button>
      <span id="counter">1 / {total_slides}</span>
      <button type="button" onclick="nextSlide()">다음 ▶</button>
      <button type="button" onclick="toggleToc()">📋 목차</button>
      <button type="button" onclick="toggleFs()">⛶ 전체화면</button>
    </nav>

    <div id="toc-modal" onclick="if(event.target===this) toggleToc()">
      <div class="toc-box">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <h3 style="font-size:22px;font-weight:850;">EVA-Magi 발표자료 목차 ({total_slides} Slides)</h3>
          <button type="button" class="video-btn" style="padding:7px 16px;font-size:14px;" onclick="toggleToc()">닫기</button>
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

    const introVid = document.getElementById("intro-video");
    const vid = document.getElementById("demo-video");
    const ph = document.getElementById("video-placeholder");

    function syncSlideVideos() {{
      if (introVid) {{
        const isIntro = slides[idx] && slides[idx].dataset.introSlide === "1";
        if (isIntro) {{
          introVid.play().catch(() => {{}});
        }} else {{
          introVid.pause();
        }}
      }}
      if (vid) {{
        const isDemo = slides[idx] && slides[idx].dataset.demoSlide === "1";
        if (isDemo) {{
          vid.play().catch(() => {{}});
        }} else {{
          vid.pause();
        }}
      }}
    }}

    function toggleIntroMute() {{
      if (!introVid) return;
      introVid.muted = !introVid.muted;
      if (!introVid.muted) introVid.play().catch(() => {{}});
      const btn = document.getElementById("intro-mute-btn");
      if (btn) btn.textContent = introVid.muted ? "🔊 소리 켜기" : "🔇 음소거";
    }}

    function restartIntroVideo() {{
      if (!introVid) return;
      introVid.currentTime = 0;
      introVid.play().catch(() => {{}});
    }}

    function renderSlide() {{
      slides.forEach((el, i) => el.classList.toggle("active", i === idx));
      document.getElementById("counter").textContent = `${{idx + 1}} / ${{slides.length}}`;
      document.getElementById("progress").style.width = `${{((idx + 1) / slides.length) * 100}}%`;
      buildToc();
      syncSlideVideos();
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
        div.innerHTML = `<div style="font-family:var(--font-mono);font-size:12px;color:#BE185D;font-weight:700;">SLIDE ${{String(i + 1).padStart(2, "0")}}</div><div style="font-size:14.5px;font-weight:700;margin-top:3px;">${{s.dataset.title || ""}}</div>`;
        div.onclick = () => {{ idx = i; renderSlide(); toggleToc(); }};
        grid.appendChild(div);
      }});
    }}

    function setArchFocus(mode, btn) {{
      document.querySelectorAll(".b1b-btn").forEach((b) => b.classList.remove("active"));
      if (btn) btn.classList.add("active");
      document.querySelectorAll("#arch-svg .m-group").forEach((g) => {{
        const grp = g.getAttribute("data-group");
        g.classList.toggle("dim", mode !== "all" && grp !== mode);
      }});
    }}

    if (vid) {{
      vid.addEventListener("error", () => {{ vid.style.display = "none"; if (ph) ph.style.display = "flex"; }});
      vid.addEventListener("loadeddata", () => {{ vid.style.display = "block"; if (ph) ph.style.display = "none"; }});
    }}
    function loadLocalVideo(file) {{
      if (!file || !vid) return;
      vid.src = URL.createObjectURL(file);
      vid.style.display = "block";
      if (ph) ph.style.display = "none";
      vid.play().catch(() => {{}});
    }}
    const dz = document.getElementById("video-dropzone");
    dz.addEventListener("dragover", (e) => {{ e.preventDefault(); dz.style.borderColor = "#635BFF"; }});
    dz.addEventListener("dragleave", () => {{ dz.style.borderColor = "rgba(229, 110, 148, 0.58)"; }});
    dz.addEventListener("drop", (e) => {{
      e.preventDefault();
      dz.style.borderColor = "rgba(229, 110, 148, 0.58)";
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
    print(f"Built EVA-Magi large-type {total_slides}-slide deck: {OUT_HTML} ({OUT_HTML.stat().st_size // 1024} KB)")
    return OUT_HTML


if __name__ == "__main__":
    build_presentation()
