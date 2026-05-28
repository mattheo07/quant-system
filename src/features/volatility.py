import numpy as np


def compute_volatility(df, window=20):
    df = df.sort_values(["ticker", "date"]).copy()
    df[f"volatility_{window}d"] = (
        df.groupby("ticker")["log_return"]
        .rolling(window)
        .std()
        .reset_index(level=0, drop=True)
    )
    return df


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.abspath("."))
    from src.storage.database import load_prices
    from src.features.returns import compute_returns

    prices = load_prices(["AAPL"])
    prices = compute_returns(prices)
    result = compute_volatility(prices, window=20)
    print(result.tail(10))