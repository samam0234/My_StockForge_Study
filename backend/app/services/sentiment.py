import logging
import re

import httpx

from app.config import settings

logger = logging.getLogger("stockforge.sentiment")

POSITIVE = {
    "beat",
    "beats",
    "growth",
    "surge",
    "rally",
    "upgrade",
    "record",
    "profit",
    "gains",
    "gain",
    "bullish",
    "outperform",
    "strong",
    "soar",
    "jump",
    "jumps",
    "rises",
    "rose",
    "optimism",
}
NEGATIVE = {
    "miss",
    "misses",
    "lawsuit",
    "drop",
    "drops",
    "fall",
    "falls",
    "fell",
    "downgrade",
    "fraud",
    "loss",
    "losses",
    "bearish",
    "weak",
    "plunge",
    "cuts",
    "cut",
    "recall",
    "investigation",
    "bankruptcy",
    "decline",
    "declines",
}
LABELS = {"positive", "negative", "neutral"}


def signed_score(label: str | None, score: float | None) -> float:
    if label == "positive":
        return float(score or 0)
    if label == "negative":
        return -float(score or 0)
    return 0.0


def lexicon_classify(text: str) -> dict[str, float | str]:
    words = set(re.findall(r"[a-zA-Z']+", text.lower()))
    positive = len(words & POSITIVE)
    negative = len(words & NEGATIVE)
    if positive > negative:
        label = "positive"
        score = min(0.55 + 0.1 * positive, 0.9)
    elif negative > positive:
        label = "negative"
        score = min(0.55 + 0.1 * negative, 0.9)
    else:
        label = "neutral"
        score = 0.5
    return {"label": label, "score": score, "source": "lexicon"}


def _best_label(choices: list[dict]) -> dict[str, float | str]:
    best = max(choices, key=lambda item: float(item.get("score") or 0))
    label = str(best.get("label") or "neutral").lower()
    if label not in LABELS:
        label = "neutral"
    return {"label": label, "score": float(best.get("score") or 0), "source": "finbert"}


def classify_finbert(texts: list[str]) -> list[dict[str, float | str]]:
    response = httpx.post(
        settings.hf_api_url,
        headers={"Authorization": f"Bearer {settings.hf_token}"},
        json={"inputs": texts, "parameters": {"truncation": True}, "options": {"wait_for_model": True}},
        timeout=60,
    )
    response.raise_for_status()
    payload = response.json()
    if isinstance(payload, dict):
        raise RuntimeError(str(payload.get("error") or "감성 분석 응답을 해석하지 못했습니다."))
    results: list[dict[str, float | str]] = []
    for item in payload:
        if isinstance(item, dict) and "label" in item:
            choices = [item]
        elif isinstance(item, list):
            choices = [choice for choice in item if isinstance(choice, dict)]
        else:
            choices = []
        if not choices:
            results.append({"label": "neutral", "score": 0.5, "source": "finbert"})
        else:
            results.append(_best_label(choices))
    if len(results) != len(texts):
        raise RuntimeError("감성 분석 결과 수가 입력과 다릅니다.")
    return results


def classify_texts(texts: list[str]) -> list[dict[str, float | str]]:
    if not texts:
        return []
    if settings.hf_token:
        try:
            return classify_finbert(texts)
        except Exception:
            logger.warning("FinBERT 호출에 실패해 사전 기반 감성으로 대체합니다.", exc_info=True)
    return [lexicon_classify(text) for text in texts]
