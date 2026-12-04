from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import aware, utcnow
from app.models import StockCache


def read_cache(db: Session, cache_key: str) -> StockCache | None:
    return db.scalar(select(StockCache).where(StockCache.cache_key == cache_key))


def is_fresh(row: StockCache) -> bool:
    return aware(row.expires_at) > utcnow()


def write_cache(
    db: Session,
    cache_key: str,
    symbol: str | None,
    kind: str,
    data: dict,
    ttl_seconds: int,
) -> StockCache:
    now = utcnow()
    row = read_cache(db, cache_key)
    if row is None:
        row = StockCache(
            cache_key=cache_key,
            symbol=symbol,
            kind=kind,
            data=data,
            fetched_at=now,
            expires_at=now + timedelta(seconds=ttl_seconds),
        )
        db.add(row)
    else:
        row.symbol = symbol
        row.kind = kind
        row.data = data
        row.fetched_at = now
        row.expires_at = now + timedelta(seconds=ttl_seconds)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        row = read_cache(db, cache_key)
        if row is None:
            raise
    db.refresh(row)
    return row
