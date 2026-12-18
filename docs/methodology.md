# Methodology

All amounts are in INR crore, consolidated. The valuation date is 30 May 2025 and the base year is FY2024-25.

## 1. Base-year figures

| Item | Definition | FY25 |
|---|---|---|
| Operating EBITDA | Revenue − employee − other expenses | 39,065 |
| Reported EBITDA | Integrated Annual Report (used for multiples) | 40,531 |
| Total debt | Non-current + current borrowings | 1,30,965 |
| Cash | Cash & equivalents + other bank balances | 10,077 |
| Net debt | | 1,20,888 |
| Pre-tax cost of debt | Finance costs / average borrowings | 6.84% |
| ROE | PAT / average equity | 17.3% |
| RoC | EBIT(1−t) / (equity + net debt) | 9.2% |

Operating EBITDA excludes other income. The DCF therefore values only the core business, and cash is added or subtracted separately.

## 2. Cost of capital

**Beta.** For each peer *j*, OLS on weekly returns over two years:

$$ r_{j,t} = \alpha_j + \beta_{L,j}\, r_{m,t} + \varepsilon_{j,t},\qquad m = \text{NIFTY 50} $$

Unlever with Hamada: $\beta_{u,j} = \beta_{L,j}/[1+(1-t)(D/E)_j]$. Take the median across peers, then relever at Power Grid's market D/E (0.47):

$$ \beta_L = \beta_u\,[1+(1-t)\,D/E] $$

**CAPM.** $K_e = R_f + \beta_L\,\text{ERP}$, with $R_f$ = 6.30% (10-year G-sec at the valuation date) and ERP = 7.00% (mature-market premium plus an India country risk premium, in the style of Damodaran's annual estimates).

**WACC.** $\text{WACC} = \frac{E}{D+E}K_e + \frac{D}{D+E}K_d(1-t)$ with market capitalisation for E, book borrowings for D, and $t$ = 25.17% under s.115BAA.

## 3. Forecast

| Driver | FY26 | FY27 | FY28 | FY29 | FY30 | Rationale |
|---|---|---|---|---|---|---|
| Revenue growth | 4.0% | 7.0% | 9.5% | 10.5% | 10.0% | Revenue follows **capitalisation**, which lags capex by 2–3 years. FY25 capitalisation was only Rs 9,014 Cr against Rs 26,255 Cr of capex |
| EBITDA margin | 88.0% | 88.0% | 87.8% | 87.6% | 87.5% | Regulated O&M norms; slight dilution from new TBCB assets |
| D&A / revenue | 28.0% | 27.6% | 27.2% | 27.0% | 26.8% | FY25: 28.2% |
| Capex (Rs Cr) | 28,000 | 32,000 | 35,000 | 35,000 | 32,000 | Inter-state transmission pipeline for renewable integration |
| ΔNWC / Δrevenue | 10% | | | | | Receivables-led |

Debt grows with 70% of net reinvestment (the regulatory 70:30 norm). Interest is charged on opening debt at $K_d$.

$$ \text{FCFF} = \text{EBIT}(1-t) - (\text{Capex} - \text{D\&A} + \Delta\text{NWC}) $$
$$ \text{FCFE} = \text{FCFF} - \text{Interest}(1-t) + \text{Net borrowing} $$

## 4. Terminal value and fundamental growth

The firm can only grow by reinvesting, so stable growth is tied to the return on what it reinvests:

| Route | Growth | Inputs | g |
|---|---|---|---|
| FCFF | $g = RR \times RoC$ | RR = 60%, RoC = 9.0% (≈ FY25 RoC) | 5.40% |
| FCFE | $g = b \times ROE$ | b = 35%, ROE = 15.5% (close to the CERC base ROE for transmission, 15–15.5% across recent tariff blocks; FY25 actual 17.3%) | 5.43% |

$$ TV^{FCFF}_T = \frac{\text{NOPAT}_T(1+g)(1-RR)}{\text{WACC}-g},\qquad TV^{FCFE}_T = \frac{\text{PAT}_T(1+g)(1-b)}{K_e-g} $$

Using the reinvestment rate in the terminal cash flow keeps the growth assumption internally consistent. If RoC = WACC, then $V$ does not depend on $g$. The base case is close to that (9.0% vs 9.14%), which the sensitivity grid shows.

Stable growth of 5.4% is below India's long-run nominal GDP growth and below $R_f$ (6.3%). This is the usual ceiling for a perpetual growth rate in a currency.

## 5. Reverse DCF

Holding the forecast and *g* fixed, solve for the discount rate that sets the FCFF value per share equal to the market price (Rs 296.9). The result is **7.84%**. Alternatively, holding WACC fixed, solve for the stable RoC (with RR = g/RoC) that does so. The result is **15.5%**.

## 6. Checks

* Every Excel formula is regenerated from the same inputs, and `tests/test_excel.py` recalculates the workbook in LibreOffice and compares WACC and per-share values with Python to 1e-5.
* Unit tests cover the Hamada round trip, beta recovery on simulated data, forecast accounting identities, the Gordon terminal value and the growth-above-discount-rate guard.
