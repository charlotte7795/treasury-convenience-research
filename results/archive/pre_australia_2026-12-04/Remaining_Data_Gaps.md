# Remaining Data Gaps Requiring Manual Action

December 4, 2026. Core supply/CDS/trading results are complete without new Bloomberg data. This file excludes optional upgrades and old replication tasks that are not prerequisites for the frozen final study.

## Australia: Official AOFM File Downloads

**Actual barrier:** the Data Hub is readable, but the binary file endpoints repeatedly time out from this execution environment. Attempts included a 90-second request, shorter retries, the official apex-domain redirect, and bounded separate requests for every file. No file was downloaded successfully and no Australian net-supply measure was manufactured. The request/error log is `data/official/aofm_2026-12-04/source_manifest.json`.

Please open the [AOFM Data Hub](https://www.aofm.gov.au/data-hub) in a normal browser and download the following existing official files, then attach them here:

1. **Essential gross-stock leg:** [Treasury Bonds - settlement-basis month-end portfolio](https://www.aofm.gov.au/sites/default/files/2025-05-02/portfolio_aggregate_-_treasury_bonds_-_settlement.xlsx). Need December 2021-June 2026 nominal face-value history. The date in the URL is an upload path, not a claim about the last observation.
2. **Government issuance:** [Treasury Bonds - issuance](https://www.aofm.gov.au/sites/default/files/2025-06-20/treasury%20bonds%20-%20issuance.xlsx). Need settled nominal quantities January 2022-June 2026.
3. **Repurchases:** [Treasury Bonds - buybacks](https://www.aofm.gov.au/sites/default/files/2025-06-06/treasury%20bonds%20-%20buybacks.xlsx).
4. **Conversion/switch flows:** [Treasury Bonds - conversion and switch](https://www.aofm.gov.au/sites/default/files/2025-06-06/treasury%20bonds%20-%20conversion%20and%20switch.xlsx).

Keep the original files, including notes, units, dates, settlement/dealt labels and instrument descriptions. Do not combine Treasury Indexed Bonds, Treasury Notes or state/semigovernment securities with nominal Commonwealth Treasury Bonds. Existing RBA nominal Commonwealth holdings do not need re-downloading. Nominal quantities, not market values or cash issuance proceeds, are required.

The historical rows and a complete nominal redemption schedule have not been verified because the files were inaccessible. After receipt, bond maturities/redemptions and buybacks must reconcile with outstanding changes; no separate verified redemption-download URL is invented here. If a matching bridge cannot be built, Australia remains excluded. Do not assume the files necessarily cover the full requested history until inspected.

No school Bloomberg terminal visit is needed for this request. Receipt before the December 9 freeze would permit only the already-locked Australia cohort tests; it is not a reason to restart specification search.

## CDS Contract Metadata: Confirmation, Not Another History Download

The raw workbook's editable METADATA/ALL_16_SERIES entries still say `NOT VERIFIED` / `UNVERIFIED`, including spread units and pricing source. This does not prove the supplied quotes are wrong, but numerical validation and agreement with archived regressions do not certify the reference entity or field meaning.

Ask the original downloader whether DES/FLDS identity and units were already checked; an existing screenshot or saved instrument description is sufficient. In particular confirm that the editable Canadian securities `CANPAC CDS USD SR 5Y D14 Corp` and `CANPAC CDS USD SR 10Y D14 Corp` refer to the intended Canadian sovereign, the tenor/currency/seniority are correct, and the exported field is the CDS spread in basis points. No replacement ticker is proposed and no new price history is requested. Equivalent existing confirmations for the other supplied curves should be retained.

Until this evidence is supplied, the weekly CDS and joint supply/CDS numbers are explicitly **conditional diagnostics using the supplied curve labels**, not independently terminal-certified sovereign-credit estimates. This does not block the supply-only, rebound-accounting, forecasting or trading results.
