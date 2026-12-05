# Supply Collection: Scope Correction

Updated December 4, 2026.

`Sovereign_Stress_Supply_Public_Collection.xlsx` and
`sovereign_stress_supply_public_panel.csv` are the unchanged November collection,
retained for audit. Their NZD net-supply amounts are withdrawn. The NZDM workbook's
Definition tab identifies its RBNZ column as non-market securities issued to the
central bank, not total monetary-policy holdings of marketable NZ government bonds.

Use `sovereign_stress_supply_corrected_panel.csv` for the current collection.
NZD is now reconstructed using the supplied November 17 D30 nominal RBNZ holdings,
less the NZDM non-market issuance. All 19 quarter-end totals/secondary-market
balances reconcile. These are all-portfolio nominal holdings, not LSAP-only.
CAD, GBP and SEK remain paired; Germany's general-government series is separate.
The old Section 15I net-supply coefficients must not be reused as current findings.

Reproduce the new dynamic analysis with `python -m src.analyze_supply_dynamics`.
The canonical notebook Sections 15P-15Q hold current supply/trading interpretations.
No existing quote-based CIP replication or rebound accounting changes because of
this collection correction.
