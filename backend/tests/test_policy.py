from app.constants import DISCLAIMER, NEWS_TTL_SECONDS, QUOTE_TTL_SECONDS, SENTIMENT_TTL_SECONDS
from app.services.sentiment import classify_texts, lexicon_classify


def test_disclaimer_matches_required_phrase():
    assert DISCLAIMER == "본 서비스는 투자 권유가 아니며 교육·참고용입니다."


def test_cache_windows_match_the_plan():
    assert 5 * 60 <= QUOTE_TTL_SECONDS <= 15 * 60
    assert 60 * 60 <= NEWS_TTL_SECONDS <= 2 * 60 * 60
    assert 6 * 60 * 60 <= SENTIMENT_TTL_SECONDS <= 24 * 60 * 60


def test_lexicon_detects_direction():
    assert lexicon_classify("Shares surge after a record profit")["label"] == "positive"
    assert lexicon_classify("Fraud lawsuit sends the stock down")["label"] == "negative"
    assert lexicon_classify("The company held a meeting")["label"] == "neutral"


def test_missing_token_uses_lexicon(monkeypatch):
    monkeypatch.setattr("app.services.sentiment.settings.hf_token", "")
    result = classify_texts(["shares plunge on bankruptcy risk"])
    assert result[0]["source"] == "lexicon"
    assert result[0]["label"] == "negative"
