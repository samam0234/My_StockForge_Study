from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clock import aware, utcnow
from app.constants import NEWS_TTL_SECONDS, SENTIMENT_TTL_SECONDS
from app.models import NewsSentimentCache
from app.services.cache import is_fresh, read_cache, write_cache
from app.services.locks import lock_for
from app.services.market import MarketDataError, fetch_news_payload, normalize_symbol
from app.services.sentiment import classify_texts, signed_score


def _summary(rows: list[NewsSentimentCache]) -> dict:
    scored = [row for row in rows if row.sentiment_label and row.sentiment_score is not None]
    counts = {"positive": 0, "neutral": 0, "negative": 0}
    for row in scored:
        if row.sentiment_label in counts:
            counts[row.sentiment_label] += 1
    signed = None
    label = None
    if scored:
        signed = sum(signed_score(row.sentiment_label, float(row.sentiment_score)) for row in scored) / len(scored)
        if signed > 0.15:
            label = "positive"
        elif signed < -0.15:
            label = "negative"
        else:
            label = "neutral"
    sources = {row.sentiment_source for row in scored if row.sentiment_source}
    if len(sources) == 1:
        source = sources.pop()
    elif sources:
        source = "mixed"
    else:
        source = None
    return {
        "label": label,
        "signed_score": signed,
        "positive": counts["positive"],
        "neutral": counts["neutral"],
        "negative": counts["negative"],
        "source": source,
    }


def _public_item(row: NewsSentimentCache) -> dict:
    fresh = row.sentiment_expires_at is not None and aware(row.sentiment_expires_at) > utcnow()
    return {
        "id": row.external_id,
        "title": row.title,
        "summary": row.summary,
        "url": row.url,
        "publisher": row.publisher,
        "published_at": row.published_at,
        "sentiment_label": row.sentiment_label if fresh else None,
        "sentiment_score": float(row.sentiment_score) if fresh and row.sentiment_score is not None else None,
        "sentiment_source": row.sentiment_source if fresh else None,
    }


def _rows(db: Session, symbol: str) -> list[NewsSentimentCache]:
    return list(
        db.scalars(
            select(NewsSentimentCache)
            .where(NewsSentimentCache.symbol == symbol)
            .order_by(NewsSentimentCache.published_at.desc(), NewsSentimentCache.id.desc())
        ).all()
    )


def _fresh_rows(rows: list[NewsSentimentCache]) -> list[NewsSentimentCache]:
    now = utcnow()
    fresh = [row for row in rows if aware(row.news_expires_at) > now]
    fresh.sort(key=lambda row: row.published_at or "", reverse=True)
    return fresh


def _marker_fresh(db: Session, symbol: str) -> bool:
    marker = read_cache(db, f"news-list:{symbol}")
    return marker is not None and is_fresh(marker)


def refresh_news(db: Session, symbol: str) -> tuple[list[NewsSentimentCache], bool, bool]:
    normalized = normalize_symbol(symbol)
    if _marker_fresh(db, normalized):
        return _fresh_rows(_rows(db, normalized)), False, True
    with lock_for(f"news:{normalized}"):
        if _marker_fresh(db, normalized):
            return _fresh_rows(_rows(db, normalized)), False, True
        existing = _rows(db, normalized)
        try:
            payload = fetch_news_payload(normalized)
            deduped = []
            seen_ids: set[str] = set()
            for item in payload:
                if item["external_id"] in seen_ids:
                    continue
                seen_ids.add(item["external_id"])
                deduped.append(item)
            payload = deduped
        except Exception as exc:
            if existing:
                return existing, True, True
            raise MarketDataError("뉴스를 가져오지 못했습니다.") from exc
        now = utcnow()
        expires = now + timedelta(seconds=NEWS_TTL_SECONDS)
        seen: list[str] = []
        for item in payload:
            row = db.scalar(
                select(NewsSentimentCache).where(
                    NewsSentimentCache.symbol == normalized,
                    NewsSentimentCache.external_id == item["external_id"],
                )
            )
            if row is None:
                row = NewsSentimentCache(
                    symbol=normalized,
                    external_id=item["external_id"],
                    news_hash=item["news_hash"],
                    title=item["title"],
                    summary=item["summary"],
                    url=item["url"],
                    publisher=item["publisher"],
                    published_at=item["published_at"],
                    news_expires_at=expires,
                )
                db.add(row)
            else:
                row.news_hash = item["news_hash"]
                row.title = item["title"]
                row.summary = item["summary"]
                row.url = item["url"]
                row.publisher = item["publisher"]
                row.published_at = item["published_at"]
                row.news_expires_at = expires
            seen.append(item["external_id"])
        for row in existing:
            if row.external_id not in seen:
                row.news_expires_at = now
        db.commit()
        write_cache(db, f"news-list:{normalized}", normalized, "news", {"count": len(seen)}, NEWS_TTL_SECONDS)
        return _fresh_rows(_rows(db, normalized)), False, False


def list_news(db: Session, symbol: str) -> dict:
    rows, stale, cached = refresh_news(db, symbol)
    return {"symbol": normalize_symbol(symbol), "items": [_public_item(row) for row in rows], "cached": cached, "stale": stale}


def cached_signed_score(db: Session, symbol: str) -> float | None:
    rows = _rows(db, normalize_symbol(symbol))
    now = utcnow()
    fresh = [
        row
        for row in rows
        if row.sentiment_label and row.sentiment_expires_at is not None and aware(row.sentiment_expires_at) > now
    ]
    if not fresh:
        return None
    return _summary(fresh)["signed_score"]


def analyze_sentiment(db: Session, symbol: str) -> dict:
    normalized = normalize_symbol(symbol)
    rows, stale, _cached = refresh_news(db, normalized)
    now = utcnow()
    pending = [
        row
        for row in rows
        if row.sentiment_expires_at is None or aware(row.sentiment_expires_at) <= now
    ]
    analyzed_now = False
    if pending:
        with lock_for(f"sentiment:{normalized}"):
            db.expire_all()
            rows, stale, _cached = refresh_news(db, normalized)
            now = utcnow()
            pending = [
                row
                for row in rows
                if row.sentiment_expires_at is None or aware(row.sentiment_expires_at) <= now
            ][:8]
            if pending:
                texts = [f"{row.title}. {row.summary}".strip() for row in pending]
                results = classify_texts(texts)
                analyzed_at = utcnow()
                expires = analyzed_at + timedelta(seconds=SENTIMENT_TTL_SECONDS)
                for row, result in zip(pending, results, strict=True):
                    row.sentiment_label = str(result["label"])
                    row.sentiment_score = float(result["score"])
                    row.sentiment_source = str(result["source"])
                    row.analyzed_at = analyzed_at
                    row.sentiment_expires_at = expires
                db.commit()
                analyzed_now = True
                rows, stale, _cached = refresh_news(db, normalized)
    public = [_public_item(row) for row in rows]
    summary = _summary(rows)
    return {
        "symbol": normalized,
        "items": public,
        "summary": summary,
        "cached": not analyzed_now,
        "stale": stale,
        "source": summary["source"],
    }
