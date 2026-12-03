# EduHarness Math

초등 1~2학년 수학(핵심 프로토타입 단원: **시계 보기와 규칙 찾기**)을 위한 **교육철학·지도서 특화 FT-RAG + FT-Critic 하네스 기반 배움중심수업안 및 p5.js 인터랙티브 발표자료 생성 에이전트**.

## Core Architecture
1. **Pillar 1 — 검증된 교육론·2022 교육과정·AI-Hub 71855 3-Stage RAG & Retriever FT**
   - 코퍼스: 1차 원전 교육론(피아제·브루너 EIS·비고츠키 ZPD·딘즈·스켐프·프로이덴탈 RME·반 힐레) + 2022 개정 성취기준 + **AI-Hub 71855(교과 단계별 교과 데이터)** + 현장 지도서 오개념 (`src/edu_harness/rag/aihub_71855.py`)
   - 3-Stage 전략: Metadata Gate → Contrastive FT Dense + Lexical Hybrid → Provenance Trust & Diversity Reranking
   - Contrastive 학습: `src/edu_harness/ml/train_retriever_lora.py` (`google/embeddinggemma-2` 또는 `BAAI/bge-m3` LoRA) 및 CPU InfoNCE 어댑터 (`Recall@5: 0.8750→1.0000`, `MRR: 0.6979→0.9062`)
2. **Pillar 2 — HWP 규범 엄격 하네스 & Critic FT + A4 PDF 출력**
   - 현장 HWP 메모 규칙(핵심 아이디어 평서문, 총 40분, 저학년 발문 17~18개, 예상 반응 2개+, 유의점 매칭, 판서 3등분, 배움 확인 우수·수행·노력 3단계) 강제 및 표지/본문 A4 PDF 출력 (`POST /api/lesson-plan/pdf`)
   - 학습/추론: `src/edu_harness/ml/train_critic_qlora.py` (`Qwen3-4B` 4-bit QLoRA / MLX) + `PedagogicalCritic`
3. **Pillar 3 — Critic-Guided Refinement Harness & 3-Way Benchmark**
   - `LessonPlanner → FT-RAG → Draft → Critic Refine Loop → HWP PDF + 3D/2D p5.js 슬라이드`
   - 3-Way 비교: Zero-shot `2.50` → Base RAG `3.25` → Harness `4.00` (HWP 100%)
4. **Processing (p5.js 3D WEBGL & 2D) 1440×900 파스텔 수업 발표자료**
   - 표지 → 배움 열기 → 배움 목표·순서 → [활동 1] **3D WEBGL** 기어 시계/입체 블록 → [활동 2] 2D 정밀 조작 → [활동 3] 오개념 타파 미션 → 배움 정리·판서 3등분 (`src/edu_harness/slides/static/widgets.js`, `renderer.py`)

## Quickstart

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 테스트 & 타입/린트 검증
pytest -v
mypy src tests

# ML 정량 벤치마크 실행
python -m edu_harness.ml.run_benchmarks

# 웹 프로토타입 실행
uvicorn edu_harness.web.app:app --reload --port 7860
```

## GPU / Apple Silicon Fine-Tuning (Colab & M-series 32GB)

```bash
pip install -e ".[ml]"

# 1) Retriever LoRA Contrastive FT (google/embeddinggemma-2 / BAAI/bge-m3)
python -m edu_harness.ml.train_retriever_lora \
  --model-name google/embeddinggemma-2 \
  --mrl-dim 256 --epochs 8

# 2) Pedagogical Critic QLoRA FT (Qwen3-4B / Gemma-3-4B)
python -m edu_harness.ml.train_critic_qlora \
  --model-name Qwen/Qwen3-4B-Instruct-2507 \
  --epochs 5
```

## Hugging Face Spaces Deployment
- Docker Space 생성 후 본 레포지토리(`Dockerfile`, `requirements.txt`)를 그대로 푸시하면 포트 `7860`에서 자동 서빙됩니다.
- 선택적으로 `OPENAI_API_KEY` 환경변수를 설정하면 실시간 LLM 생성 모드로 동작하며, 미설정 시에도 RAG 근거 기반 `GroundedPedagogicalSynthesizer`로 전체 하네스와 p5.js 슬라이드를 시연할 수 있습니다.

자세한 기획은 [docs/PRD.md](docs/PRD.md), 현재 구현 현황 및 Mac mini 연동·배포 계획은 [docs/DEPLOYMENT_PLAN.md](docs/DEPLOYMENT_PLAN.md) 참고.
