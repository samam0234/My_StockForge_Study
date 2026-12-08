import hashlib
import re

from sqlalchemy.orm import Session

from app.config import settings
from app.constants import DISCLAIMER, LLM_TTL_SECONDS, SECTORS
from app.data.universe import UNIVERSE
from app.models import User
from app.services.cache import is_fresh, read_cache, write_cache
from app.services.llm import SYSTEM_RULES, complete, model_status, parse_search_plan
from app.services.locks import lock_for
from app.services.market import MarketDataError
from app.services.news import analyze_sentiment
from app.services.portfolio import build_portfolio
from app.services.stocks import get_quote, search_stocks


def _key(kind: str, subject: str, question: str, fingerprint: str) -> str:
    digest = hashlib.sha256(f"p2|{question}|{fingerprint}".encode("utf-8")).hexdigest()[:24]
    return f"llm:{kind}:{subject}:{digest}"[:128]


def _cached_answer(db: Session, cache_key: str) -> dict | None:
    row = read_cache(db, cache_key)
    if row is None or not is_fresh(row):
        return None
    payload = dict(row.data)
    payload["cached"] = True
    return payload


def _store_answer(db: Session, cache_key: str, symbol: str | None, payload: dict) -> dict:
    saved = write_cache(db, cache_key, symbol, "llm", payload, LLM_TTL_SECONDS)
    result = dict(saved.data)
    result["cached"] = False
    return result


def _mentions_company(item: dict, quote: dict) -> bool:
    haystack = f"{item.get('title') or ''} {item.get('summary') or ''}".lower()
    needles = {str(quote.get("symbol") or "").lower()}
    skip = {"inc", "corp", "corporation", "company", "group", "incorporated", "limited", "holdings", "class", "common", "stock"}
    for word in re.findall(r"[a-z]{4,}", str(quote.get("name") or "").lower()):
        if word not in skip:
            needles.add(word)
    return any(needle and needle in haystack for needle in needles)


def _stock_context(db: Session, symbol: str) -> tuple[str, str]:
    quote = get_quote(db, symbol)
    try:
        sentiment = analyze_sentiment(db, symbol)
    except MarketDataError:
        sentiment = {"items": [], "summary": {}}
    summary = sentiment.get("summary") or {}
    items = list(sentiment.get("items") or [])
    matched = [item for item in items if _mentions_company(item, quote)]
    used = matched or items[:3]
    lines = [
        f"종목: {quote['symbol']} {quote.get('name')}",
        f"현재가: {quote.get('price')} {quote.get('currency') or ''}",
        f"등락률: {quote.get('change_percent')}",
        f"거래량: {quote.get('volume')}",
        f"시가총액: {quote.get('market_cap')}",
        f"섹터: {quote.get('sector') or '없음'}",
        f"감성 요약: {summary.get('label')} / 점수 {summary.get('signed_score')}",
        "종목명이 들어간 뉴스:" if matched else "종목명이 들어간 뉴스가 거의 없습니다. 피드는 아래 정도입니다:",
    ]
    titles: list[str] = []
    for item in used:
        titles.append(str(item.get("title") or ""))
        summary_text = str(item.get("summary") or "")[:180]
        lines.append(f"- {item.get('title')} | 감성 {item.get('sentiment_label') or '없음'} | {summary_text}")
    if not titles:
        lines.append("- 뉴스 없음")
    fingerprint = f"{quote.get('price')}|{summary.get('label')}|{'|'.join(titles[:3])}"
    return "\n".join(lines), fingerprint


def ask_about_symbol(db: Session, symbol: str, question: str) -> dict:
    context, fingerprint = _stock_context(db, symbol)
    cache_key = _key("stock", symbol.upper(), question, fingerprint)
    cached = _cached_answer(db, cache_key)
    if cached:
        return cached
    with lock_for(cache_key):
        cached = _cached_answer(db, cache_key)
        if cached:
            return cached
        answer = complete(SYSTEM_RULES, f"자료:\n{context}\n\n질문: {question}")
        return _store_answer(
            db,
            cache_key,
            symbol.upper(),
            {
                "subject": symbol.upper(),
                "question": question,
                "answer": answer,
                "model": settings.ollama_model,
                "disclaimer": DISCLAIMER,
            },
        )


def ask_about_portfolio(db: Session, user: User, question: str) -> dict:
    portfolio = build_portfolio(db, user)
    lines = [
        f"평가금액: {portfolio['total_market_value']}",
        f"매입금액: {portfolio['total_cost']}",
        f"손익: {portfolio['total_pnl']}",
        f"감성: {portfolio['sentiment_label']} {portfolio['sentiment_score']}",
        "보유:",
    ]
    for item in portfolio["holdings"]:
        weight = item["weight"]
        weight_text = f"{weight * 100:.1f}%" if isinstance(weight, float) else "없음"
        lines.append(
            f"- {item['symbol']} {item['name']} 수량 {item['quantity']} "
            f"평균 {item['avg_price']} 현재 {item['price']} 비중 {weight_text} "
            f"손익 {item['pnl']} 감성 {item['sentiment_label']}"
        )
    if not portfolio["holdings"]:
        lines.append("- 보유 종목 없음")
    fingerprint = "|".join(
        f"{item['symbol']}:{item['price']}:{item['weight']}" for item in portfolio["holdings"]
    )
    cache_key = _key("portfolio", str(user.id), question, fingerprint or "empty")
    cached = _cached_answer(db, cache_key)
    if cached:
        return cached
    with lock_for(cache_key):
        cached = _cached_answer(db, cache_key)
        if cached:
            return cached
        answer = complete(SYSTEM_RULES, "자료:\n" + "\n".join(lines) + f"\n\n질문: {question}")
        return _store_answer(
            db,
            cache_key,
            None,
            {
                "subject": "portfolio",
                "question": question,
                "answer": answer,
                "model": settings.ollama_model,
                "disclaimer": DISCLAIMER,
            },
        )


def guide_search(db: Session, text: str) -> dict:
    plan_prompt = (
        "사용자의 말을 종목 검색 조건으로만 바꿔라. JSON만 반환한다. "
        '{"query":"짧은 검색어","sectors":["Healthcare"],"reason":"한 문장"} '
        f"sectors는 다음 중에서만 고르거나 빈 배열이다: {', '.join(SECTORS)}. "
        "매수나 매도, 추천이라는 단어를 쓰지 않는다. reason은 검색 조건만 한 문장으로 적는다."
    )
    cache_key = _key("search", "guide", text, "v1")
    cached = _cached_answer(db, cache_key)
    if cached:
        return _search_from_plan(db, cached)
    with lock_for(cache_key):
        cached = _cached_answer(db, cache_key)
        if cached:
            return _search_from_plan(db, cached)
        raw = complete(
            "너는 검색 조건을 JSON으로만 뽑는다. 설명 문장을 JSON 밖에 쓰지 않는다.",
            plan_prompt + f"\n\n말: {text}",
            max_tokens=180,
            json_mode=True,
        )
        plan = parse_search_plan(raw, text)
        stored = _store_answer(db, cache_key, None, plan)
        return _search_from_plan(db, stored)


def _search_from_plan(db: Session, plan: dict) -> dict:
    query = str(plan.get("query") or "").strip()
    found = search_stocks(db, query)
    sectors = [sector for sector in plan.get("sectors") or [] if isinstance(sector, str)]
    results = list(found["results"])
    seen = {item["symbol"] for item in results}
    for asset in UNIVERSE:
        if asset.sector in sectors and asset.symbol not in seen and len(results) < 10:
            results.append(
                {
                    "symbol": asset.symbol,
                    "name": asset.name,
                    "exchange": "universe",
                    "quote_type": asset.sector,
                }
            )
            seen.add(asset.symbol)
    return {
        **found,
        "query": query,
        "results": results,
        "interpretation": str(plan.get("reason") or ""),
        "sectors": sectors,
        "model": settings.ollama_model,
        "answer_cached": bool(plan.get("cached")),
    }


def assistant_status() -> dict:
    status = model_status()
    status["disclaimer"] = DISCLAIMER
    return status
