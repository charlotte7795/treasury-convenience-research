# Treasury Convenience: Raw Replication and the Recent Rebound

Charlotte Liu and Qiyuan Cong | NYU Courant, MATH-GA 2755 | December 12, 2026

**Start here:** [Final report](results/final_report_submission_2026-12-11/Treasury_Convenience_Word_Aligned_Report.pdf) · [Presentation PDF](results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pdf) · [PowerPoint](results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pptx) · [Seven-minute script](results/final_presentation_2026-12-12/Seven_Minute_Track.pdf)

## Final Presentation

The Rebound in Relative U.S. Treasury Convenience. Slides 1–19 cover the talk, 20–30 provide supporting results for questions, and 31–34 list references in APA style. Credits appear in the notes for slide 34. [Download the complete presentation kit](results/final_presentation_2026-12-12/Treasury_Convenience_Presentation_Kit.zip).

| Material | Files |
| --- | --- |
| Slides | [PDF for projection](results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pdf) · [Editable PowerPoint with notes](results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pptx) · [Overleaf Beamer source](results/final_presentation_2026-12-12/Treasury_Convenience_Beamer.zip) (XeLaTeX) |
| Rehearsal | [Two-page script](results/final_presentation_2026-12-12/Seven_Minute_Track.pdf) · [Editable script](results/final_presentation_2026-12-12/Seven_Minute_Track.md) · [Detailed notes for every slide](results/final_presentation_2026-12-12/Speaker_Notes.md) |
| Figures | [Browse 14 slide figures and 3 supplementary charts](results/final_presentation_2026-12-12/figures/) · [Vector PDFs, PNGs and plotting code](results/final_presentation_2026-12-12/Treasury_Convenience_Figures.zip) |
| Revision notes | [Presentation changes and numerical checks](results/final_presentation_2026-12-12/Changelog.md) |

## Final Report

The 17-page PDF contains the 15-page report (including references) and a [two-page appendix](results/final_report_submission_2026-12-11/Treasury_Convenience_Short_Appendix.pdf). The supporting materials remain separate.

| File | Contents |
| --- | --- |
| [Final report PDF](results/final_report_submission_2026-12-11/Treasury_Convenience_Word_Aligned_Report.pdf) | The report for submission |
| [Overleaf source ZIP](results/final_report_submission_2026-12-11/Treasury_Convenience_Word_Aligned_Overleaf.zip) | `main.tex`, references and vector figures; compile with XeLaTeX |
| [Formatting check](results/final_report_submission_2026-12-11/Formatting_Check.md) | Course requirements, Word layout and numerical checks |
| [Supporting materials ZIP](results/final_report_submission_2026-12-11/Treasury_Convenience_Supporting_Materials.zip) | Additional diagnostics, data provenance, reference checks and trading interval code |

## Research in Brief

We reconstruct 5Y and 10Y government-bond covered interest parity (CIP) deviations from Bloomberg inputs, using [Du, Keerati and Schreger (2025)](https://www.federalreserve.gov/econres/ifdp/decoupling-dollar-and-treasury-privilege.htm) and the [public CIP dataset](https://sites.google.com/view/jschreger/CIP) as benchmarks. All 20 G10 currency-tenor series match the public benchmark under the study's combined-regime validation criteria; the largest mean absolute error is about 1.11 bp.

For the fixed eight-market sample, relative Treasury convenience rises by 20.65 bp at 5Y and 11.12 bp at 10Y from the 2023 average to the January-September 2026 average. Foreign swap-spread compression supplies the positive contribution in the decomposition. The supply and CDS tests do not establish its cause. Neither the level rebound nor the forecasting results establish restored safe-haven behavior or a reliable trading edge.

The corrected 72-week MA(1) trading replay yields +2.59 bp before costs and -15.41 bp under an illustrative 0.25 bp round-trip cost. This is a normalized DV01 spread P&L proxy, not investment returns. Report Section 5.6 uses the unified trading interval calculation; the implementation is in the supporting ZIP.

## Results and Data

- [Executed notebook](notebooks/Decoupling_Dollar_Treasury_Privilege_Raw_Replication_executed.ipynb) and [editable notebook](notebooks/Decoupling_Dollar_Treasury_Privilege_Raw_Replication.ipynb): 15C covers rebound accounting, 15R the updated supply/CDS tests, and 15S the corrected trading replay. Earlier cells record the research history.
- [Final findings, tables and figures](results/final_execution_2026-12-04/): corrected NZD holdings, Australia supply coverage, Canadian CDS dates and trading timing. See the [change log](results/final_execution_2026-12-04/Changelog.md) and [remaining data limits](results/final_execution_2026-12-04/Remaining_Data_Gaps.md).
- [Monthly supply](results/supply_timing_2026-12-08/) and [settlement-timed forecast checks](results/public_supply_forecasting_2026-12-08/): distinct retrospective stock and out-of-sample flow tests.
- [Data inventory](data/README.md), [supply audit](results/supply_audit_2026-12-04/Audit_Report.md) and [data setup](docs/Data_Setup.md): sources, coverage, terms and restoration instructions. Market accounting ends September 2026; the core foreign-supply sample ends June 2026.
- [Project proposal](assignment/Project%20Proposal.pdf): original scope and research questions.

## Reproduce

From the repository root, using Python 3.13:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/restore_shared_data.py
python -m unittest discover -s tests
python -m src.build_research_notebook --execute
```

Restoration verifies the checksums of the bundled snapshot. No live Bloomberg connection is required. Run `python -m src.finalize_supply_research` after restoration to reproduce the quarterly supply, CDS and corrected trading outputs.

The Bloomberg value exports are included under the repository owner's November 16, 2026 redistribution confirmation. This records the owner's assertion, not an independent license review or a new grant of third-party rights.
