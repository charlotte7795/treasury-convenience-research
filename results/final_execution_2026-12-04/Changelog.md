# Execution Changelog — December 4, 2026

## Australia Supplied-File Update

- Resolved the AOFM download barrier with four user-supplied original files, preserving bytes/checksums and failed-request history. [Pre-Australia tables and reports](https://github.com/charlotte7795/treasury-convenience-research/tree/52a6a6734115c0d44fdc3da3171b876d9a59cab6/results/archive/pre_australia_2026-12-04) remain in Git history, not the submission tree.
- Matched 55 monthly/19 quarterly nominal settlement stocks to RBA holdings; all 1,006 positive bond-month positions match by maturity/coupon and the 32 holdings series sum to AGSHSTOT. Reversed the liability sign, retained source blanks, and checked the June 2022 annual-report anchor. Indexed bonds/bills/semis are excluded; nominal green bonds are included and disclosed.
- Identified March 2023-June 2026 settled gross issuance AUD 290.000bn, scheduled maturities 231.699708bn and a retained -0.000095bn residual, yielding gross-stock growth 58.300197bn. This is not a perfectly observed net transaction series.
- RBA holdings fall 106.453bn and outside-RBA stock rises 164.753197bn. Holdings reduction contributes about 64.6%. All monthly reductions align with maturities; zero nonmaturity net change is not proof of zero offsetting gross trades.
- Ran only the predeclared AU and AU-plus-broader-Germany cohorts, with the same four specifications, HAC-2/4 and country deletions. Net slopes with AU are +10.24/+5.85 bp; with AU/Germany +7.91/+4.95. Primary intervals span zero: **the inconclusive conclusion does not change**.
- The 5Y joint supply/CDS sample gains nine existing Australian rows, becoming 42 rows/four countries/13 quarters. Combined supply slope is 12.63 [-14.64,39.89], still imprecise. AUD 10Y fails the fixed coverage gate; the 10Y joint sample/result is unchanged. No CDS quote was changed.
- Core/German coefficients, weekly CDS fits, CIP/rebound accounting, forecasting and trading performance are preserved. Updated the original notebook, PNG/PDF exports, final findings and gap list. No model search or price download was added.

## Changed

- Archived the existing raw 16-series CDS workbook inside the project; raw observations were not changed and no CDS quotes were downloaded again.
- Replaced native-date-only CDS ingestion with conversion using the workbook's own Excel epoch. Recovered 978 CAD 5Y dates; native-only count 11,133 versus repaired count 12,111. Added duplicate/date/range/finite-positive-value checks. Independent extraction comparison runs only if its separate source actually exists.
- Re-ran the CDS extension directly from raw. Rebuilt coefficients match the archived tables at saved precision: **no archived CDS economic conclusion changes**. This is a reproducibility fix, not evidence the archived analysis omitted Canada.
- Kept CDS economic interpretation conditional: editable raw metadata still say NOT VERIFIED, including Canadian CANPAC reference-entity/field definitions. Date/count/value checks do not certify a sovereign instrument. Existing DES/FLDS evidence is requested separately, not another quote download.
- Verified the existing German face-value/issuer/instrument/currency/maturity definitions in code. It remains a broader S13 / euro-area-central-bank sensitivity, never a Bund-only series.
- Added matched March-2023/June-2026 supply accounting, GDP-denominator effects, native-currency and GDP paths, country scatter plots and quarterly-mean price sensitivity.
- Added an exact UK APF nominal bridge: £90.774bn active sales plus £179.564bn maturity runoff reconcile to £270.338bn lower holdings. Other countries' holdings reductions are not labeled active sales.
- Completed the locked net, gross, lagged, gross-plus-holdings, HAC-2/4 and leave-one-country-out tests, plus a covariance-preserving 10Y-minus-5Y contrast. Net/gross models use identical samples. **The supply explanation remains inconclusive; specification expansion stops.**
- The initial pre-Australia joint comparison used 33 rows/3 countries/13 quarters at 5Y and 42/4/13 at 10Y. The Australia update above supersedes only the former 5Y sample. Within each current tenor, supply-only, CDS-only and combined models use identical observations; neither predictor provides precise incremental evidence.
- Extended corrected 15Q performance with weekly volatility, active exposure and exploratory weekly-mean/volatility/Sharpe/cumulative intervals. No new signal, position filter, volatility rule or trading model was introduced.
- Reconciled the old MA(1) headline: 21.582 bp over 73 origins -> 20.439 bp on the common 72 origins -> 2.587 bp under post-signal marks. The sample contribution is 1.143 bp; the timing contribution is 17.852 bp. Old non-executable headline is superseded, not an alternative final strategy result.
- Preserved zero-cost and one clearly illustrative 0.25 bp cost case as primary results. The corrected proxy does not establish profitable execution; it is not an actual investment return.
- Generated all requested advisor figure families in PNG and PDF and added final sections 15R-15S to the original notebook source.

## Unchanged / Explicitly Excluded

- Raw government-CIP formulas, validated public/raw reconstruction, rebound identity and the corrected D30 NZD definition are unchanged.
- The +30.890 bp 10Y government-yield increase is explicitly distinguished from its -30.890 bp foreign-swap-spread contribution.
- Invalid NZD Section 15I stress-supply results remain withdrawn. Section 15P is retained as an intermediate stage; final supply results are 15R. Section 15Q remains the corrected execution basis, expanded in 15S.
- The initial pre-Australia run excluded AU after AOFM timeouts. That access status is now superseded by the supplied-file update above; no broad-debt proxy or imputed holdings were used at either stage.
- CHF/DKK do not delay the core study. No US ex-Fed series, Supply-ARMAX, additional ARMA search or new position rules were introduced.
- Existing archived research and teammate material were not deleted, reverted or replaced by the audit exporter. No GitHub push or visibility change was performed in this execution phase.
