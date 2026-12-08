# Australia and Sweden monthly bond supply

Both markets use outside-central-bank net DV01 changes as the primary measure and net face-value changes as the robustness measure. The supply stock in each case is gross domestic government bond face value minus central-bank face value, aggregated after assigning individual issues to buckets based on their remaining maturity. The main buckets are [4,6) and [9,11) years. The wider buckets are [3,7) and [8,12) years. DV01 values use a flat 4% yield with semiannual coupons in Australia and annual coupons in Sweden. Face values are in local-currency billions and DV01s in local-currency millions per basis point.

There are 40 monthly levels, March 2023–June 2026, and 39 month-to-month changes. Each country uses a common last complete quote date for its 5Y and 10Y series. Date marks are common across countries in 37 of 40 months. The bilateral convenience decomposition is checked on every level. Slope intervals are exploratory Newey–West with three monthly lags and small-sample t critical values. The diagnostics cover the contemporaneous month and supply changes one and two months earlier. These are retrospective associations using end-month holdings. The rolling three-month chart uses overlapping windows.

## Results

For Australia the monthly convenience correlations for DV01 and face respectively are −0.026 and −0.075 at 5Y, and −0.020 and −0.026 at 10Y. All primary-bucket 0–2 month coefficient intervals span zero for both outcomes and both measures.

For Sweden the corresponding correlations are −0.134 and −0.145 at 5Y, and −0.362 and −0.362 at 10Y. The 10Y monthly relationship is also negative for the local spread-compression component (−0.288 for DV01 and −0.280 for face). Widening the 10Y bucket to [8,12) makes the convenience correlations +0.016 and +0.029, with intervals spanning zero. The trailing three-month 10Y correlations for the main bucket are −0.048 and −0.045. SGB 1066 remained outstanding in May 2026 when its remaining maturity passed below 9 years. Its prior-month out-of-central-bank exposure was SEK 85.78bn in face value and SEK 58.85mn/bp in DV01, illustrating why the nominal robustness measure can also be sensitive to fixed maturity boundaries.

In 2025 Sweden's 10Y DV01 and bilateral convenience rose by SEK 57.28mn/bp and 28.66bp, respectively. In the first half of 2026, 10Y DV01 declined by SEK 12.17mn/bp while convenience rose by 6.58bp. The phase comparisons and monthly diagnostics therefore answer different questions.

## Source alignment and reproduction

Australia retains the prior AOFM/RBA data, whose nominal scope includes the nominal green Treasury bond. Sweden uses conventional nominal SEK SGB issues from 40 official Debt Office monthly reports, matched by ISIN to the Riksbank's reported portfolio. Swedish green bonds, linkers and T-bills are outside the conventional scope. Report-level gross amounts reconcile to the Debt Office summaries for every month, with independent checks using the project's quarterly stock extract and the complete conventional Riksbank holdings totals. One Swedish issue included in the January 2024 debt report had a February 2 settlement. The analysis starts including that line in February. The [Sweden source manifest](../../data/derived/supply_timing_2026-12-08/sweden_source_manifest.csv) provides URLs and SHA-256 digests, while the issue and match files provide the extracted amounts. Riksbank data follow the provider's monthly holdings and transaction-date conventions.

From the project root, run:

    python -m src.analyze_two_country_supply data/derived/supply_timing_2026-12-08/sweden_monthly_issues.csv

The script uses the tracked original Australian inputs, Swedish holdings and archived market quotes in the repository. The optional Swedish extractor reads PDF text extracted using the included PDFKit script on macOS. The PDF source manifest allows retrieval and verification of the archived inputs.
