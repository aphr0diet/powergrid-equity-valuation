"""Regression betas and Hamada (un)levering."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm


def regression_beta(stock_ret: pd.Series, market_ret: pd.Series):
    """OLS of stock on market excess-free returns; returns beta, its s.e., R^2 and n."""
    df = pd.concat([stock_ret, market_ret], axis=1, join="inner").dropna()
    X = sm.add_constant(df.iloc[:, 1])
    fit = sm.OLS(df.iloc[:, 0], X).fit()
    return {"beta": fit.params.iloc[1], "se": fit.bse.iloc[1], "r2": fit.rsquared, "n": int(fit.nobs)}


def unlever(beta_l, de, tax):
    return beta_l / (1 + (1 - tax) * de)


def relever(beta_u, de, tax):
    return beta_u * (1 + (1 - tax) * de)


def blume_adjust(beta):
    return 0.67 * beta + 0.33


def fetch_and_regress(peers: pd.DataFrame, market="^NSEI", start="2023-06-01", end="2025-05-30",
                      freq="W-FRI", tax=0.2517):
    """Download prices with yfinance (needs internet) and estimate peer betas.

    Weekly returns over two years balance estimation error against stale
    capital structure; the Blume adjustment shrinks raw betas towards one.
    """
    import yfinance as yf
    tickers = list(peers.ticker) + [market]
    px = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)["Close"]
    ret = px.resample(freq).last().pct_change().dropna(how="all")
    rows = []
    for _, r in peers.iterrows():
        if r.ticker not in ret:
            continue
        b = regression_beta(ret[r.ticker], ret[market])
        bu = unlever(b["beta"], r.debt_to_equity, tax)
        rows.append({"company": r.company, "ticker": r.ticker, "raw_beta": b["beta"], "se": b["se"],
                     "r2": b["r2"], "n_weeks": b["n"], "adjusted_beta": blume_adjust(b["beta"]),
                     "debt_to_equity": r.debt_to_equity, "unlevered_beta": bu})
    return pd.DataFrame(rows)
