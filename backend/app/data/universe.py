from dataclasses import dataclass


@dataclass(frozen=True)
class Asset:
    symbol: str
    name: str
    sector: str
    risk: str


UNIVERSE: tuple[Asset, ...] = (
    Asset("AAPL", "Apple", "Technology", "medium"),
    Asset("MSFT", "Microsoft", "Technology", "medium"),
    Asset("NVDA", "NVIDIA", "Technology", "high"),
    Asset("AVGO", "Broadcom", "Technology", "high"),
    Asset("GOOGL", "Alphabet", "Communication", "medium"),
    Asset("META", "Meta", "Communication", "high"),
    Asset("AMZN", "Amazon", "Consumer Discretionary", "high"),
    Asset("TSLA", "Tesla", "Consumer Discretionary", "high"),
    Asset("JPM", "JPMorgan Chase", "Financials", "medium"),
    Asset("V", "Visa", "Financials", "medium"),
    Asset("UNH", "UnitedHealth", "Healthcare", "low"),
    Asset("LLY", "Eli Lilly", "Healthcare", "medium"),
    Asset("JNJ", "Johnson & Johnson", "Healthcare", "low"),
    Asset("PG", "Procter & Gamble", "Consumer Staples", "low"),
    Asset("KO", "Coca-Cola", "Consumer Staples", "low"),
    Asset("WMT", "Walmart", "Consumer Staples", "low"),
    Asset("XOM", "Exxon Mobil", "Energy", "medium"),
    Asset("CVX", "Chevron", "Energy", "medium"),
    Asset("NEE", "NextEra Energy", "Utilities", "low"),
    Asset("DUK", "Duke Energy", "Utilities", "low"),
    Asset("CAT", "Caterpillar", "Industrials", "medium"),
    Asset("HON", "Honeywell", "Industrials", "medium"),
    Asset("SCHD", "Schwab US Dividend Equity ETF", "ETF", "low"),
    Asset("BND", "Vanguard Total Bond Market ETF", "ETF", "low"),
    Asset("VTI", "Vanguard Total Stock Market ETF", "ETF", "low"),
    Asset("QQQ", "Invesco QQQ", "ETF", "high"),
)

BY_SYMBOL = {asset.symbol: asset for asset in UNIVERSE}
