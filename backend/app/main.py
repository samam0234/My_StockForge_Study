from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import engine
from app.models import Base
from app.routers import auth, portfolio, profile, recommendation, stocks
from app.services.assistant import assistant_status
from app.services.llm import LocalModelError


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="StockForge",
    version="1.0.0",
    lifespan=lifespan,
    # yfinance가 설치하는 OpenTelemetry와 FastAPI 기본 계측의 시그니처가 맞지 않아
    # 모든 요청이 500이 된다. 이 앱은 계측을 쓰지 않는다.
    telemetry={"tracing": False, "metrics": False, "logs": False},
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(stocks.router)
app.include_router(portfolio.router)
app.include_router(profile.router)
app.include_router(recommendation.router)


@app.get("/health")
def health() -> dict[str, str]:
    with Session(engine) as db:
        db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/assistant/status")
def assistant() -> dict:
    try:
        return assistant_status()
    except LocalModelError as exc:
        return {"model": settings.ollama_model, "available": False, "detail": str(exc)}
