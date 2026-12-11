# Final Report Submission Check

December 11, 2026. Checked against the [MATH-GA 2755 Final Report and Presentation Guidelines](https://docs.google.com/document/d/1FZyIju_gA2PNuEp5U5tVj6hN5uY_F6wtmCdy15NTuW0/edit).
The report has passed the technical checks below. Author review of the prose
and disclosure remains separate.

| Requirement | Verification |
| --- | --- |
| PDF length | **12 US-letter pages** including references, within the 15-page limit. The optional material is separate. |
| Font and size | PDF contains embedded TrueType TimesNewRomanPSMT, TimesNewRomanPS-BoldMT, and TimesNewRomanPS-ItalicMT. Text extraction confirms **11.000 PDF pt** for normal body glyphs. Equations and vector-chart labels use their respective math and plot fonts. |
| Line spacing | Standard LaTeX `setspace` `\onehalfspacing` for body prose. The measured consecutive summary baselines are about 16.435 PDF pt. |
| Margins | Letter 8.5 x 11 in; text block 6 x 9 in. LaTeX geometry and the build log confirm 1 in top/bottom and 1.25 in left/right. |
| Project Summary | **314 words**, counting hyphenated expressions as one and excluding the heading and title block. Page 1 contains text only. |
| Figures and tables | Five grayscale vector figures and three native tables in the main PDF. The rebound is in Section 3; corrected trading table and cumulative paths are in Section 5.2. Every page was rendered and inspected. No clipped or overlapping content or unresolved LaTeX references. |
| Citations | All **24** previous references retained and checked in the earlier reference audit, plus **13** official/archived data-source entries and **6** software entries. New citations were checked against provider documentation and the archived manifests. PDF link annotations, data portal links and file references were checked. Source details are in the separate bundle. |
| AI and code | No code pasted in the main report. The acknowledgment describes language, coding, debugging, data-processing and reproducibility assistance. The optional AI-use note flags both authors' required review; it does not assert that they already independently verified the analysis. |

**Numerical consistency.** Compared archived outputs to the revised text:
20 replication pairs (minimum correlation 0.9906, maximum MAE 1.107 bp);
5Y/10Y rebound +20.65/+11.12 bp; foreign contribution +36.88/+39.05 bp,
including the +30.89 bp 10Y foreign yield change and the opposite sign in
the foreign swap spread; A$164.75bn outside-RBA stock increase; core supply
and conditional CDS comparisons; all 36 forecast-table entries and all
four public-flow RMSE comparisons; corrected MA(1)/AR(1) trading P&L.
No models, predictors or market-data snapshots were changed.

**Intervals.** On the same 72 paired weekly net paths, both procedures give
+3.3815 bp. The archived four-week bootstrap used 10,000 draws, seed
20261208: [-0.86789, +9.63025] bp. The submission uses the same 2,000-draw,
seed-20261204 four-week procedure as the baseline P&L table:
**[-0.88001, +9.93956] bp**. The change is in Monte Carlo draws, not results
or definitions. The support bundle independently reproduces both.

**Before submitting.** Both authors should review and revise the text and
confirm the AI-use note and any passage-level citations. Confirm the same
reviewed PDF is submitted individually to Brightspace by both partners.
The official deadline is December 17 at 11:59 p.m. ET; the separate self/team
survey is required. This build did not submit anything.
