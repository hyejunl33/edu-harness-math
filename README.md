# EduHarness Math

초등 1~2학년 수학(핵심 프로토타입 단원: **시계 보기와 규칙 찾기**)을 위한 **교육철학·지도서 특화 FT-RAG + FT-Critic 하네스 기반 배움중심수업안 및 p5.js 인터랙티브 발표자료 생성 에이전트**.

## Core Architecture
1. **Pillar 1 — 교육철학·지도서 특화 Retriever FT**: 교육대학교 수학교육론(피아제 구체적 조작기, 브루너 EIS, 딘즈, 스켐프) + 2022 개정 교육과정 + 지도서 코퍼스 LoRA Contrastive FT.
2. **Pillar 2 — 배움중심수업안 & 발달적합성 Critic FT**: 실제 초등 [배움중심수업안 양식](docs/PRD.md) 규칙(핵심 아이디어 평서문, 발문 수, 유의점 1:1 매칭, 판서 3등분, 우수·수행·노력 3단계)과 구체적 조작기 적합성을 채점하는 QLoRA/MLX Critic 모델.
3. **Pillar 3 — Critic-Guided Refinement Harness**: `Planner -> FT-RAG -> Generator -> FT-Critic 검증 루프 -> p5.js 인터랙티브 슬라이드`.
4. **Processing (p5.js) 교구 위젯**: 전자칠판에서 즉시 조작 가능한 기어 연동 모형시계 & 규칙 찾기 패턴 블록 시뮬레이터.

자세한 내용은 [docs/PRD.md](docs/PRD.md) 참고.
