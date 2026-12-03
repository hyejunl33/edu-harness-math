# EduHarness Math · 구현 현황 및 Mac mini(Apple Silicon 32GB) 연동·최종 배포 계획서

본 문서는 현재까지 구현·검증된 범위와, 추후 **Mac mini(Apple Silicon 32GB)** 환경에서 실제 오픈소스 모델(`google/embeddinggemma-2`, `Qwen3-4B`)을 파인튜닝·연동한 뒤 **외부 프로토타입(Hugging Face Spaces)** 으로 최종 배포하기까지의 전체 실행 계획을 정리한다.

---

## 1. 현재 구현 현황 요약 (Implemented & Verified)

현재 저장소(`hyejunl33/edu-harness-math`, `main`)에는 **초등 1~2학년 수학(시계 보기와 규칙 찾기)** 대상 End-to-End 파이프라인이 **로컬 CPU/웹 서버에서 즉시 실행·검증 가능한 상태**로 구현되어 있다.

| 영역 | 구현된 모듈 | 현재 동작 방식 (로컬 CPU 검증 완료) | 비고 |
|---|---|---|---|
| **배움중심수업안·슬라이드 스키마** | `src/edu_harness/schemas/lesson_plan.py`<br>`src/edu_harness/schemas/slide_deck.py` | HWP 양식 규칙(`core_idea` 평서문, 3단계 수업, 발문-유의점, 3등분 판서, 우수·수행·노력 3단계) Pydantic 검증 및 `audit_rules()` | 100% 완료 |
| **p5.js 인터랙티브 교구 & 1440×900 슬라이드** | `src/edu_harness/slides/static/widgets.js`<br>`src/edu_harness/slides/renderer.py` | 1440×900 파스텔 교실 슬라이드(표지→배움열기→목표/순서→활동1~3→배움정리), **3D WEBGL** 기어 시계·3D 패턴 블록 + 2D 모형시계·5분 색띠·미니 시계 시퀀스 | 100% 완료 |
| **교육론·2022 교육과정·AI-Hub 71855 RAG** | `data/corpus/pedagogy_math_corpus.jsonl`<br>`data/corpus/aihub_71855_math_sample.json`<br>`src/edu_harness/rag/aihub_71855.py`<br>`src/edu_harness/rag/retriever.py` | 1차 교육론(피아제·브루너·비고츠키·딘즈·스켐프·프로이덴탈·반 힐레) + 2022 고시 + **AI-Hub 71855** JSON 로더, 3단계 메타 필터·하이브리드·신뢰도/다양성 리랭킹 | 대용량 AI-Hub 71855 풀셋 적재만 확장 가능 |
| **HWP 규범 하네스 & A4 PDF 출력** | `src/edu_harness/harness/formatter.py`<br>`src/edu_harness/harness/pdf_export.py` | HWP 표지(세안/약안·결재란) + 본문(점선/실선·발문 17~18·유의점·3등분 판서·우수/수행/노력) + `/api/lesson-plan/pdf` 실시간 PDF 변환 | 100% 완료 |
| **Retriever FT & 벤치마크** | `src/edu_harness/ml/retriever_dataset.py`<br>`src/edu_harness/ml/retriever_eval.py`<br>`src/edu_harness/ml/train_retriever_lora.py` | **CPU 검증**: InfoNCE 어댑터로 AI-Hub 71855 통합 코퍼스 기준 Held-out `Recall@5: 0.8750 → 1.0000`, `MRR: 0.6979 → 0.9062`, `nDCG@5: 0.7413 → 0.9288`<br>**GPU/MPS 코드**: `google/embeddinggemma-2` LoRA 학습 및 `LoRARetrieverEmbedder` 구현 완료 | 실제 `embeddinggemma-2` 가중치 학습 실행 남음 |
| **Pedagogical Critic FT** | `src/edu_harness/ml/critic_dataset.py`<br>`src/edu_harness/ml/critic_model.py`<br>`src/edu_harness/ml/train_critic_qlora.py` | **CPU 검증**: Ridge 루브릭 스코어러 + HWP 구조 감사 결합(`PedagogicalCritic`)<br>**GPU/MPS 코드**: `Qwen3-4B` 4-bit QLoRA(`-100` 마스킹)·`QLoRACriticBackend`·MLX JSONL 분할 export 구현 완료 | 실제 `Qwen3-4B` 학습/가중치 연결 남음 |
| **Refinement 하네스 & 3-Way 평가** | `src/edu_harness/harness/*`<br>`src/edu_harness/runtime.py` | `LessonPlanner → FT-RAG → Draft → Critic 교정 루프 → 마크다운/HTML 수업안 + p5.js 슬라이드`<br>3-Way 비교: Zero-shot `2.50` → Base RAG `3.38` → Harness `4.00` (HWP 100%) | 외부 LLM API 또는 로컬 MLX/Ollama 서버 연결 옵션화 |
| **웹 UI & 컨테이너 배포 설정** | `src/edu_harness/web/app.py`<br>`src/edu_harness/web/static/index.html`<br>`Dockerfile`, `requirements.txt` | FastAPI + 반응형 대시보드 + 슬라이드 iframe/새 창 풀스크린 + 인쇄용 HTML 수업안 | 로컬 서버 검증 완료 / 외부 HF Spaces 업로드 대기 |

---

## 2. 남은 구현 및 연동 작업 (Remaining Work)

현재 서버(Linux CPU 전용, GPU·HF 토큰 없음) 제약으로 남아 있는 항목은 아래 **5단계**다.

1. **교대 수학교육론·초등 1~2학년 지도서 PDF 코퍼스 확장**
   - 현재 14개 핵심 정제 청크 외에, 실제 교육대학교 수학교육론 교재·초등 1~2학년 수학 교사용 지도서 PDF를 파싱(`pypdf`/`pymupdf`)해 `chunk_document_text()`로 JSONL 코퍼스(100~300+ 청크)와 대조학습·Critic 학습 데이터셋을 5배 이상 확장한다.
2. **Mac mini (Apple Silicon 32GB)에서 실제 오픈소스 모델 Fine-Tuning 실행**
   - **Retriever LoRA FT**: `google/embeddinggemma-2` (740M) 또는 `BAAI/bge-m3`를 `mps` 백엔드에서 LoRA 파인튜닝 후 체크포인트 저장 + Base 대비 `Recall@5 / MRR / nDCG@5` 정량 수치 기록.
   - **Critic LoRA/MLX FT**: `Qwen/Qwen3-4B-Instruct-2507` (또는 `google/gemma-3-4b-it`)을 32GB 통합 메모리에서 `mlx-lm` 또는 PyTorch `mps`로 LoRA 파인튜닝해 JSON 루브릭 채점 어댑터 확보.
3. **학습된 어댑터(`LoRARetrieverEmbedder`, `QLoRACriticBackend` / MLX) 런타임 자동 바인딩**
   - `src/edu_harness/runtime.py`의 `build_edu_runtime()`가 환경변수(`EDU_RETRIEVER_ADAPTER`, `EDU_CRITIC_ADAPTER`)를 감지하면 CPU 대리 모델 대신 **실제 파인튜닝된 신경망 어댑터**를 로드하도록 연결한다.
4. **실시간 수업안 생성용 오픈소스 LLM / API 연결**
   - Mac mini에서 `mlx_lm.server` 또는 `ollama`로 로컬 OpenAI 호환 엔드포인트(`http://localhost:11434/v1` 등)를 띄우거나 `OPENAI_API_KEY`를 설정해 `OpenAICompatibleDraftGenerator`가 실제 LLM으로 초안/교정 루프를 돌리도록 연결한다.
5. **Hugging Face Hub 체크포인트 업로드 & Hugging Face Spaces 최종 배포**
   - 파인튜닝된 LoRA 어댑터(Retriever / Critic)를 Hugging Face Hub에 업로드.
   - Hugging Face Docker Space 생성 후 본 레포(`Dockerfile`, `requirements.txt`) 푸시 및 `README.md`·GitHub Issue `#7`에 라이브 데모 URL 반영.

---

## 3. Mac mini (32GB) 연동 및 배포 단계별 실행 계획

### Step 1. Mac mini 환경 세팅 및 레포 동기화
```bash
git clone https://github.com/hyejunl33/edu-harness-math.git
cd edu-harness-math
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,ml]"
# Apple Silicon 고속 MLX 학습용(선택)
pip install mlx-lm pypdf
```

### Step 2. (선택) PDF 지도서·교육론 코퍼스 추가 스크립트 작성 및 확장
- `data/raw/`에 초등 1~2학년 수학 지도서 및 수학교육론 PDF 배치 후, 텍스트 추출 → `edu_harness.rag.retriever.chunk_document_text`로 청킹 → `data/corpus/pedagogy_math_corpus.jsonl`에 병합.
- 학습용 쿼리-정답 쌍(`retriever_dataset.py`) 및 Critic 루브릭 쌍(`critic_dataset.py`) 보강.

### Step 3. Mac mini 32GB에서 실제 모델 2종 Fine-Tuning 실행
```bash
# 1) Retriever LoRA FT (google/embeddinggemma-2, Apple Silicon MPS)
python -m edu_harness.ml.train_retriever_lora \
  --model-name google/embeddinggemma-2 \
  --corpus data/corpus/pedagogy_math_corpus.jsonl \
  --output-dir models/checkpoints/retriever-lora \
  --epochs 8 --batch-size 4

# 2) Pedagogical Critic MLX LoRA FT (Qwen3-4B, 32GB Unified Memory)
python -m edu_harness.ml.train_critic_qlora \
  --export-only --export-mlx-dir data/processed/mlx

python -m mlx_lm.lora \
  --model mlx-community/Qwen3-4B-Instruct-4bit \
  --train --data data/processed/mlx \
  --iters 200 --batch-size 2 --lora-layers 16 \
  --adapter-path models/checkpoints/critic-mlx
```
> PyTorch MPS 단일 경로로 학습할 경우 `--export-only` 없이 `python -m edu_harness.ml.train_critic_qlora --epochs 5` 실행 가능.

### Step 4. 파인튜닝 어댑터 & 로컬 LLM 서빙 연동 (`runtime.py`)
1. `src/edu_harness/runtime.py`에 환경변수 기반 로더 추가:
   - `EDU_RETRIEVER_ADAPTER=models/checkpoints/retriever-lora` → `LoRARetrieverEmbedder` 주입
   - `EDU_CRITIC_ADAPTER=models/checkpoints/critic-qlora` (또는 MLX 추론 래퍼) → `PedagogicalCritic.fit_from_dataset(qlora_adapter_dir=...)` 주입
2. 생성기 LLM 연결(예: Ollama/MLX OpenAI 호환 서버):
   ```bash
   export OPENAI_API_KEY="local-mac-mini"
   export OPENAI_BASE_URL="http://127.0.0.1:8080/v1"
   ```
   *(참고: `OpenAICompatibleDraftGenerator` 생성 시 `OPENAI_BASE_URL` 환경변수를 읽도록 `orchestrator.py` 한 줄 연결 추가)*
3. 통합 벤치마크 재측정:
   ```bash
   pytest -v
   python -m edu_harness.ml.run_benchmarks
   ```

### Step 5. Hugging Face Spaces 최종 배포 & 문서/이슈 마감
1. Hugging Face CLI 로그인 및 어댑터 업로드:
   ```bash
   huggingface-cli login
   huggingface-cli upload <hf-username>/eduharness-retriever-lora models/checkpoints/retriever-lora
   huggingface-cli upload <hf-username>/eduharness-critic-lora models/checkpoints/critic-qlora
   ```
2. Hugging Face **Docker Space** 생성 후 본 저장소 연결(또는 `git push` 미러링) — `Dockerfile`이 포트 `7860`에서 `uvicorn edu_harness.web.app:app`을 자동 기동.
3. Space Secrets에 `OPENAI_API_KEY`, `EDU_RETRIEVER_ADAPTER`, `EDU_CRITIC_ADAPTER` 등록.
4. 배포 URL 검증 후 `README.md` 상단에 라이브 데모 URL 추가 및 GitHub Issue `#7` 최종 Close.
