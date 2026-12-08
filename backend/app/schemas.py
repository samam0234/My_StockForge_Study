from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    email: EmailStr


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class ProfileUpdate(BaseModel):
    risk_tolerance: Literal["low", "medium", "high"]
    investment_horizon: Literal["short", "medium", "long"]
    preferred_sectors: list[str] = Field(default_factory=list)


class ProfileOut(BaseModel):
    risk_tolerance: Literal["low", "medium", "high"]
    investment_horizon: Literal["short", "medium", "long"]
    preferred_sectors: list[str]
    sectors: list[str]


class SearchHit(BaseModel):
    symbol: str
    name: str
    exchange: str
    quote_type: str


class SearchResponse(BaseModel):
    query: str
    results: list[SearchHit]
    cached: bool
    stale: bool
    fetched_at: datetime


class Candle(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class StockDetail(BaseModel):
    symbol: str
    name: str
    price: float
    change: float
    change_percent: float
    volume: float | None
    market_cap: float | None
    currency: str | None
    exchange: str | None
    sector: str | None
    industry: str | None
    previous_close: float | None
    open: float | None
    day_high: float | None
    day_low: float | None
    cached: bool
    stale: bool
    fetched_at: datetime
    interval: Literal["1d", "1wk"]
    candles: list[Candle]
    candles_cached: bool
    candles_stale: bool


class NewsItem(BaseModel):
    id: str
    title: str
    summary: str
    url: str | None
    publisher: str | None
    published_at: str | None
    sentiment_label: str | None
    sentiment_score: float | None
    sentiment_source: str | None


class NewsResponse(BaseModel):
    symbol: str
    items: list[NewsItem]
    cached: bool
    stale: bool


class SentimentSummary(BaseModel):
    label: str | None
    signed_score: float | None
    positive: int
    neutral: int
    negative: int
    source: str | None


class SentimentResponse(BaseModel):
    symbol: str
    items: list[NewsItem]
    summary: SentimentSummary
    cached: bool
    stale: bool
    source: str | None


class HoldingBody(BaseModel):
    symbol: str = Field(min_length=1, max_length=16)
    quantity: float = Field(gt=0)
    avg_price: float = Field(ge=0)


class HoldingUpdate(BaseModel):
    quantity: float = Field(gt=0)
    avg_price: float = Field(ge=0)


class HoldingOut(BaseModel):
    id: int
    symbol: str
    name: str | None
    quantity: float
    avg_price: float
    price: float | None
    market_value: float | None
    cost: float
    pnl: float | None
    pnl_percent: float | None
    weight: float | None
    sentiment_label: str | None
    sentiment_score: float | None
    stale: bool = False


class PortfolioOut(BaseModel):
    holdings: list[HoldingOut]
    total_market_value: float
    total_cost: float
    total_pnl: float | None
    total_pnl_percent: float | None
    sentiment_label: str | None
    sentiment_score: float | None
    prices_partial: bool


class AdviceItem(BaseModel):
    symbol: str
    name: str
    sector: str
    action: Literal["increase", "decrease", "watch"]
    score: float
    weight: float
    sentiment_label: str | None
    sentiment_score: float | None
    reason: str


class RecommendationOut(BaseModel):
    risk_tolerance: Literal["low", "medium", "high"]
    investment_horizon: Literal["short", "medium", "long"]
    preferred_sectors: list[str]
    summary: str
    adjustments: list[AdviceItem]
    candidates: list[AdviceItem]
    disclaimer: str


class QuestionBody(BaseModel):
    question: str = Field(min_length=2, max_length=400)


class AnalysisResponse(BaseModel):
    subject: str
    question: str
    answer: str
    model: str
    cached: bool
    disclaimer: str


class GuidedSearchResponse(BaseModel):
    query: str
    results: list[SearchHit]
    cached: bool
    stale: bool
    fetched_at: datetime
    interpretation: str
    sectors: list[str]
    model: str
    answer_cached: bool


class AssistantStatus(BaseModel):
    model: str
    available: bool
    disclaimer: str
