export interface TokenResponse {
  access_token: string;
  token_type: string;
  email: string;
}

export interface Profile {
  risk_tolerance: "low" | "medium" | "high";
  investment_horizon: "short" | "medium" | "long";
  preferred_sectors: string[];
  sectors: string[];
}

export interface SearchHit {
  symbol: string;
  name: string;
  exchange: string;
  quote_type: string;
}

export interface SearchResponse {
  query: string;
  results: SearchHit[];
  cached: boolean;
  stale: boolean;
}

export interface Candle {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface StockDetail {
  symbol: string;
  name: string;
  price: number;
  change: number;
  change_percent: number;
  volume: number | null;
  market_cap: number | null;
  currency: string | null;
  exchange: string | null;
  sector: string | null;
  industry: string | null;
  previous_close: number | null;
  open: number | null;
  day_high: number | null;
  day_low: number | null;
  cached: boolean;
  stale: boolean;
  interval: "1d" | "1wk";
  candles: Candle[];
  candles_cached: boolean;
  candles_stale: boolean;
}

export interface NewsItem {
  id: string;
  title: string;
  summary: string;
  url: string | null;
  publisher: string | null;
  published_at: string | null;
  sentiment_label: string | null;
  sentiment_score: number | null;
  sentiment_source: string | null;
}

export interface NewsResponse {
  symbol: string;
  items: NewsItem[];
  cached: boolean;
  stale: boolean;
}

export interface SentimentResponse {
  symbol: string;
  items: NewsItem[];
  summary: {
    label: string | null;
    signed_score: number | null;
    positive: number;
    neutral: number;
    negative: number;
    source: string | null;
  };
  cached: boolean;
  stale: boolean;
  source: string | null;
}

export interface Holding {
  id: number;
  symbol: string;
  name: string | null;
  quantity: number;
  avg_price: number;
  price: number | null;
  market_value: number | null;
  cost: number;
  pnl: number | null;
  pnl_percent: number | null;
  weight: number | null;
  sentiment_label: string | null;
  sentiment_score: number | null;
  stale: boolean;
}

export interface Portfolio {
  holdings: Holding[];
  total_market_value: number;
  total_cost: number;
  total_pnl: number | null;
  total_pnl_percent: number | null;
  sentiment_label: string | null;
  sentiment_score: number | null;
  prices_partial: boolean;
}

export interface Advice {
  symbol: string;
  name: string;
  sector: string;
  action: "increase" | "decrease" | "watch";
  score: number;
  weight: number;
  sentiment_label: string | null;
  sentiment_score: number | null;
  reason: string;
}

export interface Recommendation {
  risk_tolerance: string;
  investment_horizon: string;
  preferred_sectors: string[];
  summary: string;
  adjustments: Advice[];
  candidates: Advice[];
  disclaimer: string;
}

export interface Analysis {
  subject: string;
  question: string;
  answer: string;
  model: string;
  cached: boolean;
  disclaimer: string;
}

export interface GuidedSearch extends SearchResponse {
  interpretation: string;
  sectors: string[];
  model: string;
  answer_cached: boolean;
}
