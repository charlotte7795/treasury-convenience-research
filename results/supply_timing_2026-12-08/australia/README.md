# Australia net bond supply and bilateral U.S. Treasury convenience

The maturity-matched case uses monthly observations from March 2023 through June 2026. It compares changes in outside-RBA DV01 with changes in the AUD bilateral relative U.S. Treasury convenience measure. The AUD government-yield-minus-swap-rate change is the Australian contribution in the project’s accounting identity. A positive value means Australian swap-spread compression. Each month uses the last complete common 5Y/10Y quotation on or before month-end, without interpolation. The panel verifies the three-component pricing identity on every matched month.

Primary remaining-maturity buckets are 4 to under 6 years and 9 to under 11 years. Sensitivity uses 3 to under 7 years and 8 to under 12 years. DV01 uses the same fixed 4% valuation yield, and the previous study's AOFM/RBA reconciliation. Flow columns are expressed in AUD million per bp. Supply at observation month-end can include positions that became public later. The lag comparisons describe historical timing and do not test a real-time trading signal.

## Results

- Contemporaneous correlation with the change in convenience is −0.026 at 5Y and −0.020 at 10Y (39 observations). Signs agree in 14/39 and 20/39 months. Correlations with the direct AUD spread component are −0.098 and +0.060.
- In primary buckets, all contemporaneous, one-month and two-month lag slope intervals include zero. With wider buckets, the 5Y one-month convenience correlation is +0.316 and its exploratory unadjusted slope interval excludes zero. The primary-bucket equivalent is +0.112 with a slope interval spanning zero. The wider-bucket matched Australian spread-component interval also spans zero.
- The first half of 2026 is a clear discrepancy. Net DV01 increased by 6.09 and 11.83 at 5Y and 10Y while bilateral convenience fell by 4.27 and 5.56 bp, respectively. In 2025, the Australian spread component declined at both tenors while total bilateral convenience rose. The U.S. swap spread makes the largest positive contribution to those yearly rises.
- The maximal rolling 3-month supply increases occur in the three months through July 2025 (5Y) and May 2026 (10Y). In these windows, 5Y supply grew by 13.78 and convenience declined by 4.36 bp. At 10Y supply grew by 29.71 and convenience moved by only +0.04 bp. Rolling windows overlap and the figure uses them for visualization.

## Files and reproduction

- `monthly.csv` contains net supply, issuance and stock-flow components, common quote dates, convenience and its components, monthly changes, and trailing three-month changes.
- `lag_diagnostics.csv` contains Pearson correlations, sign counts, and descriptive slope estimates with 95% Bartlett/Newey–West intervals using three monthly lags, a small-sample adjustment, and a Student-t critical value. At lag k, supply month t−k is matched to the pricing change in month t. These comparisons do not correct for multiple testing.
- `calendar_year_diagnostics.csv` contains the price and quantity changes in fixed calendar periods. The first and last calendar years are partial.
- From the project root, install the repository requirements and run `python -m src.analyze_australia_supply_timing`. The script writes the tables and figure to `output/australia_supply_timing/` by default.

## Duration and announcements

The [fixed-yield duration tables](duration/) contain 3%, 4% and 5% discount-yield sensitivities, two maturity bucket definitions, monthly stock-flow quantities and last-available prices. At 4% and in the primary buckets, outside-RBA DV01 increased by approximately AUD 27.71mn/bp at 5Y and AUD 12.07mn/bp at 10Y between the endpoints. At 10Y, gross issuance added AUD 69.78mn/bp while ageing and bucket migration offset AUD 57.71mn/bp. Those offsets motivate the separate month-by-month analysis above.

The [five AOFM guidance revisions](aofm_guidance_events.csv) have public source links and [three quote-date definitions](duration/announcement_windows.csv). The sign of the local spread move agrees with the guidance change for three of five revisions at each tenor in the strict fiscal-to-AOFM window, and four of five in the strict AOFM-only window. The December 2023 and December 2024 windows overlap FOMC announcements. Guidance changes are measured relative to the preceding published program. Market expectations and announcement surprises were not observed.

Rebuild with `python -m src.analyze_australia_duration_supply --output /tmp/australia-duration-supply`.
