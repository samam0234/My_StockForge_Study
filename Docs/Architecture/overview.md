# 구조

브라우저의 SolidJS 앱이 REST로 FastAPI를 호출한다. 데이터 API는 `Authorization: Bearer`가 필요하다.

```text
SolidJS (localhost:3000)
        │  JWT
        ▼
FastAPI (localhost:8000)
        │
        ├── PostgreSQL  users, user_profiles, holdings, stock_cache, news_sentiment_cache
        ├── yfinance    시세, 차트, 뉴스, 검색 보강
        └── Hugging Face Inference  ProsusAI/finbert
```

요청 경로:

1. 캐시 행의 `expires_at`이 아직 유효하면 그 값을 반환한다.
2. 같은 `cache_key`로 이미 로딩 중이면 그 잠금이 끝난 뒤 캐시를 다시 읽는다.
3. 외부 호출이 실패하고 만료된 캐시가 있으면 `stale: true`로 이전 값을 준다.
4. 감성 분석은 뉴스 행에 라벨과 점수를 기록하고 12시간 동안 재사용한다.

추천은 모델을 따로 부르지 않는다. 보유 비중, 위험 성향, 캐시된 감성 점수를 `app/services/recommendation.py`의 규칙으로 합친다. 감성이 없는 보유 종목과 상위 후보만 분석을 트리거한다.

프론트는 `src/App.tsx`와 `src/Document.tsx`만 두고, Vite 플러그인 `solid({ start: true })`가 엔트리와 문서 껍데기를 만든다. 라우트는 `src/routes` 파일 시스템 라우팅이다.
