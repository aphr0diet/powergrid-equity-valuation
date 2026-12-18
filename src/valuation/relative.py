from __future__ import annotations

import pandas as pd


def multiples_summary(peers: pd.DataFrame, base, selected):
    m = peers["ev_ebitda_ttm"]
    stats = {"min": m.min(), "q1": m.quantile(0.25), "median": m.median(), "q3": m.quantile(0.75), "max": m.max()}
    rows = []
    for k, v in {**stats, "selected": selected}.items():
        ev = v * base["ebitda_reported"]
        rows.append({"basis": k, "ev_ebitda": v, "enterprise_value": ev,
                     "equity_value": ev - base["net_debt"],
                     "value_per_share": (ev - base["net_debt"]) / base["shares_cr"]})
    return pd.DataFrame(rows)


def margin_benchmark(peers: pd.DataFrame, own_margin):
    out = peers[["company", "segment", "ebitda_margin", "ev_ebitda_ttm"]].copy()
    out.loc[len(out)] = ["Power Grid", "Transmission (regulated)", own_margin, None]
    return out.sort_values("ebitda_margin", ascending=False)
