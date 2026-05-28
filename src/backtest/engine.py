import sys
import os
sys.path.append(os.path.abspath("."))

import numpy as np
import pandas as pd


def run_backtest(weights_df, cost_per_trade=0.0005, weight_col="weight"):
    df = weights_df.sort_values(["date", "ticker"]).copy()

    df["daily_return"] = df.groupby("ticker")["adjusted_close"].pct_change()

    weight_panel = df.pivot(index="date", columns="ticker", values=weight_col).fillna(0.0)
    return_panel = df.pivot(index="date", columns="ticker", values="daily_return").fillna(0.0)

    month = weight_panel.index.to_period("M")
    is_month_end = pd.Series(month, index=weight_panel.index)
    is_month_end = is_month_end != is_month_end.shift(-1)
    rebalance_weights = weight_panel.copy()
    rebalance_weights[~is_month_end] = np.nan
    rebalance_weights = rebalance_weights.ffill().fillna(0.0)

    lagged_weights = rebalance_weights.shift(1).fillna(0.0)

    gross_returns = (lagged_weights * return_panel).sum(axis=1)

    weight_changes = lagged_weights.diff().abs().sum(axis=1)
    costs = weight_changes * cost_per_trade

    net_returns = gross_returns - costs

    equity = (1 + net_returns).cumprod()

    results = pd.DataFrame({
        "gross_return": gross_returns,
        "cost": costs,
        "net_return": net_returns,
        "equity": equity,
    })
    return results


def performance_stats(results):
    net = results["net_return"]
    equity = results["equity"]

    trading_days = 252
    total_return = equity.iloc[-1] - 1
    n_years = len(net) / trading_days
    annual_return = (equity.iloc[-1]) ** (1 / n_years) - 1
    annual_vol = net.std() * np.sqrt(trading_days)
    sharpe = annual_return / annual_vol if annual_vol != 0 else 0

    running_max = equity.cummax()
    drawdown = equity / running_max - 1
    max_drawdown = drawdown.min()

    stats = {
        "Total Return": f"{total_return:.1%}",
        "Annualized Return": f"{annual_return:.1%}",
        "Annualized Volatility": f"{annual_vol:.1%}",
        "Sharpe Ratio": f"{sharpe:.2f}",
        "Max Drawdown": f"{max_drawdown:.1%}",
    }
    return stats


if __name__ == "__main__":
    from src.storage.database import load_prices
    from src.features.returns import compute_returns
    from src.features.volatility import compute_volatility
    from src.strategies.momentum_xs import CrossSectionalMomentum
    from src.portfolio.sizing import apply_inverse_vol_sizing

    prices = load_prices()
    prices = compute_returns(prices)
    prices = compute_volatility(prices, window=20)

    strategy = CrossSectionalMomentum()
    weights = strategy.generate_weights(prices)
    sized = apply_inverse_vol_sizing(weights)

    print("EQUAL WEIGHT")
    print("=" * 30)
    results_equal = run_backtest(sized, weight_col="weight")
    for k, v in performance_stats(results_equal).items():
        print(f"{k}: {v}")

    print("\nINVERSE VOL WEIGHT")
    print("=" * 30)
    results_sized = run_backtest(sized, weight_col="sized_weight")
    for k, v in performance_stats(results_sized).items():
        print(f"{k}: {v}")