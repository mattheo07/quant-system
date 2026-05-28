import numpy as np


def compute_returns(df):
    df = df.sort_values(["ticker", "date"]).copy()
    df["simple_return"] = df.groupby("ticker")["adjusted_close"].pct_change()
    df["log_return"] = df.groupby("ticker")["adjusted_close"].transform(
        lambda x: np.log(x / x.shift(1))
    )
    return df


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.abspath("."))
    from src.storage.database import load_prices

    prices = load_prices(["AAPL", "MSFT"])
    result = compute_returns(prices)
    print(result.tail(10))