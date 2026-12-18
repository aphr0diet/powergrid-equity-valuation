"""Five-year explicit forecast with debt roll-forward."""
from __future__ import annotations

import numpy as np
import pandas as pd


def build_forecast(a, base, kd):
    yrs = a["forecast_years"]
    n = len(yrs)
    t = a["tax_rate"]
    rev = base["revenue"] * np.cumprod(1 + np.array(a["revenue_growth"]))
    ebitda = rev * np.array(a["ebitda_margin"])
    da = rev * np.array(a["da_pct_revenue"])
    ebit = ebitda - da
    nopat = ebit * (1 - t)
    capex = np.array(a["capex_cr"], dtype=float)
    d_rev = np.diff(np.r_[base["revenue"], rev])
    d_nwc = a["nwc_pct_delta_revenue"] * d_rev
    reinvestment = capex - da + d_nwc
    fcff = nopat - reinvestment

    # debt grows with the debt-funded share of net reinvestment
    debt = np.empty(n)
    interest = np.empty(n)
    opening = base["debt"]
    for i in range(n):
        interest[i] = kd * opening
        debt[i] = opening + a["debt_funding_share"] * reinvestment[i]
        opening = debt[i]
    net_borrowing = np.diff(np.r_[base["debt"], debt])
    pat = (ebit - interest) * (1 - t)
    fcfe = fcff - interest * (1 - t) + net_borrowing

    return pd.DataFrame({
        "revenue": rev, "ebitda": ebitda, "da": da, "ebit": ebit, "nopat": nopat,
        "capex": capex, "delta_nwc": d_nwc, "reinvestment": reinvestment, "fcff": fcff,
        "interest": interest, "closing_debt": debt, "net_borrowing": net_borrowing,
        "pat": pat, "fcfe": fcfe,
    }, index=pd.Index(yrs, name="year"))
