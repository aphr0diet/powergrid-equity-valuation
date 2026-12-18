"""Run the valuation end to end and export the Excel model.

    python run_valuation.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))

from valuation import plots  # noqa: E402
from valuation.data import base_year, load_assumptions, load_financials, load_peers  # noqa: E402
from valuation.dcf import fcff_valuation, fcfe_valuation, sensitivity  # noqa: E402
from valuation.excel import export  # noqa: E402
from valuation.forecast import build_forecast  # noqa: E402
from valuation.relative import margin_benchmark, multiples_summary  # noqa: E402
from valuation.wacc import cost_of_capital  # noqa: E402


def unlevered_beta(a):
    f = ROOT / "data/beta_regression.csv"
    if f.exists():
        bt = pd.read_csv(f)
        return float(bt["unlevered_beta"].median()), bt, "regression"
    return a["unlevered_beta_fallback"], None, "fallback"


def main():
    fin, a, peers = load_financials(), load_assumptions(), load_peers()
    base = base_year(fin)
    base["ebitda_reported"] = a["ebitda_fy25_reported"]
    beta_u, beta_table, beta_src = unlevered_beta(a)
    base["beta_u"] = beta_u

    mcap = a["share_price"] * base["shares_cr"]
    w = cost_of_capital(a, base, beta_u, mcap)
    fc = build_forecast(a, base, w["pre_tax_cost_of_debt"])
    v_ff = fcff_valuation(fc, a, w["wacc"], base)
    v_fe = fcfe_valuation(fc, a, w["cost_of_equity"], base)
    rel = multiples_summary(peers, base, a["selected_ev_ebitda"])

    waccs = np.round(np.arange(w["wacc"] - 0.015, w["wacc"] + 0.0151, 0.005), 4)
    gs = np.array([0.040, 0.045, 0.050, 0.054, 0.060, 0.065, 0.070])
    sens = sensitivity(fc, a, base, waccs, gs)

    # reverse DCF: (i) the WACC that equates the FCFF value with the market price;
    # (ii) the stable return on capital that does so at the model WACC and growth
    g0 = v_ff["growth"]
    implied_wacc = brentq(lambda r: fcff_valuation(fc, a, r, base)["value_per_share"] - a["share_price"],
                          g0 + 1e-3, 0.25)

    def gap_roc(roc):
        aa = {**a, "stable_return_on_capital": roc, "stable_reinvestment_rate": g0 / roc}
        return fcff_valuation(fc, aa, w["wacc"], base)["value_per_share"] - a["share_price"]
    try:
        implied_roc = brentq(gap_roc, g0 + 1e-3, 1.0)
    except ValueError:
        implied_roc = float("nan")

    out = ROOT / "reports"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    fc.round(1).to_csv(out / "forecast.csv")
    rel.round(2).to_csv(out / "relative_valuation.csv", index=False)
    margin_benchmark(peers, base["ebitda_reported"] / base["revenue"]).to_csv(out / "margin_benchmark.csv", index=False)
    pd.DataFrame(sens, index=waccs, columns=gs).round(1).to_csv(out / "sensitivity_fcff.csv")

    r = rel.set_index("basis")
    plots.football_field([
        ("DCF - FCFF (WACC ±1%)", sens[1, 3], v_ff["value_per_share"], sens[-2, 3]),
        ("DCF - FCFE (±10%)", v_fe["value_per_share"] * 0.9, v_fe["value_per_share"], v_fe["value_per_share"] * 1.1),
        ("EV/EBITDA peers (IQR)", r.loc["q1", "value_per_share"], r.loc["median", "value_per_share"],
         r.loc["q3", "value_per_share"]),
        ("EV/EBITDA selected", r.loc["selected", "value_per_share"] * 0.95, r.loc["selected", "value_per_share"],
         r.loc["selected", "value_per_share"] * 1.05),
    ], a["share_price"], out / "figures/football_field.png")
    plots.fcff_bridge(fc, out / "figures/fcff_profile.png")
    plots.sensitivity_heatmap(sens, waccs, gs, a["share_price"], out / "figures/sensitivity.png")

    results = {
        "beta_source": beta_src,
        "wacc": {k: round(float(v), 5) for k, v in w.items()},
        "fcff": {k: round(float(v), 4) for k, v in v_ff.items()},
        "fcfe": {k: round(float(v), 4) for k, v in v_fe.items()},
        "relative_selected_ev_cr": round(float(r.loc["selected", "enterprise_value"]), 0),
        "relative_selected_value_per_share": round(float(r.loc["selected", "value_per_share"]), 2),
        "relative_peer_median_multiple": round(float(r.loc["median", "ev_ebitda"]), 2),
        "market_ev_cr": round(mcap + base["net_debt"], 0),
        "market_ev_ebitda": round((mcap + base["net_debt"]) / a["ebitda_fy25_reported"], 3),
        "reverse_dcf_implied_wacc": round(float(implied_wacc), 5),
        "reverse_dcf_implied_stable_roc": round(float(implied_roc), 5),
    }
    json.dump(results, open(out / "results.json", "w"), indent=2)

    export(ROOT / "excel/PowerGrid_Valuation_Model.xlsx", fin, a, base, peers, beta_table,
           {"sensitivity": {"wacc": waccs.tolist(), "g": gs.tolist(), "values": sens.tolist()}})
    return results, fc


if __name__ == "__main__":
    res, fc = main()
    print(fc.round(0).T.to_string())
    print(json.dumps(res, indent=2))
