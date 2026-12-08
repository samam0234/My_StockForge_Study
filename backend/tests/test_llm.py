from app.constants import DISCLAIMER
from app.services.assistant import _mentions_company
from app.services.llm import SYSTEM_RULES, extract_json, normalize_sectors, parse_search_plan


def test_extracts_json_from_fenced_text():
    payload = extract_json('설명\n```json\n{"query":"AAPL","sectors":["Healthcare"]}\n```')
    assert payload["query"] == "AAPL"


def test_sectors_accept_korean_aliases_and_drop_unknowns():
    assert normalize_sectors(["헬스케어", "Healthcare", "Magic"]) == ["Healthcare"]


def test_broken_plan_falls_back_to_the_original_sentence():
    plan = parse_search_plan("그냥 문장입니다", "배당 헬스케어")
    assert plan["query"] == "배당 헬스케어"
    assert plan["sectors"] == []


def test_company_mention_keeps_the_named_firm():
    quote = {"symbol": "AAPL", "name": "Apple Inc."}
    assert _mentions_company({"title": "Buffett still owns Apple", "summary": ""}, quote)
    assert not _mentions_company({"title": "Cloudflare jumps on quantum news", "summary": ""}, quote)


def test_rules_forbid_trade_orders():
    assert "매수" in SYSTEM_RULES
    assert DISCLAIMER == "본 서비스는 투자 권유가 아니며 교육·참고용입니다."
