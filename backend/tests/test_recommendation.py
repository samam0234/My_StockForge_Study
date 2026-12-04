from app.services.recommendation import HoldingContext, ProfileContext, build_recommendation


def test_overweight_holding_is_trimmed():
    result = build_recommendation(
        ProfileContext("low", "medium", ()),
        [HoldingContext("NVDA", 0.5)],
        {"NVDA": -0.4},
    )
    assert result["adjustments"][0]["symbol"] == "NVDA"
    assert result["adjustments"][0]["action"] == "decrease"


def test_positive_small_holding_is_increased():
    result = build_recommendation(
        ProfileContext("medium", "medium", ()),
        [HoldingContext("AAPL", 0.02)],
        {"AAPL": 0.8},
    )
    assert result["adjustments"][0]["action"] == "increase"
    assert "AAPL" not in {item["symbol"] for item in result["candidates"]}


def test_positive_candidate_ranks_first():
    result = build_recommendation(
        ProfileContext("high", "long", ("Technology",)),
        [],
        {"NVDA": 0.9, "AAPL": -0.9},
    )
    assert result["candidates"][0]["symbol"] == "NVDA"
    assert result["candidates"][0]["action"] == "watch"


def test_empty_portfolio_still_explains_the_basis():
    result = build_recommendation(ProfileContext("low", "short", ("Utilities",)), [], {})
    assert "보유 종목" in result["summary"]
    assert result["candidates"]
    assert all(item["sector"] == "Utilities" for item in result["candidates"])
