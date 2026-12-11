# Treasury Convenience: Raw Replication and the Recent Rebound

Research workspace for Charlotte Liu and Qiyuan Cong. Updated December 4, 2026, including the validated Australian supply files, corrected NZD holdings, repaired CDS dates and post-signal trading evaluation. CIP quotes retain the October 9 snapshot; monthly accounting ends September 30, weekly risk tests end September 25, and the foreign-supply mechanism sample ends June 2026. New official supply inputs do not extend the frozen price sample.

**Latest research:** notebook **15R-15S** and [Final Research Findings](results/final_execution_2026-12-04/Final_Research_Findings.md) control the economic/trading conclusions. Read the [executed notebook](notebooks/Decoupling_Dollar_Treasury_Privilege_Raw_Replication_executed.ipynb) or [current progress](docs/Current_Progress.md). The [project proposal](assignment/Project%20Proposal.pdf) and teammate presentations are preserved rather than regenerated.

**December 11 submission-format revision.** The [report and supporting materials](results/final_report_submission_2026-12-11/) consolidate the saved results and supplement the data citations; they do not change the empirical specification or sample. Section 5 presents forecasts and corrected trading. The [previous report package](results/final_report_2026-12-11/) is retained as an archive.

**December 8 monthly supply extension.** [Eight-market timing study](results/supply_timing_2026-12-08/README.md) and [analysis notebook](notebooks/Monthly_Sovereign_Supply_Timing.ipynb). The study compares outside-central-bank DV01 and face changes with bilateral convenience and the local spread component. It includes four matched markets, a separate Denmark reconstruction and three documented data gaps.

**Public supply forecasting and trading.** [Settled-flow results and reproduction](results/public_supply_forecasting_2026-12-08/README.md), summarized in submission report Section 5. Settled Australian tenders and U.K. APF sales do not improve one-week RMSE. At the illustrative fee, the 5Y DV01 overlay remains negative; its incremental +3.38 bp has a paired 95% interval of [-0.88, +9.94] bp under the report's unified bootstrap.

## December 4 Update

- [Final tables and 12 PNG/PDF figure pairs](results/final_execution_2026-12-04/) and a [downloadable results bundle](results/Final_Research_Results_2026-12-04.zip).
- Australia: 55 matched face-value months / 19 quarter-ends, with 1,006 positive RBA bond-month positions reconciled. Outside-RBA nominal stock rises AUD 164.75bn from March 2023 to June 2026; about 64.6% corresponds to lower RBA holdings. The reductions align with maturities, not independently observed gross active trades.
- Supply remains inconclusive after the predeclared Australia and broader-Germany additions. Core-plus-Australia net-change slopes are +10.24/+5.85 bp per 10 GDP pp, with 95% intervals spanning zero. Do not keep adding specifications to seek significance.
- All 978 Canadian 5Y Excel-serial dates are recovered. Raw CDS coefficients reproduce the archived results; curve identity/units remain conditional on supplied metadata. Joint supply/CDS tests have 42 rows and 13 quarters at each tenor, with different eligible countries and imprecise coefficients.
- Corrected equal-weight MA(1) trading proxy: +2.59 bp gross / -15.41 bp at an illustrative 0.25 bp cost, on identical 72 origins. The old +21.58 bp headline is superseded because of sample and entry-timing differences. This is a normalized DV01 spread-P&L proxy, not actual investment returns.
- [Audit snapshot](results/supply_audit_2026-12-04/Audit_Report.md), [pre-Australia history](results/archive/pre_australia_2026-12-04/), [changelog](results/final_execution_2026-12-04/Changelog.md), and [remaining metadata confirmation](results/final_execution_2026-12-04/Remaining_Data_Gaps.md). The initial NZD net-supply screen remains withdrawn.

## Research Question

How has U.S. Treasury convenience relative to foreign government bonds changed, and which components account for its recent rebound?

We reconstruct government-bond covered interest parity (CIP) deviations from Bloomberg government yields, interest-rate swaps, cross-currency basis swaps and tenor-basis adjustments. The starting framework is [Du, Keerati and Schreger, *Decoupling Dollar and Treasury Privilege* (2025)](https://www.federalreserve.gov/econres/ifdp/decoupling-dollar-and-treasury-privilege.htm). The [Schreger CIP Data V4](https://sites.google.com/view/jschreger/CIP) dataset provides the processed-data benchmark.

## Current Results

- G10 5Y/10Y government-CIP reconstruction: 20/20 combined-regime checks match the public benchmark. Maximum MAE is about 1.11 bps and minimum correlation is about 0.991.
- Separate regime checks: 39/40 pass. DKK 5Y SOFR retains a review flag.
- A fixed eight-currency cohort shows a mean rebound of about 20.65 bps at 5Y and 11.12 bps at 10Y, comparing the 2023 annual average with the 2026 January-September average.
- Falling foreign swap spreads supply the positive accounting contribution. The dollar/basis proxy and U.S. swap-spread changes offset part of it. This accounting result does not establish a causal mechanism or an improvement in absolute U.S. Treasury liquidity.
- Alternative baselines, endpoints and leave-one-currency-out checks preserve a positive cohort-mean rebound. Supply and dealer-inventory regressions are exploratory conditional associations with weaker results under alternative specifications.
- Credit-risk extension: HY adds only about 0.11/0.12 percentage points of recent in-sample R-squared beyond VIX, equity returns and IG. This is not predictive validation.
- A VIX-only threshold calibrated on 2010-2022 identifies 13 recent stress weeks. Treasury-convenience stress-minus-ordinary contrasts are approximately -1.24/-1.26 bps at 5Y/10Y. A level rebound is not evidence of restored safe-haven behavior.
- AUD, Germany/EUR and SEK have the largest negative country contrasts on the same dates. The common U.S. term is counted once; this is accounting, not causal attribution.
- Sovereign CDS: country and week fixed-effects slopes for the foreign local yield-minus-swap spread are +0.255 at 5Y and +0.232 at 10Y. The CDS-implied 2023-to-2026 movement is negative while the actual foreign contribution is positive in the matched windows. The U.S.-relative specification is implemented and the deck reports the required U.S. CDS moves. Realized U.S.-relative estimates require the two missing daily U.S. series.
- One-week forecasts: the random walk leads both fixed-eight baskets by RMSE. GARCH leads 5Y basket variance forecasts by QLIKE, while EWMA leads 5Y bilateral spreads. Paper-trading results are sensitive to costs and entry time.
- The former NZD-based fixed-exposure net-supply screen is withdrawn. Corrected D30 NZD and validated AOFM Australia enter the final quarterly mechanism tests; those tests do not robustly establish supply as the explanation for the rebound. Historical release vintages remain unverified, so no Supply-ARMAX is introduced.

This is a completed **bounded raw replication plus descriptive extension**. It is not exact replication of every figure/table in the paper, independently validated dollar-convenience estimation, or causal identification.

## Start Here

1. [Current progress, evidence dates and remaining gaps](docs/Current_Progress.md).
2. [Full executed notebook](notebooks/Decoupling_Dollar_Treasury_Privilege_Raw_Replication_executed.ipynb), the canonical research log. Section 15C controls monthly accounting, 15R final supply/CDS, and 15S corrected trading. Earlier sections preserve history, not competing final headlines.
3. [Editable extensions deck](results/extensions.pptx) covers sovereign CDS, stationarity, model selection, forecast errors, volatility and paper trading. [Presentation PDF](results/Treasury_Convenience_Final_Presentation.pdf) and [editable PowerPoint](results/Treasury_Convenience_Final_Presentation.pptx) preserve the earlier descriptive presentation, not all November extensions.
4. [Shared data and quick start](data/README.md): public inputs, authorized Bloomberg value exports, the refresh workbook and ready-to-analyze panels.
5. [Notebook source](notebooks/Decoupling_Dollar_Treasury_Privilege_Raw_Replication.ipynb), [result tables](results/tables/) and [figures](results/figures/). Section 15D is the older May-end risk diagnostic, superseded by Sections 15E-15F.
6. [Data setup and reproduction](docs/Data_Setup.md), [remaining work](docs/Research_Status.md), and [speaker notes](results/Treasury_Convenience_Presentation_Notes.md).

## Installation and Tests

The original analysis used Python 3.13. Run from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Restore the bundled data before testing or executing the notebook; some tests now verify the recorded snapshot as well as synthetic safeguards:

```bash
python src/restore_shared_data.py
python -m unittest discover -s tests
python -m src.build_research_notebook --execute
```

The recorded snapshot requires no live Bloomberg connection. After restoration, `python -m src.finalize_supply_research` reproduces the final economic/trading outputs. The source and executed notebooks preserve historical sections; do not interpret every historical draft or presentation as the controlling latest result.

## Repository Contents

```text
src/          Research code and notebook builder
tests/        Synthetic and archived-data checks
notebooks/    Canonical source and executed research log
metadata/     Refresh instrument dictionary, without market quotes
data/         User-authorized Bloomberg inputs, official-source snapshots and derived panels
results/      Reviewed presentation, findings, figures and aggregate summary tables
docs/         Mentor brief, setup, status and export provenance
outputs/      Sovereign-supply collection workbook, collection template and quarterly panel
```

On November 16, 2026, Charlotte explicitly confirmed permission to redistribute the Bloomberg data publicly and requested that this existing repository, including its history, be made public. This records the owner's assertion, not an independent license review. No new rights to third-party data are granted. The numeric exports from the six original workbooks, October 9 refresh and November 2 risk/NZD saved-value workbooks are included. The six original Excel containers are not included; their extracted observations are preserved.

## Collaboration

Keep the validated 5Y/10Y core separate from unresolved 3M, EM, and long-tenor conventions. Put proposed economic mechanisms in hypotheses until a design identifies them. Record the cohort, tenor, units, benchmark regime, date window and source next to every new result. Update the notebook and summary together when results change.

This repository contains Charlotte's existing research work. It does not imply that a prospective professor or Qiyuan has already reviewed or endorsed the findings. No open-source license or right to redistribute third-party data is granted.
