import sys
import os
sys.path.append(os.path.abspath("."))

import numpy as np


def apply_inverse_vol_sizing(df, vol_col="volatility_20d"):
    df = df.sort_values(["date", "ticker"]).copy()
    df["sized_weight"] = 0.0

    for current_date, day_data in df.groupby("date"):
        active = day_data[(day_data["weight"] != 0) & (day_data[vol_col] > 0)]
        if len(active) == 0:
            continue

        inv_vol = 1.0 / active[vol_col]

        longs = active[active["weight"] > 0]
        shorts = active[active["weight"] < 0]

        if len(longs) > 0:
            long_inv = 1.0 / longs[vol_col]
            long_weights = long_inv / long_inv.sum()
            df.loc[longs.index, "sized_weight"] = long_weights

        if len(shorts) > 0:
            short_inv = 1.0 / shorts[vol_col]
            short_weights = short_inv / short_inv.sum()
            df.loc[shorts.index, "sized_weight"] = -short_weights

    return df


if __name__ == "__main__":
    from src.storage.database import load_prices
    from src.features.returns import compute_returns
    from src.features.volatility import compute_volatility
    from src.strategies.momentum_xs import CrossSectionalMomentum

    prices = load_prices()
    prices = compute_returns(prices)
    prices = compute_volatility(prices, window=20)

    strategy = CrossSectionalMomentum()
    weights = strategy.generate_weights(prices)

    sized = apply_inverse_vol_sizing(weights)
    latest = sized[sized["date"] == sized["date"].max()]
    print(latest[latest["sized_weight"] != 0][["ticker", "volatility_20d", "weight", "sized_weight"]])