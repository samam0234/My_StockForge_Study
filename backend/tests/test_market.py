from app.services.market import MarketDataError, build_quote, normalize_news_item


def test_quote_computes_change_from_previous_close():
    quote = build_quote(
        "AAPL",
        {"last_price": 110, "previous_close": 100, "last_volume": 20},
        {"shortName": "Apple", "marketCap": 1000, "currency": "USD"},
    )
    assert quote["name"] == "Apple"
    assert quote["change"] == 10
    assert quote["change_percent"] == 10


def test_missing_price_is_not_found():
    try:
        build_quote("ZZ", {}, {})
    except MarketDataError as exc:
        assert exc.status_code == 404
    else:
        raise AssertionError("시세가 없으면 오류가 나야 합니다.")


def test_news_item_accepts_provider_payload_and_legacy_payload():
    modern = normalize_news_item(
        {
            "id": "n1",
            "content": {
                "title": "Apple rallies",
                "summary": "Shares rise",
                "pubDate": "2026-12-01T00:00:00Z",
                "provider": {"displayName": "Reuters"},
                "canonicalUrl": {"url": "https://example.com/a"},
            },
        }
    )
    legacy = normalize_news_item(
        {
            "title": "Apple falls",
            "summary": "After a miss",
            "link": "https://example.com/b",
            "publisher": "Wire",
            "providerPublishTime": 1_700_000_000,
        }
    )
    assert modern is not None and modern["publisher"] == "Reuters"
    assert modern["url"] == "https://example.com/a"
    assert legacy is not None and legacy["publisher"] == "Wire"
    assert legacy["published_at"] is not None
