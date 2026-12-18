from __future__ import annotations

from .beta import relever


def cost_of_capital(a, base, beta_u, market_cap):
    tax = a["tax_rate"]
    de = base["debt"] / market_cap
    beta_l = relever(beta_u, de, tax)
    ke = a["risk_free_rate"] + beta_l * a["equity_risk_premium"]
    kd = a["pre_tax_cost_of_debt"] or base["interest"] / base["avg_debt"]
    we = market_cap / (market_cap + base["debt"])
    wacc = we * ke + (1 - we) * kd * (1 - tax)
    return {"beta_unlevered": beta_u, "market_de": de, "beta_levered": beta_l, "cost_of_equity": ke,
            "pre_tax_cost_of_debt": kd, "after_tax_cost_of_debt": kd * (1 - tax),
            "weight_equity": we, "weight_debt": 1 - we, "wacc": wacc}
