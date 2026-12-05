# Execution Changelog — December 4, 2026

## Changed

- Archived the existing raw 16-series CDS workbook inside the project; raw observations were not changed and no CDS quotes were downloaded again.
- Replaced native-date-only CDS ingestion with conversion using the workbook's own Excel epoch. Recovered 978 CAD 5Y dates; native-only count 11,133 versus repaired count 12,111. Added duplicate/date/range/finite-positive-value checks. Independent extraction comparison runs only if its separate source actually exists.
- Re-ran the CDS extension directly from raw. Rebuilt coefficients match the archived tables at saved precision: **no archived CDS economic conclusion changes**. This is a reproducibility fix, not evidence the archived analysis omitted Canada.
- Kept CDS economic interpretation conditional: editable raw metadata still say NOT VERIFIED, including Canadian CANPAC reference-entity/field definitions. Date/count/value checks do not certify a sovereign instrument. Existing DES/FLDS evidence is requested separately, not another quote download.
- Verified the existing German face-value/issuer/instrument/currency/maturity definitions in code. It remains a broader S13 / euro-area-central-bank sensitivity, never a Bund-only series.
- Added matched March-2023/June-2026 supply accounting, GDP-denominator effects, native-currency and GDP paths, country scatter plots and quarterly-mean price sensitivity.
- Added an exact UK APF nominal bridge: £90.774bn active sales plus £179.564bn maturity runoff reconcile to £270.338bn lower holdings. Other countries' holdings reductions are not labeled active sales.
- Completed the locked net, gross, lagged, gross-plus-holdings, HAC-2/4 and leave-one-country-out tests, plus a covariance-preserving 10Y-minus-5Y contrast. Net/gross models use identical samples. **The supply explanation remains inconclusive; specification expansion stops.**
- Added matched-date supply-only, CDS-only and supply-plus-CDS tests on one identical unbalanced sample per tenor. Coverage is 33 rows/3 countries/13 quarters at 5Y and 42/4/13 at 10Y. Neither predictor provides precise incremental evidence.
- Extended corrected 15Q performance with weekly volatility, active exposure and exploratory weekly-mean/volatility/Sharpe/cumulative intervals. No new signal, position filter, volatility rule or trading model was introduced.
- Reconciled the old MA(1) headline: 21.582 bp over 73 origins -> 20.439 bp on the common 72 origins -> 2.587 bp under post-signal marks. The sample contribution is 1.143 bp; the timing contribution is 17.852 bp. Old non-executable headline is superseded, not an alternative final strategy result.
- Preserved zero-cost and one clearly illustrative 0.25 bp cost case as primary results. The corrected proxy does not establish profitable execution; it is not an actual investment return.
- Generated all requested advisor figure families in PNG and PDF and added final sections 15R-15S to the original notebook source.

## Unchanged / Explicitly Excluded

- Raw government-CIP formulas, validated public/raw reconstruction, rebound identity and the corrected D30 NZD definition are unchanged.
- The +30.890 bp 10Y government-yield increase is explicitly distinguished from its -30.890 bp foreign-swap-spread contribution.
- Invalid NZD Section 15I stress-supply results remain withdrawn. Section 15P is retained as an intermediate stage; final supply results are 15R. Section 15Q remains the corrected execution basis, expanded in 15S.
- Australia was not included: each verified AOFM binary endpoint timed out. No broad government-security proxy, missing=zero assumption or imputed holdings was substituted. Manual URLs are recorded separately.
- CHF/DKK do not delay the core study. No US ex-Fed series, Supply-ARMAX, additional ARMA search or new position rules were introduced.
- Existing archived research and teammate material were not deleted, reverted or replaced by the audit exporter. No GitHub push or visibility change was performed in this execution phase.
