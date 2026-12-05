"""Match supplied AOFM nominal settlement face values to observed RBA bond holdings."""

import csv
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/official/aofm_2026-12-04"
RBA = ROOT / "data/official/stress_supply_2026-11-03"
OUT = ROOT / "output/final_execution_2026-12-04"
MONTHS = pd.date_range("2021-12-31", "2026-06-30", freq="ME")
QUARTERS = pd.date_range(MONTHS[0], MONTHS[-1], freq="QE")


def rba_table(name):
    with (RBA/name).open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    header = next(i for i,r in enumerate(rows) if r and r[0] == "Series ID")
    frame = pd.DataFrame([r for r in rows[header+1:] if r], columns=rows[header])
    dates = pd.DatetimeIndex(pd.to_datetime(frame.iloc[:,0], format="%d-%b-%Y"))
    frame.index = dates.to_period("M").to_timestamp("M")
    frame = frame.iloc[:,1:].apply(pd.to_numeric)
    assert frame.index.is_unique
    return frame, pd.Series(dates, index=frame.index), rows


def nominal_stock():
    raw = pd.read_excel(RAW/"nominal_bonds_settlement.xlsx", sheet_name="FaceValue", header=None)
    assert raw.iloc[1,1] == "LIABILITY" and raw.iloc[2,1] == "AUD"
    assert raw.iloc[3,1] == "Treasury Bonds" and raw.iloc[4,-1] == "Total AUD Treasury Bonds"
    assert "par" in pd.read_excel(RAW/"nominal_bonds_settlement.xlsx", sheet_name="Notes",header=None).iloc[0,0]
    dates = pd.DatetimeIndex(pd.to_datetime(raw.iloc[6:,0]))
    assert dates.is_unique and dates.is_month_end.all()
    values = raw.iloc[6:,1:-1].apply(pd.to_numeric).set_axis(dates).set_axis(range(raw.shape[1]-2),axis=1)
    total = pd.to_numeric(raw.iloc[6:,-1]).set_axis(dates)
    np.testing.assert_allclose(values.sum(axis=1,min_count=1),total,atol=.01)
    values, total = values.loc[MONTHS], total.loc[MONTHS]
    # The published liability sign is negative; retain source blanks rather than filling them.
    assert total.lt(0).all() and not values.gt(0).any().any()
    metadata = pd.DataFrame(dict(column=values.columns, maturity=pd.to_datetime(raw.iloc[4,1:-1]).to_numpy(),
                                 coupon=pd.to_numeric(raw.iloc[5,1:-1]).to_numpy()))
    amounts = (-values/1e9).rename_axis("month").reset_index().melt(
        id_vars="month",var_name="column",value_name="gross_bn").dropna(subset=["gross_bn"])
    amounts = amounts.merge(metadata,on="column",validate="m:1")
    bonds = amounts.groupby(["month","maturity","coupon"],as_index=False).gross_bn.sum(min_count=1)
    anchor = pd.read_csv(RBA/"aofm_fy2022_treasury_bonds.csv").outstanding_lcu_bn.item()
    assert abs(-total.loc["2022-06-30"]/1e9-anchor) <= .0005
    return -total/1e9, -values/1e9, metadata, bonds


def transaction_table(filename):
    raw = pd.read_excel(RAW/filename,sheet_name="Transactions",header=1)
    amount = "Amount Allotted" if "Amount Allotted" in raw else "Amount Repurchased"
    assert raw.iloc[0,raw.columns.get_loc(amount)] == "$"
    data = raw.iloc[1:].copy()
    held = pd.to_datetime(data["Date Held"],errors="coerce")
    settled = pd.to_datetime(data["Date Settled"],errors="coerce")
    assert not (held.ge("2022-01-01") & settled.isna()).any()
    data["Date Settled"] = settled
    return data.loc[settled.notna()]


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    gross, values, metadata, bonds = nominal_stock()
    rba, source_dates, rows = rba_table("rba_ags_bonds.csv")
    rba = rba.loc[MONTHS]/1000
    summary, _, _ = rba_table("rba_ags_summary.csv")
    held = summary.loc[MONTHS,"AGSHSTOT"]/1000
    assert rba.notna().all().all() and held.notna().all()
    np.testing.assert_allclose(rba.sum(axis=1),held,atol=.002)
    descriptions = dict(zip(rows[10][1:],rows[2][1:]))
    # Resolve by maturity and coupon, not ticker substrings or approximate duration.
    meta = []
    for series in rba:
        match = re.search(r"(\d+(?:\.\d+)?)%\s+(\d{2}-[A-Za-z]{3}-\d{4})",descriptions[series])
        assert match is not None
        meta.append(dict(series=series,coupon=float(match[1]),maturity=pd.to_datetime(match[2],format="%d-%b-%Y")))
    positions = rba.rename_axis("month").reset_index().melt(id_vars="month",var_name="series",value_name="held_bn")
    positions = positions.merge(pd.DataFrame(meta),on="series",validate="m:1")
    positive = positions.loc[positions.held_bn.gt(0)].merge(bonds,on=["month","maturity","coupon"],how="left",validate="1:1")
    assert positive.gross_bn.notna().all() and positive.held_bn.le(positive.gross_bn+.002).all()
    positive.to_csv(OUT/"australia_bond_scope_match.csv",index=False)
    monthly = pd.DataFrame(dict(outstanding_lcu_bn=gross,cb_held_lcu_bn=held,rba_reference_date=source_dates.reindex(MONTHS)))
    assert ((monthly.index-monthly.rba_reference_date).dt.days.between(0,4)).all()
    monthly["net_lcu_bn"] = gross-held
    assert monthly.net_lcu_bn.gt(0).all()
    monthly.to_csv(OUT/"australia_matched_monthly.csv",index_label="month")
    quarterly = monthly.loc[QUARTERS].copy()
    quarterly["scope_reconciled"] = True
    quarterly.to_csv(OUT/"australia_verified_quarterly.csv",index_label="quarter_end")

    issuance = transaction_table("nominal_bond_issuance.xlsx")
    issuance = issuance.loc[issuance["Date Settled"].between("2022-01-01","2026-06-30")].copy()
    assert not issuance.duplicated(["Date Settled","ISIN","Tender Number"]).any()
    issuance["nominal_bn"] = pd.to_numeric(issuance["Amount Allotted"])/1e9
    assert issuance.nominal_bn.gt(0).all()
    issuance.to_csv(OUT/"australia_settled_issuance_transactions.csv",index=False)
    buybacks = transaction_table("nominal_bond_buybacks.xlsx")
    buybacks = buybacks.loc[buybacks["Date Settled"].between("2022-01-01","2026-06-30")]
    assert buybacks.empty
    switches = [pd.read_excel(RAW/"nominal_bond_switches.xlsx",sheet_name=name,header=None)
                for name in ("TBConversion","TBSwitch")]
    switch_dates = [v for data in switches for v in pd.to_datetime(data.iloc[:,0],errors="coerce",format="mixed").dropna()]
    assert switch_dates
    assert not any(pd.Timestamp("2022-01-01") <= d <= MONTHS[-1] for d in switch_dates)
    flows = []
    for date in MONTHS[1:]:
        previous = date-pd.offsets.MonthEnd(1)
        maturing = metadata.maturity.gt(previous) & metadata.maturity.le(date)
        prior = values.loc[previous,maturing.to_numpy()]
        assert prior.notna().all()
        redemption = prior.sum()
        issued = issuance.loc[issuance["Date Settled"].between(previous+pd.Timedelta(days=1),date),"nominal_bn"].sum()
        before_maturity = positions.loc[positions.month.eq(previous) & positions.maturity.gt(previous) & positions.maturity.le(date),"held_bn"].sum()
        position_change = rba.loc[date]-rba.loc[previous]
        nonmaturity = ~pd.Series([m["maturity"].to_period("M")==date.to_period("M") for m in meta],index=rba.columns)
        nonmaturity_absolute = position_change.loc[nonmaturity].abs().sum()
        change = gross.loc[date]-gross.loc[previous]
        residual = change-issued+redemption
        assert abs(residual) <= .0001
        between_dates = issuance["Date Settled"].gt(monthly.loc[date,"rba_reference_date"]) & issuance["Date Settled"].le(date)
        assert not between_dates.any(), "Do not align reference dates across an issuance settlement"
        flows.append(dict(month=date,gross_stock_change_bn=change,settled_gross_issuance_bn=issued,
                          scheduled_maturity_principal_bn=redemption,recorded_buyback_events=0,
                          recorded_switch_events=0,unexplained_stock_flow_residual_bn=residual,
                          cb_holdings_change_bn=held.loc[date]-held.loc[previous],
                          maturity_aligned_cb_reduction_bn=before_maturity,
                          nonmaturity_cb_position_change_abs_bn=nonmaturity_absolute))
    flow = pd.DataFrame(flows)
    flow.to_csv(OUT/"australia_monthly_stock_flow_bridge.csv",index=False)
    window = flow.loc[flow.month.between("2023-04-30","2026-06-30")]
    assert window.nonmaturity_cb_position_change_abs_bn.eq(0).all()
    np.testing.assert_allclose(-window.cb_holdings_change_bn.sum(),window.maturity_aligned_cb_reduction_bn.sum(),atol=.002)
    window.sum(numeric_only=True).to_frame("March2023_to_June2026").to_csv(OUT/"australia_endpoint_flow_accounting.csv")
    receipt = dict(months=len(monthly),quarters=len(quarterly),positive_holding_bond_month_matches=len(positive),
                   first=str(MONTHS[0].date()),last=str(MONTHS[-1].date()),units="AUD billions; face/par",
                   gross_scope="AUD nominal Commonwealth Treasury Bonds including nominal Green Treasury Bond; no indexed bonds or bills",
                   gross_reference="Calendar month-end, settlement basis; published liability sign reversed",
                   holdings_scope="RBA nominal Commonwealth bond holdings; 32 observed bond series sum to published AGSHSTOT",
                   blanks="AOFM blanks retained; aggregate total used, not filled individual cells",
                   active_sales="No observed nonmaturity net position changes after March 2023; gross active trades not independently observed",
                   flow_scope="Actual settled issuance plus scheduled maturities from prior-month nominal stock; small residual retained, not forced to zero",
                   max_monthly_stock_flow_residual_aud=float(flow.unexplained_stock_flow_residual_bn.abs().max()*1e9),
                   recorded_buybacks="No events in provided archive for analysis window; not independently certified exhaustive",
                   recorded_switches="No events in provided conversion/switch archive for analysis window",
                   history_vintages="Not verified; retrospective use only")
    (OUT/"australia_scope_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2))
    return monthly, flow


if __name__ == "__main__":
    main()
