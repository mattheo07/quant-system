def compute_momentum(df, lookback=252, skip=21):
    df = df.sort_values(["ticker", "date"]).copy()
    df["momentum"] = df.groupby("ticker")["adjusted_close"].transform(
        lambda x: x.shift(skip) / x.shift(lookback) - 1
    )
    return df


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.abspath("."))
    from src.storage.database import load_prices

    prices = load_prices(["AAPL", "MSFT"])
    result = compute_momentum(prices)
    print(result.tail(10))