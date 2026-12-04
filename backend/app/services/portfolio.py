from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Holding, User
from app.services.market import MarketDataError, normalize_symbol
from app.services.news import cached_signed_score
from app.services.stocks import get_quote


class PortfolioError(Exception):
    def __init__(self, message: str, status_code: int):
        super().__init__(message)
        self.status_code = status_code


def _label_from_signed(score: float | None) -> str | None:
    if score is None:
        return None
    if score > 0.15:
        return "positive"
    if score < -0.15:
        return "negative"
    return "neutral"


def build_portfolio(db: Session, user: User) -> dict:
    rows = list(db.scalars(select(Holding).where(Holding.user_id == user.id).order_by(Holding.symbol)).all())
    drafted: list[dict] = []
    total_cost = 0.0
    priced_cost = 0.0
    total_market = 0.0
    partial = False
    for row in rows:
        quantity = float(row.quantity)
        avg_price = float(row.avg_price)
        cost = quantity * avg_price
        total_cost += cost
        try:
            quote = get_quote(db, row.symbol)
            price = float(quote["price"])
            name = quote.get("name")
        except MarketDataError:
            quote = None
            price = None
            name = row.symbol
            partial = True
        market_value = quantity * price if price is not None else None
        if market_value is None:
            partial = True
        else:
            total_market += market_value
            priced_cost += cost
        sentiment = cached_signed_score(db, row.symbol)
        drafted.append(
            {
                "id": row.id,
                "symbol": row.symbol,
                "name": name,
                "quantity": quantity,
                "avg_price": avg_price,
                "price": price,
                "market_value": market_value,
                "cost": cost,
                "sentiment_score": sentiment,
                "sentiment_label": _label_from_signed(sentiment),
                "stale": bool(quote and quote.get("stale")),
            }
        )
    for item in drafted:
        market_value = item["market_value"]
        if market_value is None or total_market == 0:
            item["weight"] = None
            item["pnl"] = None
            item["pnl_percent"] = None
        else:
            item["weight"] = market_value / total_market
            item["pnl"] = market_value - item["cost"]
            item["pnl_percent"] = (item["pnl"] / item["cost"] * 100) if item["cost"] else None
    weighted_scores: list[tuple[float, float]] = []
    for item in drafted:
        if item["sentiment_score"] is None or item["market_value"] is None:
            continue
        weighted_scores.append((item["market_value"], item["sentiment_score"]))
    sentiment_score = None
    if weighted_scores and total_market:
        sentiment_score = sum(value * score for value, score in weighted_scores) / sum(value for value, _ in weighted_scores)
    if not rows or partial:
        total_pnl = None
        total_pnl_percent = None
    else:
        total_pnl = total_market - priced_cost
        total_pnl_percent = (total_pnl / priced_cost * 100) if priced_cost else None
    return {
        "holdings": drafted,
        "total_market_value": total_market if rows else 0.0,
        "total_cost": total_cost,
        "total_pnl": total_pnl,
        "total_pnl_percent": total_pnl_percent,
        "sentiment_label": _label_from_signed(sentiment_score),
        "sentiment_score": sentiment_score,
        "prices_partial": partial,
    }


def _holding_payload(db: Session, user: User, symbol: str) -> dict:
    portfolio = build_portfolio(db, user)
    for item in portfolio["holdings"]:
        if item["symbol"] == symbol:
            return item
    raise PortfolioError("보유 종목을 찾지 못했습니다.", 404)


def add_holding(db: Session, user: User, symbol: str, quantity: float, avg_price: float) -> dict:
    normalized = normalize_symbol(symbol)
    exists = db.scalar(select(Holding).where(Holding.user_id == user.id, Holding.symbol == normalized))
    if exists is not None:
        raise PortfolioError("이미 보유 중인 종목입니다. 수정으로 수량과 평균 매입가를 바꾸세요.", 409)
    get_quote(db, normalized)
    db.add(Holding(user_id=user.id, symbol=normalized, quantity=quantity, avg_price=avg_price))
    db.commit()
    return _holding_payload(db, user, normalized)


def update_holding(db: Session, user: User, holding_id: int, quantity: float, avg_price: float) -> dict:
    row = db.scalar(select(Holding).where(Holding.id == holding_id, Holding.user_id == user.id))
    if row is None:
        raise PortfolioError("보유 종목을 찾지 못했습니다.", 404)
    row.quantity = quantity
    row.avg_price = avg_price
    db.commit()
    return _holding_payload(db, user, row.symbol)


def delete_holding(db: Session, user: User, holding_id: int) -> None:
    row = db.scalar(select(Holding).where(Holding.id == holding_id, Holding.user_id == user.id))
    if row is None:
        raise PortfolioError("보유 종목을 찾지 못했습니다.", 404)
    db.delete(row)
    db.commit()
