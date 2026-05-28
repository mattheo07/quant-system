import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()


def get_engine():
    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    host = os.getenv("POSTGRES_HOST")
    port = os.getenv("POSTGRES_PORT")
    database = os.getenv("POSTGRES_DB")
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
    return create_engine(url)


def test_connection():
    engine = get_engine()
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print("Connected to PostgreSQL")
        print(version)


def init_schema():
    engine = get_engine()
    with open("src/storage/schemas.sql", "r") as f:
        sql = f.read()
    with engine.begin() as connection:
        connection.execute(text(sql))
    print("Schema initialized")


def save_daily_bars(df):
    engine = get_engine()
    rows = df.to_dict(orient="records")
    insert_sql = text("""
        INSERT INTO daily_bars (ticker, date, open, high, low, close, adjusted_close, volume)
        VALUES (:ticker, :date, :open, :high, :low, :close, :adjusted_close, :volume)
        ON CONFLICT (ticker, date) DO UPDATE SET
            open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            adjusted_close = EXCLUDED.adjusted_close,
            volume = EXCLUDED.volume
    """)
    with engine.begin() as connection:
        connection.execute(insert_sql, rows)
    print(f"Saved {len(rows)} rows to daily_bars")


def get_latest_date(ticker):
    engine = get_engine()
    query = text("SELECT MAX(date) FROM daily_bars WHERE ticker = :ticker")
    with engine.connect() as connection:
        result = connection.execute(query, {"ticker": ticker})
        latest = result.fetchone()[0]
    return latest


def load_prices(tickers=None):
    engine = get_engine()
    if tickers is None:
        query = "SELECT ticker, date, adjusted_close, volume FROM daily_bars ORDER BY ticker, date"
        df = pd.read_sql(query, engine, parse_dates=["date"])
    else:
        placeholders = ",".join([f"'{t}'" for t in tickers])
        query = f"SELECT ticker, date, adjusted_close, volume FROM daily_bars WHERE ticker IN ({placeholders}) ORDER BY ticker, date"
        df = pd.read_sql(query, engine, parse_dates=["date"])
    return df


if __name__ == "__main__":
    test_connection()
    init_schema()