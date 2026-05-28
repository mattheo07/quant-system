import sys
import os
import time
from datetime import date, timedelta

sys.path.append(os.path.abspath("."))

from src.ingestion.alpaca_client import fetch_daily_bars
from src.storage.database import save_daily_bars, get_latest_date
from scripts.download_data import UNIVERSE


def update(tickers):
    today = date.today()
    for ticker in tickers:
        try:
            latest = get_latest_date(ticker)
            if latest is None:
                start = date(2015, 1, 1)
            else:
                start = latest + timedelta(days=1)
            if start > today:
                print(f"{ticker} already up to date")
                continue
            start_str = start.isoformat()
            today_str = today.isoformat()
            print(f"Updating {ticker} from {start_str}")
            df = fetch_daily_bars(ticker, start_str, today_str)
            if len(df) == 0:
                print(f"No new data for {ticker}")
                continue
            print(f"Fetched {len(df)} new rows for {ticker}")
            save_daily_bars(df)
        except Exception as e:
            print(f"ERROR on {ticker}: {e}")
        time.sleep(0.5)
    print("Update complete")


if __name__ == "__main__":
    update(UNIVERSE)