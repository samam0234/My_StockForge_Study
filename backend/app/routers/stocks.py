from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import GuidedSearchResponse, NewsResponse, QuestionBody, SearchResponse, SentimentResponse, StockDetail, AnalysisResponse
from app.services.assistant import ask_about_symbol, guide_search
from app.services.llm import LocalModelError
from app.services.market import MarketDataError
from app.services.news import analyze_sentiment, list_news
from app.services.stocks import get_candles, get_quote, search_stocks

router = APIRouter(prefix="/stocks", tags=["stocks"])


def _market_error(exc: MarketDataError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=str(exc))


@router.get("/search", response_model=SearchResponse)
def search(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
    q: Annotated[str, Query(min_length=1, max_length=80)],
) -> dict:
    try:
        return search_stocks(db, q)
    except MarketDataError as exc:
        raise _market_error(exc) from exc


@router.post("/search/guide", response_model=GuidedSearchResponse)
def guided_search(
    body: QuestionBody,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return guide_search(db, body.question)
    except (MarketDataError, LocalModelError) as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/{symbol}", response_model=StockDetail)
def stock_detail(
    symbol: str,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
    interval: Annotated[Literal["1d", "1wk"], Query()] = "1d",
) -> dict:
    try:
        quote = get_quote(db, symbol)
        try:
            candles = get_candles(db, symbol, interval)
        except MarketDataError:
            candles = {
                "interval": interval,
                "candles": [],
                "cached": False,
                "stale": True,
                "fetched_at": quote["fetched_at"],
            }
    except MarketDataError as exc:
        raise _market_error(exc) from exc
    return {
        **quote,
        "interval": candles["interval"],
        "candles": candles["candles"],
        "candles_cached": candles["cached"],
        "candles_stale": candles["stale"],
    }


@router.get("/{symbol}/news", response_model=NewsResponse)
def stock_news(
    symbol: str,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return list_news(db, symbol)
    except MarketDataError as exc:
        raise _market_error(exc) from exc


@router.get("/{symbol}/sentiment", response_model=SentimentResponse)
def stock_sentiment(
    symbol: str,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return analyze_sentiment(db, symbol)
    except MarketDataError as exc:
        raise _market_error(exc) from exc


@router.post("/{symbol}/ask", response_model=AnalysisResponse)
def ask_stock(
    symbol: str,
    body: QuestionBody,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> dict:
    try:
        return ask_about_symbol(db, symbol, body.question)
    except (MarketDataError, LocalModelError) as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
