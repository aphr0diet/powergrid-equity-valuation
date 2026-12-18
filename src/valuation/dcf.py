"""FCFF and FCFE discounted-cash-flow models with fundamental terminal growth."""
from __future__ import annotations

import numpy as np


def stable_growth_fcff(a):
    return a["stable_reinvestment_rate"] * a["stable_return_on_capital"]


def stable_growth_fcfe(a):
    return a["stable_retention_ratio"] * a["stable_roe"]


def discount_factors(rate, n, mid_year=False):
    t = np.arange(1, n + 1) - (0.5 if mid_year else 0.0)
    return (1 + rate) ** -t


def fcff_valuation(fc, a, wacc, base):
    g = stable_growth_fcff(a)
    if g >= wacc:
        raise ValueError("terminal growth must be below WACC")
    n = len(fc)
    df = discount_factors(wacc, n)
    terminal_fcff = fc["nopat"].iloc[-1] * (1 + g) * (1 - a["stable_reinvestment_rate"])
    tv = terminal_fcff / (wacc - g)
    pv_explicit = float((fc["fcff"].to_numpy() * df).sum())
    pv_tv = float(tv * df[-1])
    ev = pv_explicit + pv_tv
    equity = ev - base["net_debt"]
    return {"growth": g, "terminal_fcff": terminal_fcff, "terminal_value": tv, "pv_explicit": pv_explicit,
            "pv_terminal": pv_tv, "enterprise_value": ev, "equity_value": equity,
            "value_per_share": equity / base["shares_cr"], "tv_share_of_ev": pv_tv / ev,
            "implied_ev_ebitda": ev / base["ebitda"]}


def fcfe_valuation(fc, a, ke, base):
    g = stable_growth_fcfe(a)
    if g >= ke:
        raise ValueError("terminal growth must be below cost of equity")
    n = len(fc)
    df = discount_factors(ke, n)
    terminal_fcfe = fc["pat"].iloc[-1] * (1 + g) * (1 - a["stable_retention_ratio"])
    tv = terminal_fcfe / (ke - g)
    pv_explicit = float((fc["fcfe"].to_numpy() * df).sum())
    pv_tv = float(tv * df[-1])
    equity = pv_explicit + pv_tv + base["cash"]
    return {"growth": g, "terminal_fcfe": terminal_fcfe, "terminal_value": tv, "pv_explicit": pv_explicit,
            "pv_terminal": pv_tv, "equity_value": equity, "value_per_share": equity / base["shares_cr"],
            "tv_share_of_equity": pv_tv / equity}


def sensitivity(fc, a, base, wacc_grid, g_grid):
    """FCFF value per share over (WACC, g) holding the explicit forecast fixed."""
    out = np.empty((len(wacc_grid), len(g_grid)))
    n = len(fc)
    for i, w in enumerate(wacc_grid):
        df = discount_factors(w, n)
        pv = (fc["fcff"].to_numpy() * df).sum()
        for j, g in enumerate(g_grid):
            rr = g / a["stable_return_on_capital"]
            tv = fc["nopat"].iloc[-1] * (1 + g) * (1 - rr) / (w - g)
            out[i, j] = (pv + tv * df[-1] - base["net_debt"]) / base["shares_cr"]
    return out
