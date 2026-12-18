import numpy as np
import pandas as pd
import pytest

from valuation.beta import regression_beta, relever, unlever
from valuation.data import base_year, load_assumptions, load_financials, load_peers
from valuation.dcf import discount_factors, fcff_valuation, stable_growth_fcfe, stable_growth_fcff
from valuation.forecast import build_forecast
from valuation.relative import multiples_summary
from valuation.wacc import cost_of_capital


@pytest.fixture(scope="module")
def model():
    fin, a = load_financials(), load_assumptions()
    base = base_year(fin)
    base["ebitda_reported"] = a["ebitda_fy25_reported"]
    w = cost_of_capital(a, base, a["unlevered_beta_fallback"], a["share_price"] * base["shares_cr"])
    fc = build_forecast(a, base, w["pre_tax_cost_of_debt"])
    return fin, a, base, w, fc


def test_balance_sheet_inputs(model):
    _, _, base, _, _ = model
    assert base["debt"] == pytest.approx(109857.95 + 21107.01)
    assert base["net_debt"] == pytest.approx(base["debt"] - 3796.79 - 6280.45)
    assert 0.06 < base["interest"] / base["avg_debt"] < 0.075


def test_hamada_round_trip():
    assert relever(unlever(0.8, 0.6, 0.25), 0.6, 0.25) == pytest.approx(0.8)


def test_regression_beta_recovers_slope():
    rng = np.random.default_rng(0)
    m = pd.Series(rng.normal(0, 0.02, 500))
    s = 0.7 * m + pd.Series(rng.normal(0, 0.01, 500))
    assert regression_beta(s, m)["beta"] == pytest.approx(0.7, abs=0.05)


def test_wacc_between_kd_and_ke(model):
    _, _, _, w, _ = model
    assert w["after_tax_cost_of_debt"] < w["wacc"] < w["cost_of_equity"]
    assert w["weight_equity"] + w["weight_debt"] == pytest.approx(1)


def test_forecast_identities(model):
    _, a, base, w, fc = model
    assert np.allclose(fc.fcff, fc.nopat - (fc.capex - fc.da + fc.delta_nwc))
    assert np.allclose(fc.closing_debt.diff().iloc[1:], fc.net_borrowing.iloc[1:])
    assert fc.revenue.iloc[0] == pytest.approx(base["revenue"] * (1 + a["revenue_growth"][0]))


def test_fundamental_growth(model):
    _, a, _, _, _ = model
    assert stable_growth_fcff(a) == pytest.approx(a["stable_reinvestment_rate"] * a["stable_return_on_capital"])
    assert stable_growth_fcfe(a) == pytest.approx(a["stable_retention_ratio"] * a["stable_roe"])


def test_gordon_terminal_value(model):
    _, a, base, w, fc = model
    v = fcff_valuation(fc, a, w["wacc"], base)
    g = v["growth"]
    expected_tv = fc.nopat.iloc[-1] * (1 + g) * (1 - a["stable_reinvestment_rate"]) / (w["wacc"] - g)
    assert v["terminal_value"] == pytest.approx(expected_tv)
    assert v["enterprise_value"] == pytest.approx(v["pv_explicit"] + v["pv_terminal"])


def test_growth_above_wacc_rejected(model):
    _, a, base, w, fc = model
    with pytest.raises(ValueError):
        fcff_valuation(fc, {**a, "stable_reinvestment_rate": 2.0}, w["wacc"], base)


def test_relative_valuation_headline(model):
    _, a, base, _, _ = model
    rel = multiples_summary(load_peers(), base, a["selected_ev_ebitda"]).set_index("basis")
    assert rel.loc["selected", "enterprise_value"] == pytest.approx(397_000, rel=0.002)


def test_discount_factors():
    assert discount_factors(0.1, 2) == pytest.approx([1 / 1.1, 1 / 1.21])
