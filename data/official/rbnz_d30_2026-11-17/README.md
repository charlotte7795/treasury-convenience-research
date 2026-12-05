# RBNZ D30 Nominal Debt Holdings

User-supplied official workbook, received December 4, 2026. Archived unchanged.
Published November 17, 2026; 136 monthly observations, July 2015 to October 2026.

- Source: https://www.rbnz.govt.nz/statistics/series/new-zealand-debt-securities/holdings-of-central-government-debt-securities
- File: `hd30.xlsx`
- SHA-256: `da057f6bd3d5441de769c2aa2b8e3eb471e86b18fd298ab33ba807c78ef31047`
- Units: NZD millions, nominal value, not market value.
- `ROSI.MAA1.P1`: total nominal bonds.
- `ROSN.MAB2.P1ZZD`: RBNZ nominal bond holdings, not all financial corporations.
- `ROSN.MAF1.P1`: secondary-market nominal bonds, excluding RBNZ and EQC.

The D30 RBNZ column is not LSAP-only. To match NZDM Market Nominal Bonds, subtract
NZDM non-market nominal issuance to RBNZ from D30 RBNZ holdings. Gross market bonds
less these marketable holdings equals the D30 secondary-market memo on all 19
matched 2021Q4-2026Q2 dates. NZDM EQC and SRESL are zero on these dates; blank D30
EQC cells are retained as missing, not imputed. Other public holders can remain in
the outside-RBNZ balance, so it is not pure private-sector free float.

Reproduce with `python -m src.analyze_supply_dynamics`. See notebook Section 15P.
The old NZDM-only Section 15I results remain withdrawn. This latest vintage does
not verify historical publication-time values or identify active QT sales.
