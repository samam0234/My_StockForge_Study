# StockForge 에이전트 규칙

이 파일이 규칙의 단일 출처다. 다른 에이전트 파일은 이 문서를 가리키기만 한다.

## 프로젝트

StockForge는 종목 검색, 뉴스 감성, 포트폴리오, 위험 성향 참고를 제공하는 학습용 웹 앱이다. 투자 권유나 자문이 아니다.

- Frontend: `frontend/` — SolidJS 2 Start mode(`solid({ start: true })`), TypeScript, Tailwind CSS. SolidStart는 쓰지 않는다. MVP는 SPA다.
- Backend: `backend/` — FastAPI, Python 3.12, PostgreSQL.
- 시세·뉴스: yfinance. 감성 라벨: Hugging Face Inference의 `ProsusAI/finbert`. `HF_TOKEN`이 없거나 호출이 실패하면 사전 기반으로 대체하고 `lexicon`이라고 표시한다.
- 해설과 말로 찾기: 로컬 Ollama의 `gemma4:e4b`. 모델은 이미 모은 시세·뉴스·보유 자료만 보고 한국어로 설명한다. 감성 분류 모델을 대체하거나 파인튜닝하지 않는다.
- 캐시: PostgreSQL TTL. 시세 10분, 차트·검색 15분, 뉴스 90분, 감성 12시간. 캐시가 유효하면 외부 호출을 하지 않는다. 같은 키의 동시 요청은 프로세스 안 잠금으로 한 번만 나간다.

## 면책

모든 화면 하단에 다음 문장을 그대로 둔다.

`본 서비스는 투자 권유가 아니며 교육·참고용입니다.`

추천 문장도 매수·매도 지시로 쓰지 않는다.

## 브랜치와 커밋

- 작업은 `feature/` 브랜치에서만 한다.
- 사용자가 명시적으로 말하기 전에는 커밋, 병합, push, 삭제, 덮어쓰기를 하지 않는다.
- 한 번 허용된 작업을 다른 상황에 확장하지 않는다.
- 병합은 `--no-ff`로 하고, develop/main은 병합 전용이다.
- 커밋 제목은 `type(scope): 한국어 요약`이다. type과 scope는 영어, 요약과 본문은 한국어다.
- 예: `feat(stock): 종목 검색 API 및 캐싱 추가`
- 커밋할 때마다 `Docs/branchs/commits/YYMMDD_HHMM_[id]_[이름]_[브랜치].md`를 템플릿대로 만들고 같은 브랜치에 포함한다.

## 구조

- 공통 인수인계: `AI_Handover/.Agent/`
- 에이전트별 진입점: `AI_Handover/.Claude/` 등. 내용은 이 파일로 보낸다.
- 기획·구조·실행·검증 기록: `Docs/`
- API와 데이터 흐름: `Docs/Architecture/`

## 구현할 때

- 외부 시세와 모델 호출은 캐시 뒤에 둔다.
- 인증이 필요한 데이터 API는 JWT Bearer를 쓴다.
- 화면은 로그인, 대시보드, 검색, 종목 상세, 포트폴리오, 추천, 프로필을 유지한다.
- 비밀번호, 토큰, `.env`는 커밋하지 않는다.
