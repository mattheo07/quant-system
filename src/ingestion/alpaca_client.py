import os
import pandas as pd
from dotenv import load_dotenv
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame

load_dotenv()


def fetch_daily_bars(ticker, start_date, end_date):
    client = StockHistoricalDataClient( 
        os.getenv("ALPACA_API_KEY"),
        os.getenv("ALPACA_SECRET_KEY"),
    )
    request = StockBarsRequest(
        symbol_or_symbols=ticker,
        timeframe=TimeFrame.Day,
        start=start_date,
        end=end_date,
    )
    bars = client.get_stock_bars(request)
    rows = []
    for bar in bars[ticker]:
        rows.append({
            "ticker": ticker,
            "date": bar.timestamp.date(),
            "open": bar.open,
            "high": bar.high,
            "low": bar.low,
            "close": bar.close,
            "adjusted_close": bar.close,
            "volume": int(bar.volume),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = fetch_daily_bars("AAPL", "2022-01-01", "2022-03-01")
    print(df.head())
    print(f"Got {len(df)} rows")