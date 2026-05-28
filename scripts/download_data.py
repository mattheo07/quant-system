import sys
import os
import time
from datetime import date

sys.path.append(os.path.abspath("."))

from src.ingestion.alpaca_client import fetch_daily_bars
from src.storage.database import save_daily_bars


UNIVERSE = [
    # Technology
    "AAPL", "MSFT", "NVDA", "AVGO", "ORCL", "CRM", "ADBE", "CSCO", "AMD", "INTC",
    # Communication / Internet
    "GOOGL", "META", "NFLX", "DIS", "CMCSA",
    # Consumer Discretionary
    "AMZN", "TSLA", "HD", "MCD", "NKE", "SBUX", "LOW",
    # Consumer Staples
    "WMT", "PG", "KO", "PEP", "COST",
    # Financials
    "JPM", "BAC", "WFC", "GS", "MS", "V", "MA", "AXP",
    # Healthcare
    "JNJ", "UNH", "PFE", "MRK", "ABBV", "TMO", "LLY", "RVMD",
    # Energy
    "XOM", "CVX", "COP",
    # Industrials
    "CAT", "BA", "HON", "GE",
    # Utilities / Other
    "NEE",
]


def run(tickers, start_date, end_date):
    for ticker in tickers:
        try:
            print(f"Fetching {ticker} from {start_date} to {end_date}")
            df = fetch_daily_bars(ticker, start_date, end_date)
            if len(df) == 0:
                print(f"No data for {ticker}, skipping")
                continue
            print(f"Fetched {len(df)} rows for {ticker}")
            save_daily_bars(df)
        except Exception as e:
            print(f"ERROR on {ticker}: {e}")
        time.sleep(0.5)
    print("Done")


if __name__ == "__main__":
    today = date.today().isoformat()
    run(UNIVERSE, "2015-01-01", today)
