from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import NewsResponse, SearchResponse, SentimentResponse, StockDetail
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
