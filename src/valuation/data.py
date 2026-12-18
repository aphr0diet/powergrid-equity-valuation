from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_financials(path=ROOT / "data/powergrid_financials.csv"):
    df = pd.read_csv(path).set_index("line_item")
    return df[["FY2023-24", "FY2024-25"]].apply(pd.to_numeric, errors="coerce")


def load_assumptions(path=ROOT / "data/assumptions.yaml"):
    return yaml.safe_load(open(path))


def load_peers(path=ROOT / "data/peers.csv"):
    return pd.read_csv(path)


def base_year(fin):
    """Derived FY25 base-year figures."""
    f = fin["FY2024-25"]
    p = fin["FY2023-24"]
    debt = f.borrowings_non_current + f.borrowings_current
    debt_prev = p.borrowings_non_current + p.borrowings_current
    cash = f.cash_and_equivalents + f.other_bank_balances
    ebitda = (f.revenue_from_operations - f.employee_benefits_expense - f.other_expenses)
    nwc = f.trade_receivables - f.trade_payables
    return {
        "revenue": f.revenue_from_operations,
        "ebitda": ebitda,
        "da": f.depreciation_amortisation,
        "ebit": ebitda - f.depreciation_amortisation,
        "interest": f.finance_costs,
        "pat": f.profit_after_tax,
        "equity_book": f.total_equity,
        "debt": debt,
        "avg_debt": (debt + debt_prev) / 2,
        "cash": cash,
        "net_debt": debt - cash,
        "nwc": nwc,
        "shares_cr": f.shares_outstanding,
        "roe": f.profit_after_tax / ((f.total_equity + p.total_equity) / 2),
        "invested_capital": f.total_equity + debt - cash,
    }
