# StockForge

관심 종목을 검색하고, 뉴스 감성을 참고하고, 위험 성향에 맞춰 포트폴리오 비중을 살펴보는 학습용 웹 앱이다.

본 서비스는 투자 권유가 아니며 교육·참고용입니다.

## 구성

| 경로 | 역할 |
|------|------|
| `frontend/` | SolidJS 2 Start mode + TypeScript + Tailwind. SolidStart 아님 |
| `backend/` | FastAPI, JWT, PostgreSQL 캐시, yfinance, FinBERT |
| `Docs/` | 기획 메모, 구조, 실행, 검증 |
| `AI_Handover/` | 에이전트 공통 규칙 진입점 |
| `AGENTS.md` | 에이전트 규칙의 단일 출처 |

## 로컬 실행

PostgreSQL 16이 `127.0.0.1:5433`에 있어야 한다. 이 포트는 로컬에 이미 있는 PostgreSQL과 겹치지 않도록 잡아 두었다. Docker Desktop이 켜져 있으면 루트에서 다음을 실행한다.

```powershell
docker compose up -d db
```

백엔드:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

프론트엔드는 `http://localhost:3000`이다.

```powershell
cd frontend
npm install
npm run dev
```

기본 데이터베이스 주소는 `postgresql+psycopg://stockforge:stockforge@127.0.0.1:5433/stockforge`다. 비밀 값은 `backend/.env.example`을 `.env`로 복사해 바꾼다. FinBERT를 쓰려면 `HF_TOKEN`을 넣는다. 토큰이 없으면 감성 결과는 `사전 기반 대체`로 표시된다.

브라우저에서 회원가입 후 프로필을 저장하고, 검색 → 종목 → 포트폴리오 → 추천 순서로 확인한다. 검색의 `말로 찾기`와 종목·포트폴리오의 질문은 로컬 Ollama `gemma4:e4b`가 답한다. 모델이 없으면 `ollama pull gemma4:e4b`로 받는다.

## 테스트

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
```

## 문서

- 기획: `StockForge_기획서_v1.0.md`
- 인수인계: `StockForge_인수인계.md`
- 실행과 API: `Docs/guidance/local-run.md`, `Docs/Architecture/api.md`
