import { query } from "@solidjs/router";
import type { NewsResponse, Portfolio, Recommendation, SearchResponse, SentimentResponse, StockDetail } from "./types";
import { api } from "./api";

export const getPortfolio = query(async (version: number) => {
  void version;
  return api<Portfolio>("/portfolio");
}, "portfolio");

export const searchStocks = query(async (q: string) => {
  return api<SearchResponse>(`/stocks/search?q=${encodeURIComponent(q)}`);
}, "stock-search");

export const getStock = query(async (symbol: string, interval: string) => {
  return api<StockDetail>(`/stocks/${encodeURIComponent(symbol)}?interval=${interval}`);
}, "stock");

export const getNews = query(async (symbol: string) => {
  return api<NewsResponse>(`/stocks/${encodeURIComponent(symbol)}/news`);
}, "stock-news");

export const getSentiment = query(async (symbol: string) => {
  return api<SentimentResponse>(`/stocks/${encodeURIComponent(symbol)}/sentiment`);
}, "stock-sentiment");

export const getRecommendation = query(async (version: number) => {
  void version;
  return api<Recommendation>("/recommendation");
}, "recommendation");
