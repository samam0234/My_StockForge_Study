# 커밋 기록

- 일시: 2026-12-08 17:44
- 브랜치: feature/local-gemma
- 커밋: c255e14055fa1b91d3bcfa3f19013e9be4debfc5
- 작성자: samam0234

## 요약

로컬 Gemma 4 E4B로 말로 찾기와 종목·포트폴리오 설명을 추가한다. 감성 분류는 파인튜닝하지 않고 기존 라벨을 유지한다.

## 변경 파일

- `backend/app/services/llm.py`, `backend/app/services/assistant.py`
- 종목 검색 가이드, 종목 질문, 포트폴리오 질문 API
- `frontend/src/components/AskBox.tsx`와 검색·종목·포트폴리오 화면
- `AGENTS.md`, `README.md`, `Docs/trainings/local-gemma.md`

## 검증

파서 테스트 통과. `말로 찾기`로 헬스케어 3종목이 나왔고, AAPL 뉴스 요약은 회사 이름이 들어간 기사만 사용했다.

## 비고

Ollama 호출은 `think: false`다. 답은 1시간 캐시한다.
