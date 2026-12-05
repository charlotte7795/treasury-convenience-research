# Remaining Data Gaps Requiring Manual Action

Updated December 4, 2026 after receipt of the four AOFM workbooks. This file excludes optional upgrades and old tasks that are not prerequisites for the frozen final study.

## Resolved: Australia

No further Australian stock/transaction download is requested. The supplied files are checksummed and archived under `data/official/aofm_2026-12-04/`, with the former failed requests retained in the source manifest. The nominal settlement stock passes the RBA face-value/bond-scope bridge and has been included in the locked cohorts. Newer source observations are excluded from the frozen June-2026 mechanism window.

The small Australian stock-flow residual and the lack of independently observed gross RBA trades remain disclosed limitations, not reasons for another broad download or fabricated zeros. No extra Bloomberg price history is required. The pre-Australia gap list is preserved under `output/archive/pre_australia_2026-12-04/`.

## CDS Contract Metadata: Confirmation, Not Another History Download

The raw workbook's editable METADATA/ALL_16_SERIES entries still say `NOT VERIFIED` / `UNVERIFIED`, including spread units and pricing source. This does not prove the supplied quotes are wrong, but numerical validation and agreement with archived regressions do not certify the reference entity or field meaning.

Ask the original downloader whether DES/FLDS identity and units were already checked; an existing screenshot or saved instrument description is sufficient. In particular confirm that the editable Canadian securities `CANPAC CDS USD SR 5Y D14 Corp` and `CANPAC CDS USD SR 10Y D14 Corp` refer to the intended Canadian sovereign, the tenor/currency/seniority are correct, and the exported field is the CDS spread in basis points. No replacement ticker is proposed and no new price history is requested. Equivalent existing confirmations for the other supplied curves should be retained.

Until this evidence is supplied, the weekly CDS and joint supply/CDS numbers are explicitly **conditional diagnostics using the supplied curve labels**, not independently terminal-certified sovereign-credit estimates. This does not block the supply-only, rebound-accounting, forecasting or trading results.
