"""Read-only supply/source audit. Writes only a separate audit directory; fits no models."""

import csv
import hashlib
import json
import re
from datetime import date
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.utils.datetime import from_excel

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/supply_audit_2026-12-04"
OFF = ROOT / "data/official/stress_supply_2026-11-03"
COUNTRIES = ["AUD", "CAD", "CHF", "DKK", "EUR", "GBP", "NZD", "SEK", "USD"]
MEASURES = ["Government bond stock", "Central bank holdings", "Gross issuance",
            "Redemptions / buybacks", "Net issuance", "Nominal GDP", "Maturity-specific supply"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    rows = []

    def add(ccy, measure, status, path, series, frequency, unit, valuation, scope, first, last, n, note):
        rows.append(dict(currency=ccy, measure=measure, status=status, source_path=path,
                         series_or_sheet=series, frequency=frequency, units=unit,
                         valuation_basis=valuation, issuer_and_holder_scope=scope,
                         first_date=first, last_date=last, observations=n, limitations=note))

    for c in COUNTRIES:
        for m in MEASURES:
            add(c, m, "Not located / not validated", "", "", "", "", "", "", "", "", None,
                "Missing is not zero. No compatible subtraction or issuance-flow claim authorized.")

    def put(c, m, *args):
        rows[:] = [r for r in rows if (r["currency"], r["measure"]) != (c, m)]
        add(c, m, *args)

    p = "data/official/stress_supply_2026-11-03/"
    put("AUD", MEASURES[0], "One anchor only", p+"aofm_fy2022_treasury_bonds.csv", "Treasury Bonds face value", "Annual anchor", "AUD bn", "Face", "Commonwealth nominal Treasury Bonds", "2022-06-30", "2022-06-30", 1, "Cannot form a post-2023 time series from one anchor. RBA D4 DSOGSAL additionally includes state borrowing authorities; not a substitute.")
    put("AUD", MEASURES[1], "Available; gross-stock match missing", p+"rba_ags_summary.csv; rba_ags_bonds.csv", "AGSHSTOT; 32 ADBH* bond series", "Monthly", "AUD million", "Face (official RBA corroboration)", "RBA outright federal nominal bonds; exclude semis and T-notes", "2017-01-31", "2026-10-30", 118, "Publication header 2026-11-02. Last-business-day labels; no historical release vintages. Bond dates/coupons support holdings maturity mapping.")
    put("AUD", MEASURES[6], "Holdings legs only", p+"rba_ags_bonds.csv", "Bond-level descriptions and ADBH* columns", "Monthly", "AUD million", "Face", "RBA federal nominal bond holdings", "2017-01-31", "2026-10-30", 118, "Need matching gross amounts by maturity/issue before constructing bucket net supply.")
    for c in ("CHF", "DKK", "EUR"):
        put(c, MEASURES[0], "BIS candidate, not matched market-bond series", p+"bis_broad_nominal_candidates.csv", f"S1311/F3/T/_T/N; {c}", "Quarterly", f"{c} bn", "Nominal (N)", "Central government debt securities; all maturities and denomination currencies", "2021-12-31", "2026-03-31", 18, "19-quarter target lacks 2026Q2. No matched central-bank holdings; do not subtract narrow nominal holdings or call it bond-only supply.")
    for c in ("CAD", "GBP", "NZD", "SEK"):
        put(c, MEASURES[4], "Stock-change proxy, not observed issuance flow", "output/cleaned/supply_dynamic_quarterly_panel.csv", "gross_flow_10pp / net_flow_10pp", "Quarterly", "per 10 GDP pp", "Inherited matched stock basis", "Observed quarter-end amounts and holdings", "2023-03-31", "2026-06-30", 14, "Delta G is not independently reconciled gross issuance less redemption/buyback; negative Delta H is not active QT sales.")
    put("CAD", MEASURES[0], "Available, qualified scope", p+"boc_g4.json", "V37371 + V37378", "Monthly", "CAD million", "Par, before inflation uplift", "Bank of Canada bonds plus General Public marketable bonds/notes; excludes government accounts", "2021-12", "2026-06", 55, "Par-compatible accounting. Not a proven CAD-denominated conventional-bond-only universe; source includes notes and real-return principal. Match currency/issuer definitions before a strict nominal-only claim.")
    put("CAD", MEASURES[1], "Available, same-table subtraction", p+"boc_g4.json", "V37371; V37383 government accounts also present", "Monthly", "CAD million", "Par, before inflation uplift", "Bank of Canada bonds, not total central-bank balance sheet", "2021-12", "2026-06", 55, "Net proxy equals V37378 by construction. Government accounts are excluded, not assumed absent; inflation uplift has a separate official series.")
    put("EUR", MEASURES[0], "Available broader-scope sensitivity", p+"ecb_csec_de_long_gov_face.csv", "CSEC.M.N.DE.W0.S13.S1.N.L.LE.F3.L._Z.EUR._T.F.V.N._T", "Monthly", "EUR million", "Face (F)", "German general government S13; original long-term debt F3; all denomination currencies", "2021-12", "2026-06", 55, "Not federal-only Bunds. Select actual quarter ends for holdings match; does not supply issuance or redemptions.")
    put("EUR", MEASURES[1], "Available broader-scope sensitivity", p+"ecb_shss_de_long_gov_face.csv", "SHSS.Q.N.U2.DE.S121.S13.N.A.LE.F3.L._Z.XDC._T.F.V.N._T", "Quarterly", "EUR million", "Face (F)", "Euro-area central-bank holder sector U2/S121, German S13 issuer; long-term F3", "2021-Q4", "2026-Q2", 19, "NOT Bundesbank-only holdings. Latest observation provisional P. Same-issuer/face broad proxy, not Bund free float; issuer own holdings can remain outside central banks.")
    put("EUR", MEASURES[4], "Broader-scope stock-change proxy", "output/cleaned/supply_dynamic_quarterly_panel.csv", "EUR gross_flow_10pp / net_flow_10pp", "Quarterly", "per 10 GDP pp", "Face", "S13 supply less euro-area central-bank holdings", "2023-03-31", "2026-06-30", 14, "Not confirmed government net issuance or identified QT. Keep separate from narrower issuer scopes.")
    put("EUR", MEASURES[6], "Long-term aggregate only", p+"ecb_csec_de_long_gov_face.csv", "MATURITY=L", "Monthly", "EUR million", "Face", "German S13", "2021-12", "2026-06", 55, "Original long-term classification is NOT 5Y/10Y residual-maturity supply; detailed federal debt source not downloaded.")
    put("GBP", MEASURES[0], "Available conventional gross stock", p+"uk_dmo_history.xls", "Table data (gross), Conventional", "Quarterly", "GBP bn", "Nominal; conventional row has no index uplift", "UK conventional gilts; gross includes other official holdings", "2004-03-31", "2026-06-30", 90, "Do not mistake Table data (net) for ex-BoE debt. 19 target quarters available. Last saved 2026-08-07 is not a release-vintage history.")
    put("GBP", MEASURES[1], "Reconstructable APF-only proxy", p+"boe_apf_purchases.xlsx; boe_apf_sales.xlsx; boe_apf.xlsx", "Settlement date, ISIN, nominal allocation, maturity; current snapshot", "Transaction dates; derived month/quarter stocks", "GBP million -> bn", "Nominal, not purchase proceeds", "Monetary-policy APF conventional gilts; not necessarily all BoE portfolios", "2009-03-12", "2026-09-15", None, "7680 purchase and 1499 sale rows; remove matured bonds. Existing code checks October 28 snapshot. Treasury issuance/redemptions are not APF purchases/sales.")
    put("GBP", MEASURES[6], "Coarse gross buckets plus APF bond-level holdings", p+"uk_dmo_history.xls; boe_apf_purchases.xlsx; boe_apf_sales.xlsx", "Portfolio composition (Gross/Net); ISIN maturity", "Quarterly gross; transaction holdings", "GBP bn / percent", "Nominal for conventional amounts", "UK conventional gilts and APF", "2004-03-31", "2026-06-30", 90, "Coarse original bins are not the project's 3-6Y/6-11Y bins. Nominal ISIN-level gross stock needed for exact maturity matching.")
    put("NZD", MEASURES[0], "Available with scope reconciliation", p+"nzdm_bonds_history.xlsx", "Month_end, Nominal, Market Bonds", "Monthly / issue-level", "NZD million", "Nominal face", "Marketable nominal NZGBs; excludes non-market RBNZ/EQC/SRESL issuance", "2000-01-31", "2026-10-31", 325, "325 distinct source dates include irregular/incomplete earlier dates; 19 target quarter ends fully reconciled. Do not infer a continuous monthly calendar from source date count.")
    put("NZD", MEASURES[1], "Corrected D30 bridge, usable 19 target quarters", "data/official/rbnz_d30_2026-11-17/hd30.xlsx; "+p+"nzdm_bonds_history.xlsx", "ROSN.MAB2.P1ZZD minus NZDM non-market RBNZ nominal issuance", "Monthly", "NZD million", "Nominal", "RBNZ marketable nominal NZGB holdings, all portfolios; not LSAP-only", "2015-07-31", "2026-10-31", 136, "19 target dates reconcile to D30 secondary-market memo. Blank D30 EQC remains missing; separate NZDM EQC/SRESL are verified zero on target dates. No historical releases verified.")
    for m in MEASURES[2:4]:
        put("NZD", m, "Latest-month reconciliation only", p+"nzdm_bonds_history.xlsx", "Monthly_change", "One monthly bridge", "NZD million", "Nominal settlement basis", "All NZGBs, nominal/indexed need separation", "2026-10", "2026-10", 1, "Not an historical issuance/redemption series for 2023-2026. Summary dates do not establish actual transaction flows.")
    put("NZD", MEASURES[6], "Gross and holdings require further mapping", p+"nzdm_bonds_history.xlsx; data/official/rbnz_d30_2026-11-17/hd30.xlsx", "Loan Prefix, Maturity Date, nominal gross; D30 aggregate RBNZ", "Monthly", "NZD million", "Nominal", "NZGB marketable nominal", "2000-01-31", "2026-10-31", 325, "Gross bond-level maturities exist, but D30 is not ISIN-level holdings. Cannot allocate aggregate RBNZ holdings into 5Y/10Y bins arbitrarily.")
    put("SEK", MEASURES[0], "Available conventional stock", p+"sweden_conventional_stock.csv; sweden_reports/", "Conventional bonds from 19 archived official reports", "Quarterly extract from monthly reports", "SEK bn", "Nominal", "Swedish conventional government bonds, matched SO1xxx holdings", "2021-12-31", "2026-06-30", 19, "All 19 stock publication dates recorded (2022-01-11 to 2026-07-07); green/real-bond coverage must remain explicit.")
    put("SEK", MEASURES[1], "Available security-level holdings", p+"riksbank_bond_holdings.csv", "Security ID SO1xxx; maturity and ISIN", "Monthly", "SEK units -> bn", "Nominal (official holdings source)", "Riksbank conventional government bonds; real and green excluded by code", "2012-08-31", "2026-09-30", 170, "34 source rows include summaries/notes; never sum all rows. SO1xxx selection must match conventional stock, not all central-government debt.")
    put("SEK", MEASURES[6], "Holdings by maturity; gross reports not normalized by bond", p+"riksbank_bond_holdings.csv; sweden_reports/", "ISIN and Maturity Date", "Monthly holdings; quarterly gross extracts", "SEK units", "Nominal", "Swedish conventional bonds", "2012-08-31", "2026-09-30", 170, "Bond-level gross by matching ISIN still needs extraction before a bucket net-supply claim.")
    for c in COUNTRIES[:-1]:
        put(c, MEASURES[5], "Available N and Y adjustments", p+"oecd_nominal_gdp.csv", f"{c}: B1GQ, V, XDC; ADJUSTMENT=N/Y", "Quarterly", "LCU million, unannualized flows", "Current-price nominal GDP", "Country GDP; EUR here means Germany, not euro area", "2021-Q1", "2026-Q2", 22, "22 observations per adjustment; 19 trailing-four-quarter denominators. Current model uses NSA N sum of four quarters, not the paper's SA convention. No release dates/vintages.")
    put("USD", MEASURES[0], "Available official marketable stocks", "data/official/fiscal_mspd_table_1.csv; fiscal_mspd_table_3_market.csv", "Debt classes; nominal Notes/Bonds CUSIP issue lines", "Monthly", "USD million", "Face/par; indexed principal separate", "U.S. Treasury marketable classes; reviewed nominal Notes/Bonds subset", "2001-01-31", "2026-05-31", 305, "Early table-3 all-security cleaner differs from reviewed nominal-only reconciliation. Never add class totals to issue lines. No release-vintage panel.")
    for m, field in [(MEASURES[2], "issued_amt"), (MEASURES[3], "redeemed_amt")]:
        put("USD", m, "Raw fields present, period meaning not validated", "data/official/fiscal_mspd_table_3_market.csv", field+"; issue_date, maturity_date, src_line_nbr", "Monthly reports / issue lines", "USD million", "Nominal; inflation_adj_amt separate", "Marketable Treasury securities", "2001-01-31", "2026-05-31", 305, "Field names alone do not establish monthly gross flow; issuance-line/summary nesting and cumulative-versus-period scope require reconciliation.")
    put("USD", MEASURES[4], "Outstanding-stock differences only", "output/cleaned/treasury_supply_official_monthly.csv", "Reviewed nominal coupon outstanding changes", "Monthly", "USD million / trillion", "Nominal", "Treasury Notes/Bonds, no Fed subtraction", "2001-01-31", "2026-05-31", 305, "No independently validated net-issuance series. Do not confuse net dealer positions with Fed holdings or net supply.")
    put("USD", MEASURES[5], "Broad debt and ratio, no standalone GDP file located", "data/fred_GFDEBTN.csv; data/fred_GFDEGDQ188S.csv", "GFDEBTN; GFDEGDQ188S", "Quarterly", "USD million / percent", "Broad federal debt, not nominal GDP directly", "Federal debt includes nonmarketable/intragovernmental scope", "1966-01-01", "2026-01-01", 241, "An implied denominator can be calculated but is not an independently sourced GDP series. Quarter-start labeling + forward fill in old exploratory code is not publication-time alignment.")
    put("USD", MEASURES[6], "Available reviewed nominal gross buckets", "data/official/fiscal_mspd_table_3_market.csv; output/cleaned/treasury_interim_monthly_panel.csv", "Notes/Bonds remaining maturity (3,6]Y and (7,11]Y", "Monthly", "USD million / trillion / share percent", "Nominal", "Treasury nominal coupon securities", "2001-01-31", "2026-05-31", 305, "10Y bucket differs from paper (6,11]Y; original issuance tenor is not residual maturity. No matching Fed holdings by bucket.")
    frame = pd.DataFrame(rows)
    frame["publication_dates"] = "Reference dates are not release dates; historical release/vintage evidence not verified unless noted"
    frame["missing_value_rule"] = "Retain missing as missing; do not assume zero"
    return frame.sort_values(["currency", "measure"])


def source_profiles():
    records = []
    panel = pd.read_csv(ROOT / "outputs/samim-stress-supply/sovereign_stress_supply_corrected_panel.csv")
    for c, group in panel.groupby("currency"):
        for field in ["outstanding_lcu_bn", "cb_held_lcu_bn", "nominal_gdp_4q_lcu_bn", "net_supply_pct_gdp",
                      "outstanding_public_date", "holdings_public_date", "gdp_public_date"]:
            records.append(dict(currency=c, measure=field, target_rows=len(group), nonmissing=int(group[field].notna().sum()),
                                missing=int(group[field].isna().sum()), first=group.quarter_end.min(), last=group.quarter_end.max(),
                                note="Germany matching panel is separate; zeros here are counts, never missing amounts imputed to zero"))
    pd.DataFrame(records).to_csv(OUT / "existing_panel_missingness.csv", index=False)
    for name in ["rba_ags_summary.csv", "rba_ags_bonds.csv", "rba_d4.csv"]:
        with (OFF/name).open(encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        header = next(i for i, r in enumerate(rows) if r and r[0] == "Series ID")
        raw = pd.DataFrame([r for r in rows[header+1:] if r], columns=rows[header])
        dates = pd.to_datetime(raw.iloc[:, 0], format="mixed", dayfirst=True)
        for field in raw.columns[1:]:
            if not field:
                continue
            values = pd.to_numeric(raw[field], errors="coerce")
            records.append(dict(currency="AUD", measure=field, target_rows=len(raw), nonmissing=int(values.notna().sum()),
                                missing=int(values.isna().sum()), first=dates[values.notna()].min(), last=dates[values.notna()].max(), note=name))
    pd.DataFrame(records).to_csv(OUT / "source_coverage_checks.csv", index=False)


def cds_coverage():
    path = Path("/Users/charlotte/Downloads/Bloomberg_8_Country_5Y_10Y_Sovereign_CDS_BDH_Template.xlsx")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    summary, coverage = [], []
    for sheet in wb:
        rows = list(sheet.values)
        if not str(rows[0][0]).endswith("SOVEREIGN CDS"):
            continue
        dates, serial = [], 0
        for row in rows[10:]:
            if not isinstance(row[1], (int, float)):
                continue
            if isinstance(row[0], date):
                dates.append(pd.Timestamp(row[0]))
            elif isinstance(row[0], (int, float)) and 40000 < row[0] < 60000:
                dates.append(pd.Timestamp(from_excel(row[0], wb.epoch)))
                serial += 1
        dates = pd.DatetimeIndex(dates)
        assert dates.is_unique
        monthly = pd.Series(1, index=dates).resample("ME").count().ge(15)
        quarterly = monthly.groupby(monthly.index.to_period("Q")).agg(["sum", "size"])
        good = quarterly["sum"].eq(3) & quarterly["size"].eq(3)
        target = pd.period_range("2023Q1", "2026Q2", freq="Q")
        good = good.reindex(target, fill_value=False)
        currency, tenor = rows[2][1], "10y" if sheet.title.endswith("10Y") else "5y"
        summary.append(dict(currency=currency, tenor=tenor, observations=len(dates), first=dates.min(), last=dates.max(),
                            excel_serial_dates=serial, eligible_quarterly_levels=int(good.sum()),
                            adjacent_eligible_quarter_changes=int((good & good.shift(fill_value=False)).sum()),
                            source_path=str(path), raw_metadata_ticker=rows[4][1], quote_units="Candidate bps; DES unverified"))
        coverage += [dict(currency=currency, tenor=tenor, quarter=str(q), eligible_cds_level=bool(v)) for q, v in good.items()]
    wb.close()
    result = pd.DataFrame(summary)
    assert len(result) == 16 and result.observations.sum() == 12111
    result.to_csv(OUT / "existing_cds_raw_coverage.csv", index=False)
    pd.DataFrame(coverage).to_csv(OUT / "cds_quarter_availability.csv", index=False)
    return path


def file_manifest():
    pattern = re.compile(r"supply|dealer|gdp|fiscal|fred_GFD|boc_g4|apf|dmo|nzdm|rba_|riksbank|sweden_|ecb_csec|ecb_shss|aofm_|bis_broad|hd30|cds|Treasury_Convenience_(Interim|Final)|Post_Meeting|Current_Progress", re.I)
    records = []
    for folder in ["src", "notebooks", "data", "output/cleaned", "output/tables", "output/report", "output/final", "outputs", "docs", "results", "tests"]:
        for p in (ROOT/folder).rglob("*"):
            if not p.is_file() or "__pycache__" in str(p) or "supply_audit_2026-12-04" in str(p):
                continue
            if pattern.search(str(p.relative_to(ROOT))) or p.parent.name == "notebooks":
                if p.suffix not in {".py", ".csv", ".xlsx", ".xls", ".json", ".ipynb", ".md", ".pdf", ".gz"}:
                    continue
                rel = p.relative_to(ROOT)
                twin = ROOT / "collaboration/treasury-convenience-research" / rel
                digest = sha(p)
                records.append(dict(path=str(rel), bytes=p.stat().st_size, sha256=digest,
                                    collaboration_copy_exists=twin.is_file(),
                                    collaboration_copy_same=(digest == sha(twin)) if twin.is_file() else None))
    pd.DataFrame(records).to_csv(OUT / "repository_file_manifest.csv", index=False)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    protected = [*ROOT.glob("src/analyze*.py"), *ROOT.glob("notebooks/*.ipynb")]
    before = {str(p.relative_to(ROOT)): sha(p) for p in protected}
    inventory().to_csv(OUT / "comprehensive_supply_inventory.csv", index=False)
    source_profiles()
    cds = cds_coverage()
    file_manifest()
    after = {str(p.relative_to(ROOT)): sha(p) for p in protected}
    assert before == after, "Audit must not change models or notebooks"
    receipt = dict(date="2026-12-04", mode="Audit only: no new regressions, financial data downloads or pipeline edits",
                   inventory_rows=len(inventory()), protected_files_unchanged=before,
                   local_cds_source_sha256=sha(cds), missing_extraction="Sovereign_CDS_5Y_10Y_Complete_Extracted.xlsx",
                   scope="Local project and collaboration copies, prior saved results, and official-source metadata")
    (OUT / "audit_receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(f"Audit complete: {receipt['inventory_rows']} inventory rows; {len(before)} analysis/notebook files unchanged.")


if __name__ == "__main__":
    main()
