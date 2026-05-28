import sys
import os
sys.path.append(os.path.abspath("."))

import numpy as np
from src.strategies.base import Strategy


class CrossSectionalMomentum(Strategy):
    def __init__(self, top_quantile=0.2, lookback=252, skip=21):
        self.top_quantile = top_quantile
        self.lookback = lookback
        self.skip = skip

    def generate_weights(self, df):
        df = df.sort_values(["date", "ticker"]).copy()
        df["momentum"] = df.groupby("ticker")["adjusted_close"].transform(
            lambda x: x.shift(self.skip) / x.shift(self.lookback) - 1
        )
        df["weight"] = 0.0
        for current_date, day_data in df.groupby("date"):
            valid = day_data.dropna(subset=["momentum"])
            n = len(valid)
            if n < 5:
                continue
            count = max(int(n * self.top_quantile), 1)
            ranked = valid.sort_values("momentum")
            losers = ranked.head(count).index
            winners = ranked.tail(count).index
            df.loc[winners, "weight"] = 1.0 / count
            df.loc[losers, "weight"] = -1.0 / count
        return df


if __name__ == "__main__":
    from src.storage.database import load_prices

    prices = load_prices()
    strategy = CrossSectionalMomentum()
    result = strategy.generate_weights(prices)
    latest = result[result["date"] == result["date"].max()]
    print(latest[["ticker", "momentum", "weight"]].sort_values("momentum"))

