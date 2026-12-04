# StockForge 기획서 v1.0

**프로젝트명**: StockForge  
**부제**: AI 기반 주식 검색 및 자산관리 추천 플랫폼  
**작성일**: 2026-12-05  
**버전**: 1.0  

---

## 1. 프로젝트 개요

StockForge는 사용자가 관심 종목을 쉽게 검색하고, AI가 관련 뉴스의 감성을 분석하며, 개인의 위험 성향에 맞춘 포트폴리오 관점의 인사이트와 추천을 제공하는 경량 풀스택 웹 애플리케이션입니다.

주식 데이터 조회, 뉴스 감성 분석, 포트폴리오 관리, 맞춤 추천의 네 가지 축을 중심으로 구성되며, 외부 API 호출과 AI 모델 추론에 대한 **캐싱 구조**를 핵심 학습 포인트로 삼습니다.

**중요**: 본 서비스는 투자 권유나 자문이 아니며, 학습 및 참고 목적의 데모 프로젝트입니다.

## 2. 목표 및 범위

### 목표
- SolidJS의 세밀한 반응성으로 빠르고 가벼운 프론트엔드 구현
- FastAPI를 통한 깔끔한 API 서버와 AI 연동
- Hugging Face Inference를 활용한 금융 감성 분석 실습
- PostgreSQL 기반 데이터 영속화와 캐시 관리
- 외부 주식 API rate limit을 고려한 실무적인 캐싱 설계

### MVP 범위
- 종목 검색 및 기본 시세/차트 조회
- 관련 뉴스 + AI 감성 분석
- 사용자 포트폴리오 CRUD 및 평가
- 위험 성향 기반 간단 추천
- 인증 및 기본 대시보드

### 범위 외 (MVP 이후)
- 실시간 스트리밍 시세
- 복잡한 멀티 에이전트 추천
- 실제 매매 연동
- 모바일 앱

## 3. 기술 스택

| 영역 | 기술 | 비고 |
|------|------|------|
| Frontend | SolidJS 2.0 (Start mode 권장) + TypeScript + Tailwind CSS | 경량, 세밀한 반응성 |
| Backend | FastAPI (Python) | AI 연동 및 API 서버 |
| AI | Hugging Face Inference API (FinBERT 계열) | 뉴스 감성 분석 |
| Database | PostgreSQL | 사용자, 포트폴리오, 캐시 |
| 캐시 (권장) | Redis 또는 PostgreSQL TTL 캐시 | rate limit 방어 |
| 주식 데이터 | Finnhub / Alpha Vantage / yfinance | 무료 티어 활용 |
| 인증 | JWT (FastAPI) | 간단 구현 |
| 배포 (참고) | Frontend: Vercel / Netlify, Backend: Render / Railway / Docker | 학습용 |

## 4. 핵심 기능

### 4.1 종목 검색 및 상세
- 티커 또는 회사명으로 검색
- 현재가, 등락률, 거래량, 시가총액 등 기본 정보
- 일봉/주봉 간단 차트
- 관련 최신 뉴스 목록 표시

### 4.2 AI 뉴스 감성 분석
- 뉴스 제목 및 요약문에 Hugging Face FinBERT 계열 모델 적용
- positive / neutral / negative 라벨 및 신뢰도 점수 표시
- 종목별 최근 감성 트렌드 시각화

### 4.3 포트폴리오 관리
- 보유 종목 추가/수정/삭제 (수량, 평균 매입가)
- 총 평가금액, 손익, 비중 표시
- 포트폴리오 전체 감성 점수 집계

### 4.4 개인 맞춤 자산 추천
- 위험 성향 설문 (보수 / 중립 / 공격)
- 투자 기간, 관심 섹터 입력
- 현재 포트폴리오 + 감성 점수 + 위험 성향을 종합한 비중 조정 제안 및 관심 종목 후보 추천

### 4.5 캐싱 시스템
- 시세, 뉴스, 감성 분석 결과 캐싱
- TTL 기반 자동 만료
- 중복 호출 최소화

## 5. 시스템 아키텍처

```
┌─────────────────────┐
│   SolidJS Frontend  │
│  (대시보드, 검색,   │
│   포트폴리오, 차트) │
└──────────┬──────────┘
           │ REST API
           ▼
┌─────────────────────┐
│      FastAPI        │
│  ┌───────────────┐  │
│  │ Auth (JWT)    │  │
│  │ Portfolio     │  │
│  │ Stock Proxy   │  │
│  │ Sentiment     │  │
│  │ Recommendation│  │
│  └───────────────┘  │
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     ▼           ▼
┌─────────┐  ┌──────────────┐
│PostgreSQL│  │ Hugging Face │
│ (영속+캐시)│  │  Inference   │
└─────────┘  └──────────────┘
```

## 6. 데이터 모델

### 주요 테이블

**users**
- id (PK), email, password_hash, created_at, updated_at

**user_profiles**
- user_id (FK), risk_tolerance (low/medium/high), investment_horizon, preferred_sectors (jsonb), updated_at

**holdings**
- id (PK), user_id (FK), symbol, quantity, avg_price, created_at, updated_at

**stock_cache**
- symbol (PK or unique), data (jsonb), fetched_at, expires_at

**news_sentiment_cache**
- id (PK), symbol, news_hash or external_id, title, summary, sentiment_label, sentiment_score, analyzed_at, expires_at

## 7. AI 활용 방안

- **감성 분석 모델**: ProsusAI/finbert 또는 동등한 FinBERT 계열 모델 (Hugging Face Inference)
- **입력**: 뉴스 제목 + 요약문
- **출력**: positive / neutral / negative + 확률 점수
- **추천 로직 (MVP)**:
  - 규칙 기반 + 감성 가중치
  - 예: 감성 점수가 높고 포트폴리오 비중이 낮은 종목을 후보로 제시
  - 위험 성향에 따라 공격성 조절
- 향후 확장: 요약 모델, 임베딩 기반 유사 종목 추천 등

## 8. 캐싱 및 성능 전략

| 데이터 | TTL | 저장 위치 | 비고 |
|--------|-----|-----------|------|
| 시세/기본정보 | 5~15분 | PostgreSQL | 외부 API rate limit 대응 |
| 뉴스 목록 | 1~2시간 | PostgreSQL | |
| 감성 분석 결과 | 6~24시간 | PostgreSQL | HF 호출 최소화 |
| 사용자 세션 | - | JWT | Stateless |

- 캐시 미스 시에만 외부 API / HF 호출
- 동일 요청에 대한 중복 방지 로직 포함

## 9. 주요 API 엔드포인트 (초안)

- `POST /auth/register`, `POST /auth/login`
- `GET /stocks/search?q=`
- `GET /stocks/{symbol}`
- `GET /stocks/{symbol}/news`
- `GET /stocks/{symbol}/sentiment`
- `GET /portfolio`, `POST /portfolio/holdings`, `PUT/DELETE /portfolio/holdings/{id}`
- `GET /recommendation`
- `PUT /profile`

## 10. 주요 화면

1. 로그인 / 회원가입
2. 대시보드 (포트폴리오 요약 + 감성 인사이트)
3. 종목 검색 및 상세
4. 포트폴리오 관리
5. 추천 결과
6. 프로필 / 위험 성향 설정

## 11. 개발 로드맵

| 단계 | 기간 | 주요 작업 |
|------|------|-----------|
| 1 | 1주 | 프로젝트 세팅, 인증, DB 스키마, 기본 레이아웃 |
| 2 | 1주 | 종목 검색/시세 연동 + 캐싱, 포트폴리오 CRUD |
| 3 | 1주 | 뉴스 수집 + HF 감성 분석 연동 |
| 4 | 1주 | 추천 엔진, 대시보드 완성, 면책 처리, 정리 |

## 12. 리스크 및 주의사항

- **투자 면책**: 모든 화면에 “본 서비스는 투자 권유가 아니며 교육·참고용입니다” 문구 필수
- **API Rate Limit**: 무료 티어는 매우 제한적. 캐싱 없이는 서비스 불가
- **데이터 정확성**: 외부 API 데이터 지연 및 오류 가능성 고지
- **모델 한계**: 감성 분석은 참고용이며 실제 주가 예측이 아님

## 13. 향후 확장 아이디어

- 실시간 알림 (감성 급변 시)
- 섹터/테마 분석
- 백테스팅 간단 시뮬레이션
- 다국어 뉴스 지원
- 모바일 최적화 강화

---

**작성**: Grok  
**버전**: 1.0 (2026-12-05)  
**다음 단계**: 상세 API 명세서 및 화면 와이어프레임 작성 가능
