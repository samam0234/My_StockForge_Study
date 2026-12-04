from dataclasses import dataclass

from app.data.universe import UNIVERSE, Asset


@dataclass(frozen=True)
class ProfileContext:
    risk_tolerance: str
    investment_horizon: str
    preferred_sectors: tuple[str, ...]


@dataclass(frozen=True)
class HoldingContext:
    symbol: str
    weight: float


RISK_FIT = {
    ("low", "low"): 1.25,
    ("low", "medium"): 0.85,
    ("low", "high"): 0.45,
    ("medium", "low"): 0.95,
    ("medium", "medium"): 1.15,
    ("medium", "high"): 0.9,
    ("high", "low"): 0.7,
    ("high", "medium"): 1.0,
    ("high", "high"): 1.3,
}
AGGRESSION = {"low": 0.7, "medium": 1.0, "high": 1.25}
TARGET_WEIGHT = {"low": 0.10, "medium": 0.15, "high": 0.20}
MAX_WEIGHT = {"low": 0.20, "medium": 0.30, "high": 0.40}
RISK_LABEL = {"low": "낮음", "medium": "중간", "high": "높음"}
PROFILE_LABEL = {"low": "보수", "medium": "중립", "high": "공격"}


def target_weight(risk: str) -> float:
    return TARGET_WEIGHT[risk]


def max_weight(risk: str) -> float:
    return MAX_WEIGHT[risk]


def weight_of(holdings: list[HoldingContext], symbol: str) -> float:
    for holding in holdings:
        if holding.symbol == symbol:
            return holding.weight
    return 0.0


def filter_pool(profile: ProfileContext, holdings: list[HoldingContext]) -> list[Asset]:
    held = {holding.symbol for holding in holdings}
    if not profile.preferred_sectors:
        return list(UNIVERSE)
    selected = [asset for asset in UNIVERSE if asset.sector in profile.preferred_sectors or asset.symbol in held]
    return selected or list(UNIVERSE)


def risk_multiplier(profile: ProfileContext, asset: Asset) -> float:
    fit = RISK_FIT[(profile.risk_tolerance, asset.risk)]
    if profile.investment_horizon == "short" and asset.risk == "high":
        fit *= 0.8
    if profile.investment_horizon == "long" and profile.risk_tolerance == "high" and asset.risk == "high":
        fit *= 1.1
    if profile.preferred_sectors:
        fit *= 1.2 if asset.sector in profile.preferred_sectors else 0.75
    return fit


def score_asset(profile: ProfileContext, asset: Asset, weight: float, sentiment: float | None) -> float:
    sentiment_value = 0.0 if sentiment is None else sentiment
    underweight = max(0.0, target_weight(profile.risk_tolerance) - weight)
    return sentiment_value * AGGRESSION[profile.risk_tolerance] * risk_multiplier(profile, asset) + underweight


def preliminary_symbols(profile: ProfileContext, holdings: list[HoldingContext], limit: int = 5) -> list[str]:
    held_enough = {holding.symbol for holding in holdings if holding.weight >= 0.03}
    scored: list[tuple[float, str]] = []
    for asset in filter_pool(profile, holdings):
        if asset.symbol in held_enough:
            continue
        weight = weight_of(holdings, asset.symbol)
        scored.append((score_asset(profile, asset, weight, None), asset.symbol))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [symbol for _, symbol in scored[:limit]]


def _label(score: float | None) -> str | None:
    if score is None:
        return None
    if score > 0.15:
        return "positive"
    if score < -0.15:
        return "negative"
    return "neutral"


def _sentiment_phrase(sentiment: float | None) -> str:
    if sentiment is None:
        return "최근 감성 점수가 없어 위험 성향과 비중만 반영했습니다."
    if sentiment > 0.15:
        return "최근 뉴스 감성이 긍정 쪽입니다."
    if sentiment < -0.15:
        return "최근 뉴스 감성이 부정 쪽입니다."
    return "최근 뉴스 감성은 중립에 가깝습니다."


def build_recommendation(
    profile: ProfileContext,
    holdings: list[HoldingContext],
    sentiments: dict[str, float | None],
) -> dict:
    assets = {asset.symbol: asset for asset in UNIVERSE}
    cap = max_weight(profile.risk_tolerance)
    target = target_weight(profile.risk_tolerance)
    adjustments: list[dict] = []
    for holding in holdings:
        sentiment = sentiments.get(holding.symbol)
        asset = assets.get(holding.symbol)
        action = None
        reason = None
        if holding.weight > cap:
            action = "decrease"
            reason = f"비중이 {holding.weight * 100:.1f}%로, {PROFILE_LABEL[profile.risk_tolerance]} 성향의 종목 상한 {cap * 100:.0f}%를 넘습니다."
        elif sentiment is not None and sentiment < -0.15 and holding.weight > target:
            action = "decrease"
            reason = "뉴스 감성이 부정이고 현재 비중이 목표보다 큽니다."
        elif sentiment is not None and sentiment > 0.2 and holding.weight < target * 0.6:
            action = "increase"
            reason = "뉴스 감성이 긍정이고 현재 비중이 목표보다 낮습니다."
        elif asset is not None and profile.risk_tolerance == "low" and asset.risk == "high" and holding.weight > target:
            action = "decrease"
            reason = "보수 성향보다 가격 변동이 큰 종목의 비중이 큽니다."
        if action is None or reason is None:
            continue
        adjustments.append(
            {
                "symbol": holding.symbol,
                "name": asset.name if asset else holding.symbol,
                "sector": asset.sector if asset else "기타",
                "action": action,
                "score": round(score_asset(profile, asset, holding.weight, sentiment), 4) if asset else 0,
                "weight": holding.weight,
                "sentiment_label": _label(sentiment),
                "sentiment_score": sentiment,
                "reason": reason,
            }
        )

    adjusted = {item["symbol"] for item in adjustments}
    candidates: list[dict] = []
    for asset in filter_pool(profile, holdings):
        weight = weight_of(holdings, asset.symbol)
        if weight >= 0.03 or asset.symbol in adjusted:
            continue
        sentiment = sentiments.get(asset.symbol)
        score = score_asset(profile, asset, weight, sentiment)
        candidates.append(
            {
                "symbol": asset.symbol,
                "name": asset.name,
                "sector": asset.sector,
                "action": "watch",
                "score": round(score, 4),
                "weight": weight,
                "sentiment_label": _label(sentiment),
                "sentiment_score": sentiment,
                "reason": " ".join(
                    (
                        _sentiment_phrase(sentiment),
                        f"현재 비중은 {weight * 100:.1f}%입니다.",
                        f"자산 위험도는 {RISK_LABEL[asset.risk]}이고 섹터는 {asset.sector}입니다.",
                    )
                ),
            }
        )
    candidates.sort(key=lambda item: (-item["score"], item["symbol"]))
    candidates = candidates[:5]
    risk_label = PROFILE_LABEL[profile.risk_tolerance]
    if holdings:
        summary = (
            f"{risk_label} 성향, 최근 감성, 현재 비중을 함께 봤습니다. "
            f"비중 조정 참고 {len(adjustments)}건, 관심 후보 {len(candidates)}건입니다."
        )
    else:
        summary = f"{risk_label} 성향 기준으로 보유 종목이 없어 관심 후보만 골랐습니다."
    return {"summary": summary, "adjustments": adjustments, "candidates": candidates}
