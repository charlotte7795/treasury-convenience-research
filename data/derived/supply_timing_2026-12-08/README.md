# Monthly sovereign supply inputs

These inputs support the [eight-market timing study](../../../results/supply_timing_2026-12-08/README.md). Stock quantities are nominal. Monthly pricing uses the frozen repository snapshot.

| Files | Use |
|---|---|
| `monthly_four_market_panel.csv` | Australia, Sweden, Canada and UK. Keys are currency, band, tenor and month. USD/basis, U.S. spread and local spread components are retained with their quote dates. |
| `dk_monthly_reconstructed.csv`, `dk_bonds_reconstructed.csv`, `dk_balance_audit.csv` | Separate Denmark sensitivity, bond reconstruction and official zero holdings line. |
| `cad_bond_matches.csv`, `cad_excluded_holdings.csv` | Canadian domestic fixed-rate securities, gross and holding as-of dates, and excluded Bank of Canada real-return positions. |
| `gbp_bond_matches.csv` | Conventional gilt gross nominal face and monetary-policy APF face by ISIN, with redemptions reflected. |
| `sweden_monthly_issues.csv`, `sweden_bond_matches.csv`, `sweden_bucket_exits.csv` | Swedish report extractions, holdings matches and instances where a still-outstanding bond leaves a bucket. |
| `source_manifest.csv`, `sweden_source_manifest.csv` | Downloaded input URLs and observed SHA-256 digests. As-of values in live endpoints can change. |

Use the tracked normalized monthly panels to verify the archived results. From the project root, a raw-source rebuild is also possible where the corresponding external snapshots are available:

1. Australia and Sweden use the tracked AOFM and Riksbank inputs. Run `python -m src.analyze_two_country_supply data/derived/supply_timing_2026-12-08/sweden_monthly_issues.csv`. To independently extract Swedish gross stocks, save the 40 manifest-linked PDFs with ISO month-end names, convert them with `swift src/extract_supply_pdf_text.swift PDF_DIR/*.pdf` on macOS, then run `python -m src.prepare_sweden_monthly_issues PDF_DIR /tmp/sweden_monthly_issues.csv`.
2. For Canada and the UK, place the relevant inputs in `RAW_DIR` with the names in `source_manifest.csv`. Run `python -m src.analyze_additional_country_supply RAW_DIR`. The UK APF flows also use the repository’s official Bank of England snapshot.
3. For Denmark, obtain the manifest-linked annual reports and trade/holdings inputs using the manifest file names. Extract `dk_report_2024.pdf` and `dk_report_2025.pdf` with the Swift script or an equivalent text extraction that preserves the same report layout. Run `python -m src.analyze_denmark_reconstructed_supply RAW_DIR /tmp/denmark-supply`.

See the [country coverage table](../../../results/supply_timing_2026-12-08/country_coverage.csv) for each market’s measurement scope and gaps.
