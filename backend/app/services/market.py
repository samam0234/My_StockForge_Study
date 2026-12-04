import hashlib
import math
import re
from datetime import datetime, timezone
from typing import Any

from app.data.universe import UNIVERSE


class MarketDataError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


def clean_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(number) or math.isinf(number):
        return None
    return number


def first_number(*values: Any) -> float | None:
    for value in values:
        number = clean_float(value)
        if number is not None:
            return number
    return None


def news_hash(title: str, summary: str) -> str:
    return hashlib.sha256(f"{title}|{summary}".encode("utf-8")).hexdigest()


def normalize_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not re.fullmatch(r"[A-Z0-9.\-]{1,16}", normalized):
        raise MarketDataError("종목 코드 형식이 올바르지 않습니다.", 422)
    return normalized


def build_quote(symbol: str, fast: dict[str, Any], info: dict[str, Any]) -> dict[str, Any]:
    price = first_number(fast.get("last_price"), info.get("regularMarketPrice"), info.get("currentPrice"))
    previous = first_number(
        fast.get("previous_close"),
        info.get("regularMarketPreviousClose"),
        info.get("previousClose"),
    )
    if price is None:
        raise MarketDataError(f"{symbol} 시세를 찾지 못했습니다.", 404)
    change = price - previous if previous is not None else 0.0
    change_percent = (change / previous * 100) if previous else 0.0
    name = info.get("shortName") or info.get("longName") or symbol
    return {
        "symbol": symbol,
        "name": str(name),
        "price": price,
        "change": change,
        "change_percent": change_percent,
        "volume": first_number(fast.get("last_volume"), info.get("volume"), info.get("regularMarketVolume")),
        "market_cap": first_number(info.get("marketCap"), fast.get("market_cap")),
        "currency": fast.get("currency") or info.get("currency"),
        "exchange": fast.get("exchange") or info.get("exchange"),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "previous_close": previous,
        "open": first_number(fast.get("open"), info.get("open"), info.get("regularMarketOpen")),
        "day_high": first_number(fast.get("day_high"), info.get("dayHigh"), info.get("regularMarketDayHigh")),
        "day_low": first_number(fast.get("day_low"), info.get("dayLow"), info.get("regularMarketDayLow")),
    }


def build_candles(frame: Any) -> list[dict[str, Any]]:
    if frame is None or getattr(frame, "empty", True):
        return []
    rows: list[dict[str, Any]] = []
    for index, row in frame.iterrows():
        close = clean_float(row.get("Close"))
        if close is None:
            continue
        stamp = index.date().isoformat() if hasattr(index, "date") else str(index)[:10]
        rows.append(
            {
                "date": stamp,
                "open": clean_float(row.get("Open")) or close,
                "high": clean_float(row.get("High")) or close,
                "low": clean_float(row.get("Low")) or close,
                "close": close,
                "volume": clean_float(row.get("Volume")) or 0,
            }
        )
    return rows


def _published_text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()
    text = str(value).strip()
    return text or None


def normalize_news_item(raw: dict[str, Any]) -> dict[str, Any] | None:
    content = raw.get("content") if isinstance(raw.get("content"), dict) else raw
    title = str(content.get("title") or raw.get("title") or "").strip()
    if not title:
        return None
    summary = str(content.get("summary") or content.get("description") or raw.get("summary") or "").strip()
    publisher = None
    provider = content.get("provider")
    if isinstance(provider, dict):
        publisher = provider.get("displayName")
    publisher = publisher or raw.get("publisher")
    url = None
    for key in ("canonicalUrl", "clickThroughUrl"):
        value = content.get(key)
        if isinstance(value, dict) and value.get("url"):
            url = value["url"]
            break
    url = url or content.get("link") or raw.get("link")
    digest = news_hash(title, summary)
    external_id = str(raw.get("id") or content.get("id") or digest)
    if len(external_id) > 180:
        external_id = digest
    return {
        "external_id": external_id,
        "news_hash": digest,
        "title": title,
        "summary": summary,
        "url": str(url) if url else None,
        "publisher": str(publisher) if publisher else None,
        "published_at": _published_text(content.get("pubDate") or content.get("displayTime") or raw.get("providerPublishTime")),
    }


SECTOR_QUERY = {
    "기술": "Technology",
    "커뮤니케이션": "Communication",
    "임의소비": "Consumer Discretionary",
    "필수소비": "Consumer Staples",
    "금융": "Financials",
    "헬스케어": "Healthcare",
    "에너지": "Energy",
    "유틸리티": "Utilities",
    "산업재": "Industrials",
}


def local_search(query: str) -> list[dict[str, str]]:
    needle = " ".join(query.lower().split())
    if not needle:
        return []
    sector_name = next((english for korean, english in SECTOR_QUERY.items() if korean in query), None)
    matches: list[dict[str, str]] = []
    for asset in UNIVERSE:
        if (
            needle in asset.symbol.lower()
            or needle in asset.name.lower()
            or needle in asset.sector.lower()
            or asset.sector == sector_name
        ):
            matches.append(
                {
                    "symbol": asset.symbol,
                    "name": asset.name,
                    "exchange": "universe",
                    "quote_type": asset.sector,
                }
            )
    return matches


def merge_search(query: str, remote: list[dict[str, Any]]) -> list[dict[str, str]]:
    merged: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in local_search(query):
        merged.append(item)
        seen.add(item["symbol"])
    for quote in remote:
        symbol = str(quote.get("symbol") or "").upper()
        if not symbol or symbol in seen:
            continue
        seen.add(symbol)
        name = quote.get("shortname") or quote.get("shortName") or quote.get("longname") or quote.get("longName") or symbol
        merged.append(
            {
                "symbol": symbol,
                "name": str(name),
                "exchange": str(quote.get("exchange") or quote.get("exchDisp") or ""),
                "quote_type": str(quote.get("quoteType") or quote.get("typeDisp") or ""),
            }
        )
    return merged[:10]


def _mapping_from_fast_info(info: Any) -> dict[str, Any]:
    keys = ("last_price", "previous_close", "open", "day_high", "day_low", "last_volume", "currency", "market_cap", "exchange")
    data: dict[str, Any] = {}
    for key in keys:
        value = None
        try:
            value = info[key]
        except Exception:
            value = getattr(info, key, None)
        data[key] = value
    return data


def fetch_quote_payload(symbol: str) -> dict[str, Any]:
    import yfinance as yf

    ticker = yf.Ticker(symbol)
    fast = _mapping_from_fast_info(ticker.fast_info)
    try:
        info = ticker.info or {}
    except Exception:
        info = {}
    if not isinstance(info, dict):
        info = {}
    return build_quote(symbol, fast, info)


def fetch_candles_payload(symbol: str, interval: str) -> list[dict[str, Any]]:
    import yfinance as yf

    period = "6mo" if interval == "1d" else "2y"
    frame = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=False)
    candles = build_candles(frame)
    if not candles:
        raise MarketDataError(f"{symbol} 차트 데이터를 찾지 못했습니다.", 404)
    return candles


def fetch_news_payload(symbol: str) -> list[dict[str, Any]]:
    import yfinance as yf

    raw_items = yf.Ticker(symbol).news or []
    items: list[dict[str, Any]] = []
    for raw in raw_items:
        if not isinstance(raw, dict):
            continue
        item = normalize_news_item(raw)
        if item is not None:
            items.append(item)
        if len(items) == 8:
            break
    return items


def fetch_remote_search(query: str) -> list[dict[str, Any]]:
    import yfinance as yf

    search = yf.Search(query, max_results=8)
    quotes = getattr(search, "quotes", None) or []
    return [quote for quote in quotes if isinstance(quote, dict)]
