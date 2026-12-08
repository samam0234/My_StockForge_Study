# API

기본 주소는 `http://127.0.0.1:8000`이다. `/auth/register`와 `/auth/login`을 제외한 데이터 API는 Bearer 토큰이 필요하다.

| 메서드 | 경로 | 설명 |
|--------|------|------|
| POST | `/auth/register` | 이메일, 비밀번호. 프로필 기본값 생성 후 토큰 |
| POST | `/auth/login` | 토큰 |
| GET | `/auth/me` | 이메일 |
| GET | `/stocks/search?q=` | 로컬 유니버스 + yfinance 검색 |
| GET | `/stocks/{symbol}?interval=1d\|1wk` | 시세와 캔들 |
| GET | `/stocks/{symbol}/news` | 뉴스 목록. 감성이 캐시에 있으면 포함 |
| GET | `/stocks/{symbol}/sentiment` | 뉴스 감성 분석과 종목 요약 |
| GET | `/portfolio` | 평가금액, 손익, 비중, 감성 집계 |
| POST | `/portfolio/holdings` | 종목, 수량, 평균 매입가 |
| PUT | `/portfolio/holdings/{id}` | 수량, 평균 매입가 |
| DELETE | `/portfolio/holdings/{id}` | 삭제 |
| GET | `/profile` | 위험 성향과 선택 가능한 섹터 |
| PUT | `/profile` | 위험 성향, 기간, 관심 섹터 |
| GET | `/recommendation` | 비중 조정 참고와 관심 후보 |
| POST | `/stocks/search/guide` | 문장을 로컬 Gemma가 검색 조건으로 바꾼 뒤 검색 |
| POST | `/stocks/{symbol}/ask` | 해당 종목의 시세·뉴스를 근거로 한 설명 |
| POST | `/portfolio/ask` | 보유 수량·손익·비중을 근거로 한 설명 |
| GET | `/assistant/status` | 로컬 `gemma4:e4b` 연결 여부 |
| GET | `/health` | 데이터베이스 연결 |

감성 라벨은 `positive`, `neutral`, `negative`다. 뉴스 항목의 `sentiment_score`는 0~1 신뢰도다. 종목 요약과 포트폴리오의 `sentiment_score`는 긍정은 양수, 부정은 음수인 -1~1 값이다.

추천의 `action`은 `increase`, `decrease`, `watch`다. `watch`는 관심 후보이고 주문 지시가 아니다.

오류 본문은 `{ "detail": "한국어 메시지" }`다.
