export const riskLabel: Record<string, string> = {
  low: "보수",
  medium: "중립",
  high: "공격",
};

export const horizonLabel: Record<string, string> = {
  short: "1년 미만",
  medium: "1~5년",
  long: "5년 이상",
};

export const sectorLabel: Record<string, string> = {
  Technology: "기술",
  Communication: "커뮤니케이션",
  "Consumer Discretionary": "임의소비",
  "Consumer Staples": "필수소비",
  Financials: "금융",
  Healthcare: "헬스케어",
  Energy: "에너지",
  Utilities: "유틸리티",
  Industrials: "산업재",
  ETF: "ETF",
};

export const sentimentLabel: Record<string, string> = {
  positive: "긍정",
  neutral: "중립",
  negative: "부정",
};

export const actionLabel: Record<string, string> = {
  increase: "비중 확대 참고",
  decrease: "비중 축소 참고",
  watch: "관심 후보",
};

export function sentimentClass(label: string | null | undefined) {
  if (label === "positive") return "text-pine";
  if (label === "negative") return "text-brick";
  return "text-paper/80";
}
