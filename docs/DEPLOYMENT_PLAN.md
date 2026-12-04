# EduHarness AI · 구현 현황, Mac mini M6 연동 완료 보고 및 HF Spaces 최종 배포 계획서

본 문서는 **Apple M6 32GB Mac mini (`192.168.0.71`) 실모델 파인튜닝 및 LAN 분산 추론 연동 완료 현황**과 최종 외부 배포(Hugging Face Spaces) 및 발표/데모 마무리 단계를 정리한다.

---

## 1. 구현 및 Mac mini M6 실측 완료 현황 (Completed & Verified)

| 영역 | 구현 모듈 | 실측 검증 결과 | 상태 |
|---|---|---|---|
| **전 교과 자연어 자동 교육과정 RAG** | `data/corpus/curriculum_multisubject_2022.jsonl`<br>`src/edu_harness/harness/orchestrator.py` | 고정 드롭다운 제거 → 자연어 입력만으로 과목·학년(1~6)·단원·2022 성취기준 코드·p5.js 교구 자동 매칭 (코퍼스 48 chunks, AI-Hub #71855 12 chunks) | **완료** |
| **Retriever LoRA FT (Apple M6 MPS)** | `src/edu_harness/ml/train_retriever_lora.py`<br>`models/checkpoints/retriever-lora` (Mac) | `google/embeddinggemma-2` (2.09M/746.5M = 0.28% trainable, `bfloat16`, 10 epochs, InfoNCE Loss `3.6948 → 0.5105`)<br>Held-out K=5: **`Recall@5 0.750 → 1.000`**, **`MRR 0.656 → 0.938`**, **`nDCG@5 0.679 → 0.954`** | **완료** |
| **Critic MLX LoRA FT (Apple M6 Metal)** | `src/edu_harness/ml/train_critic_qlora.py`<br>`models/checkpoints/critic-mlx-lora` (Mac) | `mlx-community/Qwen3-4B-Instruct-2507-4bit` (7.34M/4.02B = 0.182% trainable, **840 tok/s**, 60 iters, Train Loss `1.978 → 0.065`, **Val Loss `3.895 → 1.383`**) | **완료** |
| **분산 LAN ML 오프로드 (Zero-RAM Laptop)** | `src/edu_harness/ml/mac_model_server.py`<br>`src/edu_harness/ml/remote_clients.py`<br>`scripts/run_mac_worker.sh` | Mac mini `:8095` 상시 서빙 ↔ 리눅스 개발기 `.env`(`EDU_MAC_ML_URL=http://192.168.0.71:8095`) 자동 연동. 로컬 모델 RAM 점유 `0MB`. | **완료** |
| **4종 정량 실험 실측 (실모델 기준)** | `src/edu_harness/ml/run_experiments.py`<br>`data/processed/experiments_report.json` | 3-Way Ablation: Zero-shot `1.75` → Base RAG `4.25` → **Harness `5.00` (HWP 100%, Critic 100%)**<br>LAN 지연: RAG `246.87ms`, E2E `7.64s` (2회 교정) | **완료** |
| **HWP 규범 A4 PDF & 전 교과 p5.js 3D/2D** | `src/edu_harness/harness/formatter.py`<br>`src/edu_harness/slides/static/widgets.js` | `clock3d`/`pattern3d` + 전 교과 범용 `concept3d`(WEBGL 3D 개념 프리즘) + `interactive_board`(2D 탐구·분류 보드) + A4 PDF 출력 | **완료** |
| **Sakura Tech Studio UI** | `src/edu_harness/web/static/index.html` | Slack Sakura Blossom × Stripe Mesh × Arc Light Glass × Magic UI SVG Beams & Shimmer CTA × Raycast `⌘K` | **완료** |

---

## 2. 최종 남은 작업 (보안 키 입력 필요 항목만 잔여)

1. **Hugging Face Spaces 외부 Docker 배포 (`HF_TOKEN` 보안 입력 필요)**
   - 터미널에서 `./scripts/setup_mac_and_keys.sh` 실행 → 숨김 프롬프트로 `HF_TOKEN` 입력 (`.env` `0600` 저장)
   - (선택) Mac mini에서 파인튜닝 LoRA 어댑터 2종 HF Hub 업로드:
     ```bash
     huggingface-cli upload <hf-user>/eduharness-retriever-lora models/checkpoints/retriever-lora
     huggingface-cli upload <hf-user>/eduharness-critic-mlx-lora models/checkpoints/critic-mlx-lora
     ```
   - Docker Space 생성 및 푸시 (`Dockerfile`에 Chromium + 한글 폰트 + 포트 `7860` 구성 완료) → 라이브 URL 확인 후 GitHub Issue `#7` Close.
2. **(선택) AI-Hub #71855 대용량 원천 풀셋 확장 (`AIHUB_APIKEY` 필요)**
   - `./scripts/setup_mac_and_keys.sh` 2단계로 AI-Hub API Key 입력 시 전 교과 #71855 추가 청크 자동 적재.
3. **E2E 시연 영상 녹화 및 발표자료(PPT) 제작**
   - 시연 흐름: 자연어 입력(수학 시계 → 과학 식물의 한살이 → 도덕 공정·배려) → Stage-0 자동 교육과정 RAG → Mac mini M6 `EmbeddingGemma-2 LoRA` + `Qwen3-4B MLX LoRA Critic` 교정 타임라인 → 3D/2D `p5.js` 슬라이드 조작 → HWP A4 PDF 출력 → ML 정량 벤치마크 탭.
   - PPT 구성(8항목): 제작 동기 · 목적 · 내용 · 알고리즘 · 실행 동영상 · 보완할 점 · 기대효과 · **참고문헌(AI/ML 문헌 한정)**.
