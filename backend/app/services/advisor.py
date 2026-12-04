from sqlalchemy.orm import Session

from app.constants import DISCLAIMER
from app.models import User
from app.services.market import MarketDataError
from app.services.news import analyze_sentiment
from app.services.portfolio import build_portfolio
from app.services.recommendation import (
    HoldingContext,
    ProfileContext,
    build_recommendation,
    preliminary_symbols,
)


def make_recommendation(db: Session, user: User) -> dict:
    portfolio = build_portfolio(db, user)
    profile_row = user.profile
    profile = ProfileContext(
        risk_tolerance=profile_row.risk_tolerance,
        investment_horizon=profile_row.investment_horizon,
        preferred_sectors=tuple(profile_row.preferred_sectors or []),
    )
    holdings = [
        HoldingContext(symbol=item["symbol"], weight=item["weight"] or 0.0) for item in portfolio["holdings"]
    ]
    sentiments: dict[str, float | None] = {item["symbol"]: item["sentiment_score"] for item in portfolio["holdings"]}
    needed = [holding.symbol for holding in holdings if sentiments.get(holding.symbol) is None]
    needed.extend(symbol for symbol in preliminary_symbols(profile, holdings) if symbol not in sentiments)
    for symbol in needed:
        try:
            payload = analyze_sentiment(db, symbol)
            sentiments[symbol] = payload["summary"]["signed_score"]
        except MarketDataError:
            sentiments[symbol] = None
    result = build_recommendation(profile, holdings, sentiments)
    return {
        "risk_tolerance": profile.risk_tolerance,
        "investment_horizon": profile.investment_horizon,
        "preferred_sectors": list(profile.preferred_sectors),
        "summary": result["summary"],
        "adjustments": result["adjustments"],
        "candidates": result["candidates"],
        "disclaimer": DISCLAIMER,
    }
