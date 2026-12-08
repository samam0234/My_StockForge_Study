# 로컬 실행

1. Docker Desktop을 켠 뒤 저장소 루트에서 `docker compose up -d db`. 데이터베이스는 호스트 `127.0.0.1:5433`이다.
2. `backend`에서 Python 3.12 가상환경을 만들고 `pip install -r requirements.txt`.
3. `uvicorn app.main:app --reload --port 8000`. 시작 시 테이블을 만든다.
4. `frontend`에서 `npm install`, `npm run dev`. 앱은 <http://localhost:3000>.
5. 회원가입 → 프로필 저장 → 검색 `AAPL` → 종목 상세 → 포트폴리오에 추가 → 추천.

프론트는 `VITE_API_BASE`가 없으면 `http://127.0.0.1:8000`을 호출한다. 페이지 경로와 API 경로가 겹치므로 Vite 프록시는 쓰지 않고 CORS로 연결한다.

캐시 TTL 안에서는 같은 종목을 다시 열어도 yfinance와 Hugging Face를 다시 치지 않아야 한다. 응답의 `cached`가 참이면 그 상태다.

FinBERT를 쓰려면 `backend/.env`에 `HF_TOKEN`을 넣는다. 없으면 화면에 `사전 기반 대체`가 보인다.

말로 찾기와 종목 질문은 로컬 Ollama의 `gemma4:e4b`를 사용한다. 모델이 없으면 `ollama pull gemma4:e4b`로 받는다. 이 모델은 감성 라벨을 대체하지 않고, 이미 불러 온 자료를 한국어로 설명한다.
