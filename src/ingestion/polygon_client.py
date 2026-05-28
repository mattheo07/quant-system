import os
import pandas as pd
from dotenv import load_dotenv
from polygon import RESTClient

load_dotenv()


def fetch_daily_bars(ticker, start_date, end_date):
    client = RESTClient(os.getenv("POLYGON_API_KEY"))
    bars = client.get_aggs(
        ticker=ticker,
        multiplier=1,
        timespan="day",
        from_=start_date,
        to=end_date,
        adjusted=True,
        limit=50000,
    )
    rows = []
    for bar in bars:
        rows.append({
            "ticker": ticker,
            "date": pd.to_datetime(bar.timestamp, unit="ms").date(),
            "open": bar.open,
            "high": bar.high,
            "low": bar.low,
            "close": bar.close,
            "adjusted_close": bar.close,
            "volume": bar.volume,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = fetch_daily_bars("AAPL", "2022-01-01", "2022-03-01")
    print(df.head())
    print(f"Got {len(df)} rows")