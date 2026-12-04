# 연결 장애

PostgreSQL, yfinance, Hugging Face가 실패했을 때의 증상과 복구를 적는다.

캐시가 있으면 API는 만료된 값을 `stale: true`로 돌려 준다. 캐시도 없으면 502와 한국어 `detail`을 준다. 데이터베이스가 꺼져 있으면 `/health`가 실패한다.
