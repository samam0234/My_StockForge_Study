# StockForge 인수인계 문서

**프로젝트명**: StockForge  
**부제**: AI 기반 주식 검색 및 자산관리 추천 플랫폼  
**작성일**: 2026-12-05  
**버전**: 1.0  
**SSOT**: `AGENTS.md` (루트)  
**상태**: 기획 완료 → 구현 시작 준비  

---

## 1. 프로젝트 개요

StockForge는 사용자가 관심 종목을 쉽게 검색하고, AI가 관련 뉴스의 감성을 분석하며, 개인의 위험 성향에 맞춘 포트폴리오 관점의 인사이트와 추천을 제공하는 **경량 풀스택 웹 애플리케이션**입니다.

핵심 학습 포인트:
- 외부 주식 API Rate Limit 대응을 위한 **실무적 캐싱 구조**
- Hugging Face Inference를 활용한 FinBERT 계열 금융 감성 분석
- SolidJS 2.0 Start mode의 세밀한 반응성 기반 프론트엔드
- FastAPI + PostgreSQL 기반 백엔드 및 데이터 영속화

**중요 (필수·예외 없음)**: 본 서비스는 투자 권유나 자문이 아니며, 학습 및 참고 목적의 데모 프로젝트입니다. 모든 화면에 면책 문구를 필수 표시해야 합니다.

---

## 2. 기술 스택

| 영역 | 기술 | 비고 |
|------|------|------|
| Frontend | SolidJS 2.0 (Start mode) + TypeScript + Tailwind CSS | 경량, 세밀한 반응성. SolidStart는 사용하지 않음 |
| Backend | FastAPI (Python 3.12+) | AI 연동 및 API 서버 |
| AI | Hugging Face Inference (ProsusAI/finbert 또는 동등 FinBERT 계열) | 뉴스 감성 분석 (positive/neutral/negative) |
| Database | PostgreSQL | 사용자, 포트폴리오, 캐시 |
| 캐시 (권장) | Redis 또는 PostgreSQL TTL | Rate Limit 방어 |
| 주식 데이터 | Finnhub / Alpha Vantage / yfinance | 무료 티어 활용 |
| 인증 | JWT (FastAPI) | Access Token 기반 |
| 배포 (참고) | Frontend: Vercel/Netlify, Backend: Render/Railway/Docker | 학습용 |

**필수**: SolidJS는 `solid({ start: true })` Vite 플러그인 방식으로 세팅합니다. SolidStart 메타프레임워크는 사용하지 않습니다.

---

## 3. 시스템 아키텍처

```
┌─────────────────────┐
│   SolidJS Frontend  │
│  (대시보드, 검색,   │
│   포트폴리오, 차트) │
└──────────┬──────────┘
           │ REST API (JWT)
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

- Frontend는 SolidJS Start mode로 SPA 또는 SSR 선택 가능 (MVP는 SPA 권장)
- Backend는 외부 API와 HF Inference를 캐시와 함께 중개
- 모든 외부 호출은 캐시 미스 시에만 수행

---

## 4. 데이터 모델

### 주요 테이블

**users**
- id (PK), email, password_hash, created_at, updated_at

**user_profiles**
- user_id (FK), risk_tolerance (low/medium/high), investment_horizon, preferred_sectors (jsonb), updated_at

**holdings**
- id (PK), user_id (FK), symbol, quantity, avg_price, created_at, updated_at

**stock_cache**
- symbol (unique), data (jsonb), fetched_at, expires_at

**news_sentiment_cache**
- id (PK), symbol, news_hash/external_id, title, summary, sentiment_label, sentiment_score, analyzed_at, expires_at

### 캐싱 전략 (필수)

| 데이터 | TTL | 저장 위치 | 비고 |
|--------|-----|-----------|------|
| 시세/기본정보 | 5~15분 | PostgreSQL 또는 Redis | 외부 API rate limit 대응 |
| 뉴스 목록 | 1~2시간 | PostgreSQL 또는 Redis | |
| 감성 분석 결과 | 6~24시간 | PostgreSQL 또는 Redis | HF 호출 최소화 |

---

## 5. 핵심 기능 및 로직

### 5.1 종목 검색 및 상세
- 티커 또는 회사명으로 검색
- 현재가, 등락률, 거래량, 시가총액 등 기본 정보
- 일봉/주봉 간단 차트
- 관련 최신 뉴스 목록

### 5.2 AI 뉴스 감성 분석
- 입력: 뉴스 제목 + 요약문
- 모델: ProsusAI/finbert 또는 동등 FinBERT 계열 (Hugging Face Inference)
- 출력: positive / neutral / negative + 신뢰도 점수
- 종목별 최근 감성 트렌드 시각화

### 5.3 포트폴리오 관리
- 보유 종목 CRUD (수량, 평균 매입가)
- 총 평가금액, 손익, 비중 계산
- 포트폴리오 전체 감성 점수 집계

### 5.4 개인 맞춤 자산 추천 (MVP)
- 위험 성향 설문 (보수/중립/공격)
- 규칙 기반 + 감성 가중치
- 감성 점수가 높고 포트폴리오 비중이 낮은 종목을 후보로 제시
- 위험 성향에 따라 공격성 조절

### 5.5 주요 API 엔드포인트 (초안)
- `POST /auth/register`, `POST /auth/login`
- `GET /stocks/search?q=`
- `GET /stocks/{symbol}`
- `GET /stocks/{symbol}/news`
- `GET /stocks/{symbol}/sentiment`
- `GET /portfolio`, `POST /portfolio/holdings`, `PUT/DELETE /portfolio/holdings/{id}`
- `GET /recommendation`
- `PUT /profile`

---

## 6. 코딩 수칙 (필수·예외 없음)

### 6.1 커밋 메시지
- 형식: `type(scope): 한국어 요약`
- type/scope는 영어, 제목 요약과 본문은 한국어
- 예시 (✅): `feat(stock): 종목 검색 API 및 캐싱 추가`
- 예시 (❌): `Add stock search` 또는 `기능 추가`

### 6.2 브랜치 전략
- 작업은 **feature/** 브랜치에서만 수행
- develop/main은 병합 전용
- 병합은 `--no-ff`로 이력 보존
- **사용자 명시적 지시 없이는 절대 병합/push하지 않음**
- 한 번 승인한 것을 다른 상황에 확장 적용하지 않음

### 6.3 커밋 기록 문서화
- 커밋마다 `Docs/branchs/commits/YYMMDD_HHMM_[id]_[이름]_[브랜치].md` 작성
- 템플릿 필수 사용
- 기록 파일도 같은 브랜치에 커밋

### 6.4 기타 필수 규칙
- push, 병합, 삭제, 덮어쓰기는 명시적 지시가 있을 때만
- 규칙의 단일 출처(SSOT): 루트 `AGENTS.md`
- 에이전트별 파일(CLAUDE.md 등)은 AGENTS.md를 가리키기만 함
- 필수 규칙은 "필수·예외 없음"으로 강도 명시

---

## 7. 에이전트 인수인계 구조

에이전트는 다음 폴더 구조를 **반드시** 생성해야 합니다.

```
AI_Handover/                          # 메인 에이전트 폴더
├── .Agent/                           # 공통
├── .Claude/
├── .Codex/
├── .Grok/
├── .Gemini/
├── .Antigravity/
├── .Cursor/
├── .Manus/
├── .Kimi/
├── .Ollama/
├── .Opencode/
├── .Qwen/
└── .Windsurf/
```

각 에이전트 폴더 내부에는 해당 에이전트 전용 규칙/프롬프트 파일을 둡니다.  
공통 규칙은 `AI_Handover/.Agent/` 또는 루트 `AGENTS.md`에 위치합니다.

---

## 8. Docs 구조 (필수)

```
Docs/
├── plan/                             # 초기 기획·로직·DB·배포 계획
├── Architecture/                     # 시스템·계층·데이터 흐름 아키텍처
├── branchs/                          # 브랜치·커밋 기록
│   └── commits/                      # 커밋 기록 파일 저장 (필수)
├── find_debug/                       # 작업/실행 디버깅 일일 기록
├── guidance/                         # 기능·실행 가이드
├── trainings/                        # 학습·연구 정리
├── repeater/                         # 서버 연결·인프라 장애와 해결
├── vaildates/                        # 검증·체크리스트
└── web_management/                   # 배포 전/배포 시 웹 관리 기록
```

**필수**: `Docs/branchs/commits/` 폴더는 무조건 생성합니다.

---

## 9. 필수 생성 파일

다음 파일들은 프로젝트 루트에 **반드시** 생성해야 합니다 (필수·예외 없음):

- `.gitattributes`
- `LICENSE` (MIT 또는 적절한 라이선스)
- `CONTRIBUTING.md`
- `SECURITY.md`
- `AGENTS.md` (SSOT - 공유 규칙 전체)
- `README.md` (프로젝트 소개 및 실행 방법)

---

## 10. 개발 로드맵

| 단계 | 기간 | 주요 작업 |
|------|------|-----------|
| 1 | 1주 | 프로젝트 세팅, 인증, DB 스키마, 기본 레이아웃, Docs/AI_Handover 구조 생성 |
| 2 | 1주 | 종목 검색/시세 연동 + 캐싱, 포트폴리오 CRUD |
| 3 | 1주 | 뉴스 수집 + HF 감성 분석 연동 |
| 4 | 1주 | 추천 엔진, 대시보드 완성, 면책 처리, 정리 |

---

## 11. 리스크 및 주의사항 (필수)

- **투자 면책**: 모든 화면에 “본 서비스는 투자 권유가 아니며 교육·참고용입니다” 문구 필수 표시
- **API Rate Limit**: 무료 티어는 매우 제한적. 캐싱 없이는 서비스 불가
- **데이터 정확성**: 외부 API 데이터 지연 및 오류 가능성 고지
- **모델 한계**: 감성 분석은 참고용이며 실제 주가 예측이 아님

---

## 12. 에이전트 작업 지침

1. 이 문서를 읽고 프로젝트 루트에 `AGENTS.md`를 생성하여 SSOT로 사용합니다.
2. `AI_Handover/` 전체 구조와 `Docs/` 전체 구조를 생성합니다.
3. 필수 파일(.gitattributes, LICENSE, CONTRIBUTING.md, SECURITY.md)을 생성합니다.
4. feature/ 브랜치에서만 작업합니다.
5. 커밋 메시지 형식을 엄격히 준수하고, 커밋 기록 문서를 함께 작성합니다.
6. 사용자 명시적 지시 없이는 절대 병합하거나 push하지 않습니다.
7. 모든 화면에 투자 면책 문구를 포함합니다.
8. 캐싱 구조를 최우선으로 구현합니다.

---

**작성**: Grok  
**버전**: 1.0 (2026-12-05)  
**다음 단계**: AGENTS.md 및 프로젝트 초기 구조 생성 후 단계 1 작업 시작
