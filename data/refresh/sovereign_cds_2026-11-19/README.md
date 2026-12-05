# Sovereign CDS inputs and column schema

The November 19 notes reported a 12,111-key comparison between a saved-value Bloomberg workbook and an independent extraction. The December 4 publication now includes the primary saved-value workbook, but not the independent extraction, so that separate check is not claimed as a current rerun.

The primary workbook is present here and supports a raw rerun without another download. Its 978 Canadian 5Y Excel-serial dates are converted with the workbook epoch, restoring 12,111 observations; coefficients match the archived results. Raw instrument identity/units/source metadata remain unverified, so credit interpretations are conditional on the supplied curve labels. Provide existing DES/FLDS confirmation rather than redownloading prices.

| Local filename | Role |
| --- | --- |
| `Bloomberg_8_Country_5Y_10Y_Sovereign_CDS_BDH_Template.xlsx` | Daily foreign USD senior CDS quotes as spread basis points. The country tabs contain saved numbers. |
| `Sovereign_CDS_5Y_10Y_Complete_Extracted.xlsx` | Not included. Optional independent extraction; the row-level cross-check runs only if this separate source exists. |
| `us_sovereign_cds.csv` | Optional local input for the U.S.-relative comparison. Expect ISO `date`, `tenor` (`5y` or `10y`), and positive spread in bps (`us_cds`). The foreign workbook has no U.S. observations. |

Run `python -m src.analyze_sovereign_cds` from the repository root with local input files. Published notebooks display the versioned aggregate tables when the source files are unavailable. See [coverage](../../../results/tables/sovereign_cds_coverage.csv), [weekly regressions](../../../results/tables/sovereign_cds_regressions.csv) and [rebound comparisons](../../../results/tables/sovereign_cds_rebound_summary.csv).
