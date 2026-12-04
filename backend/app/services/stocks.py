import hashlib
from typing import Any

from sqlalchemy.orm import Session

from app.clock import utcnow
from app.constants import CANDLES_TTL_SECONDS, QUOTE_TTL_SECONDS, SEARCH_TTL_SECONDS
from app.services.cache import is_fresh, read_cache, write_cache
from app.services.locks import lock_for
from app.services.market import (
    MarketDataError,
    fetch_candles_payload,
    fetch_quote_payload,
    fetch_remote_search,
    merge_search,
    normalize_symbol,
)


def _load(db: Session, cache_key: str, symbol: str | None, kind: str, ttl: int, loader) -> dict[str, Any]:
    row = read_cache(db, cache_key)
    if row is not None and is_fresh(row):
        return {"data": row.data, "cached": True, "stale": False, "fetched_at": row.fetched_at}
    with lock_for(cache_key):
        row = read_cache(db, cache_key)
        if row is not None and is_fresh(row):
            return {"data": row.data, "cached": True, "stale": False, "fetched_at": row.fetched_at}
        try:
            data = loader()
        except MarketDataError:
            if row is not None:
                return {"data": row.data, "cached": True, "stale": True, "fetched_at": row.fetched_at}
            raise
        except Exception as exc:
            if row is not None:
                return {"data": row.data, "cached": True, "stale": True, "fetched_at": row.fetched_at}
            raise MarketDataError("외부 시세 데이터를 가져오지 못했습니다.") from exc
        saved = write_cache(db, cache_key, symbol, kind, data, ttl)
        return {"data": saved.data, "cached": False, "stale": False, "fetched_at": saved.fetched_at}


def get_quote(db: Session, symbol: str) -> dict[str, Any]:
    normalized = normalize_symbol(symbol)
    loaded = _load(
        db,
        f"quote:{normalized}",
        normalized,
        "quote",
        QUOTE_TTL_SECONDS,
        lambda: fetch_quote_payload(normalized),
    )
    return {**loaded["data"], "cached": loaded["cached"], "stale": loaded["stale"], "fetched_at": loaded["fetched_at"]}


def get_candles(db: Session, symbol: str, interval: str) -> dict[str, Any]:
    normalized = normalize_symbol(symbol)
    if interval not in {"1d", "1wk"}:
        raise MarketDataError("차트 간격은 일봉 또는 주봉만 지원합니다.", 422)
    loaded = _load(
        db,
        f"candles:{normalized}:{interval}",
        normalized,
        "candles",
        CANDLES_TTL_SECONDS,
        lambda: {"interval": interval, "candles": fetch_candles_payload(normalized, interval)},
    )
    return {
        "interval": interval,
        "candles": loaded["data"].get("candles", []),
        "cached": loaded["cached"],
        "stale": loaded["stale"],
        "fetched_at": loaded["fetched_at"],
    }


def search_stocks(db: Session, query: str) -> dict[str, Any]:
    cleaned = " ".join(query.split())
    if not cleaned:
        raise MarketDataError("검색어를 입력하세요.", 422)
    digest = hashlib.sha256(cleaned.lower().encode("utf-8")).hexdigest()[:20]

    def load() -> dict[str, Any]:
        try:
            remote = fetch_remote_search(cleaned)
        except Exception:
            remote = []
        return {"query": cleaned, "results": merge_search(cleaned, remote)}

    loaded = _load(db, f"search:{digest}", None, "search", SEARCH_TTL_SECONDS, load)
    fetched_at = loaded["fetched_at"] or utcnow()
    return {
        "query": cleaned,
        "results": loaded["data"].get("results", []),
        "cached": loaded["cached"],
        "stale": loaded["stale"],
        "fetched_at": fetched_at,
    }
