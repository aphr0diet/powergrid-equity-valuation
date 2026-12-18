# Power Grid Corporation of India — DCF & Relative Valuation

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YOUR_USERNAME/powergrid-equity-valuation/blob/main/notebooks/02_dcf_and_relative_valuation.ipynb)
[![tests](https://github.com/YOUR_USERNAME/powergrid-equity-valuation/actions/workflows/tests.yml/badge.svg)](https://github.com/YOUR_USERNAME/powergrid-equity-valuation/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Excel](https://img.shields.io/badge/Excel-formula--driven-217346)

An intrinsic and relative valuation of **Power Grid Corporation of India Ltd (NSE: POWERGRID)**, India's central transmission utility, as of 30 May 2025 using audited FY2024-25 consolidated results. I built it for *Business Analysis & Valuation* at BITS Pilani Hyderabad.

It covers:

* a **5-year FCFF and FCFE model** (FY26–FY30) with debt roll-forward;
* a **bottom-up WACC**: regression betas of listed power peers, unlevered with Hamada and relevered at Power Grid's market D/E;
* **terminal growth derived from fundamentals**: g = reinvestment rate × RoC for FCFF and g = retention × ROE for FCFE, with no assumed perpetual growth rate;
* **relative valuation** on EV/EBITDA and EBITDA margins against sector peers;
* a **reverse DCF** showing what the market price implies;
* an **Excel workbook with live formulas** ([`excel/PowerGrid_Valuation_Model.xlsx`](excel/PowerGrid_Valuation_Model.xlsx)), generated from the same inputs and checked against Python in the tests.

## Results

| | Value |
|---|---|
| FY25 revenue / reported EBITDA | Rs 45,792 Cr / Rs 40,531 Cr |
| Cost of equity / WACC | 11.04% / 9.14% |
| Stable growth (both routes) | 5.4% |
| **Relative: 9.8× EV/EBITDA → enterprise value** | **Rs 3,97,204 Cr** (Rs 297 / share) |
| DCF – FCFF value per share | Rs 144 (TV = 88% of EV) |
| DCF – FCFE value per share | Rs 226 |
| Market price / market EV | Rs 296.9 / Rs 3,97,023 Cr |
| Reverse DCF: market-implied WACC | 7.84% |

<p align="center"><img src="reports/figures/football_field.png" width="75%"/></p>
<p align="center">
  <img src="reports/figures/fcff_profile.png" width="48%"/>
  <img src="reports/figures/sensitivity.png" width="44%"/>
</p>

### Interpretation

1. **Relative valuation lands at market.** At 9.8× FY25 EBITDA, the implied EV is about Rs 3.97 lakh Cr, the same as the market EV. The selected multiple sits below the broad peer median because peers like NHPC, JSW Energy and Adani Energy Solutions trade on renewable-growth premia. Power Grid's returns are capped by CERC tariff regulation, so it is closer to the regulated subset (CESC, NTPC). The reasoning is in [`docs/relative_valuation.md`](docs/relative_valuation.md).
2. **The DCF base case is below market**, and the reason is useful. The stable return on capital (9.0%) is almost equal to the WACC (9.14%), so growth adds almost no value: the sensitivity row at the base WACC is flat across g. The market price only makes sense at about a 7.8% WACC. In other words, investors treat Power Grid's regulated, pass-through cash flows as close to bond-like.
3. **FCFE > FCFF per share** because the 70:30 debt-funding norm makes net borrowing a large positive term in every forecast year. The equity route captures cheap regulated debt that the WACC route spreads across the whole capital base.

## Method

```
Inputs (data/assumptions.yaml, data/powergrid_financials.csv, data/peers.csv)
   │
   ├─ Bottom-up beta ── weekly peer returns vs NIFTY 50 (2y) → β_L → unlever (Hamada) → median β_u
   │                    → relever at Power Grid market D/E → CAPM K_e
   ├─ WACC ─────────── K_e, K_d = finance cost / avg borrowings, market-value weights
   ├─ Forecast ─────── revenue (capitalisation-led) → EBITDA → NOPAT; capex, ΔNWC; debt roll-forward
   ├─ DCF ──────────── FCFF @ WACC, FCFE @ K_e; Gordon terminal value with fundamental g
   ├─ Relative ─────── peer EV/EBITDA distribution, margin benchmark, selected multiple
   └─ Checks ──────── sensitivity grid, reverse DCF, Excel ↔ Python reconciliation
```

Formulas and assumptions with sources are in [`docs/methodology.md`](docs/methodology.md).

## Reproduce

```bash
pip install -r requirements.txt
python run_valuation.py      # writes reports/ and excel/PowerGrid_Valuation_Model.xlsx
pytest -q                    # 11 unit tests + Excel/Python reconciliation (needs LibreOffice)
```

Open `notebooks/01_bottom_up_beta.ipynb` in Colab to re-estimate peer betas. It needs internet access and writes `data/beta_regression.csv`, which `run_valuation.py` then uses instead of the fallback β_u = 0.50.

## Layout

```
├── data/
│   ├── powergrid_financials.csv   # FY24 & FY25 consolidated (audited)
│   ├── assumptions.yaml           # every forecast and market input
│   └── peers.csv                  # peer multiples, margins, D/E
├── src/valuation/
│   ├── data.py  beta.py  wacc.py  forecast.py  dcf.py  relative.py
│   ├── excel.py                   # formula-driven workbook export
│   └── plots.py
├── notebooks/  01_bottom_up_beta.ipynb · 02_dcf_and_relative_valuation.ipynb
├── excel/PowerGrid_Valuation_Model.xlsx
├── reports/                       # results.json, forecast, sensitivity, figures
├── docs/  methodology.md · relative_valuation.md
└── tests/
```

## Limitations

* **Peer inputs.** `data/peers.csv` is an approximate May-2025 snapshot. Refresh it (notebook 01) before relying on the peer statistics.
* **Book debt as a proxy for market debt.** Most of Power Grid's borrowing is fixed-rate bonds, so market value may differ from book.
* **Simplified revenue.** Revenue is driven by aggregate growth rates rather than an explicit regulated-asset-base and CERC tariff build-up (return on equity + O&M + depreciation + interest). Modelling the tariff components directly is the obvious next step.
* **Unmodelled cash flows.** Dividends from JVs, the telecom and consultancy segments, and InvIT monetisation are not modelled separately.

## References

* Damodaran, A. (2012). *Investment Valuation*, 3rd ed., Wiley. Ch. 8 (beta), 12 (terminal value), 14–15 (FCFE/FCFF), 18 (multiples).
* Koller, T., Goedhart, M. & Wessels, D. (2020). *Valuation: Measuring and Managing the Value of Companies*, 7th ed., McKinsey & Co.
* Hamada, R. (1972). The effect of the firm's capital structure on the systematic risk of common stocks. *Journal of Finance*, 27(2).
* Blume, M. (1971). On the assessment of risk. *Journal of Finance*, 26(1).
* Power Grid Corporation of India Ltd. *Audited Financial Results FY2024-25* (19 May 2025) and *Integrated Annual Report 2024-25*.
* CERC (Terms and Conditions of Tariff) Regulations, 2024.

---
Rebuilt in December 2026 from my original coursework model (originally Excel-only), whose files were lost.
