"""Build UK and Canadian monthly outside-central-bank supply and run timing tests."""

import argparse
from io import StringIO
from pathlib import Path
import re

import numpy as np
import pandas as pd

from src.analyze_australia_duration_supply import BANDS, END, START, unit_dv01
from src.analyze_australia_supply_timing import prices
from src.analyze_treasury_interim import ROOT
from src.analyze_two_country_supply import complete, diagnostics

MONTHS = pd.date_range(START, END, freq="ME")
OFFICIAL = ROOT / "data/official/stress_supply_2026-11-03"
UK_SNAPSHOT = pd.Timestamp("2026-10-28")


def month_end(dates):
    return pd.to_datetime(dates) + pd.offsets.MonthEnd(0)


def cad_gross_old(path, real_isins):
    report = path.read_text()
    date = pd.Timestamp(re.search(r"As Of/En date du\s*:\s*<b>(\d{4}\.\d{2}\.\d{2})", report)[1])
    table = next(t for t in pd.read_html(StringIO(report)) if t.iloc[0, 0] == "Bonds / Obligations")
    rows = table.loc[table[3].astype(str).str.fullmatch("CA[A-Z0-9]{10}")].copy()
    gross = pd.to_numeric(rows[4])
    total = pd.to_numeric(table.loc[table[0].str.startswith("Bonds Outstanding", na=False), 4]).item()
    assert gross.sum() == total
    # In the original HTML, index-linked bonds carry a separate inflation adjustment.
    real_isins.update(rows.loc[rows[5].notna(), 3])
    nominal = rows.loc[rows[5].isna() & pd.to_numeric(rows[1], errors="coerce").notna()]
    return pd.DataFrame({"month": month_end(date), "gross_date": date, "isin": nominal[3],
                         "maturity": pd.to_datetime(nominal[0], format="%Y.%m.%d"),
                         "coupon": pd.to_numeric(nominal[1]), "gross_lcu": pd.to_numeric(nominal[4])})


def cad_api(path):
    raw = pd.read_csv(StringIO(path.read_text().split('"OBSERVATIONS"\n', 1)[1]), low_memory=False)
    raw.columns = raw.columns.str.replace(r"^DOM_DBT_|_2025$", "", regex=True)
    rows = raw.loc[raw.INSTRUMENT_TYPE.eq("BD-FIX")].rename(columns={
        "AS_OF_DATE": "gross_date", "ISIN": "isin", "MATURITY_DATE": "maturity",
        "COUPON_RATE": "coupon", "OUTSTANDING_AMOUNT": "gross_lcu",
    })[["gross_date", "isin", "maturity", "coupon", "gross_lcu"]]
    return rows.assign(gross_date=pd.to_datetime(rows.gross_date), maturity=pd.to_datetime(rows.maturity),
                       month=month_end(rows.gross_date))


def canada(raw):
    all_holds = []
    for path in sorted(raw.glob("cad_hold_????_??.html")):
        report = path.read_text()
        date = pd.Timestamp(re.search(r"As of date:\s*([A-Za-z]+ \d+, \d{4})", report)[1])
        table = pd.read_html(StringIO(report), attrs={"id": "bonds"})[0]
        rows = table.loc[table.ISIN.notna()].rename(columns={
            "ISIN": "isin", "Maturity": "hold_maturity", "Coupon rate": "hold_coupon", "Par value": "held_lcu",
        })[["isin", "hold_maturity", "hold_coupon", "held_lcu"]]
        all_holds.append(rows.assign(hold_date=date, month=month_end(date),
                                     hold_maturity=pd.to_datetime(rows.hold_maturity)))
    holds = pd.concat(all_holds)
    dates = holds[["month", "hold_date"]].drop_duplicates()
    assert pd.DatetimeIndex(dates.month).to_period("M").equals(MONTHS.to_period("M")), dates
    real_isins = set()
    gross_old = pd.concat(cad_gross_old(f, real_isins) for f in sorted(raw.glob("cad_gross_????_??.html")))
    gross_new = pd.concat(cad_api(raw / f) for f in ("cad_api_2025.csv", "cad_api_current.csv"))
    gross_new = gross_new.merge(dates, on="month", validate="m:1")
    gross_new = gross_new.loc[gross_new.gross_date.le(gross_new.hold_date)]
    last = gross_new.groupby("month").gross_date.transform("max")
    gross = pd.concat([gross_old, gross_new.loc[gross_new.gross_date.eq(last)].drop(columns="hold_date")])
    assert pd.DatetimeIndex(gross.month.unique()).to_period("M").equals(MONTHS.to_period("M"))
    matched = gross.merge(holds, on=["month", "isin"], how="left", validate="1:1")
    matched = matched.merge(dates, on="month", suffixes=("", "_official"), validate="m:1")
    assert ((matched.gross_date - matched.hold_date_official).dt.days.abs() <= 4).all()
    both = matched.hold_maturity.notna()
    assert matched.loc[both, "maturity"].eq(matched.loc[both, "hold_maturity"]).all()
    np.testing.assert_allclose(matched.loc[both, "coupon"], pd.to_numeric(matched.loc[both, "hold_coupon"]))
    matched["held_lcu"] = matched.held_lcu.fillna(0)
    matched["hold_date"] = matched.pop("hold_date_official")
    # The holding table also contains real-return securities. Keep the fixed
    # nominal scope from the gross source, and audit the omitted positions.
    excluded = holds.merge(gross[["month", "isin"]], on=["month", "isin"], how="left", indicator=True)
    excluded = excluded.loc[excluded._merge.eq("left_only")].drop(columns="_merge")
    assert set(excluded["isin"]) <= real_isins, excluded.to_string()
    return matched.drop(columns=["hold_coupon", "hold_maturity"]).assign(frequency=2), excluded


def apf_trades():
    chunks = []
    column = "Total allocation (nominal £mn)"
    for label, sign in [("purchases", 1), ("sales", -1)]:
        table = pd.read_excel(OFFICIAL / f"boe_apf_{label}.xlsx", header=1)
        rows = table.loc[table.ISIN.notna()].copy()
        dates = rows["Bond\n"].str.extract(r"_(\d{2})(\d{2})(\d{2})$")
        maturity = pd.to_datetime("20" + dates[2] + dates[1] + dates[0], format="%Y%m%d")
        chunks.append(pd.DataFrame({"isin": rows.ISIN, "settle": pd.to_datetime(rows["Settlement date"]),
                                    "maturity": maturity, "flow_mn": sign * pd.to_numeric(rows[column])}))
    result = pd.concat(chunks, ignore_index=True)
    assert result.groupby("isin").maturity.nunique().eq(1).all() and result.maturity.gt(result.settle).all()
    return result


def uk_holdings(trades, dates):
    rows = []
    for date in dates:
        alive = trades.loc[trades.settle.le(date) & trades.maturity.gt(date)]
        stock = alive.groupby(["isin", "maturity"], as_index=False).flow_mn.sum()
        assert stock.flow_mn.min() > -.01
        rows.append(stock.assign(hold_date=date, month=month_end(date), held_lcu=stock.flow_mn.clip(lower=0) * 1e6))
    return pd.concat(rows)


def united_kingdom(raw):
    amounts = pd.read_excel(raw / "BGSAmounts.xlsx", header=None)
    details = pd.read_excel(raw / "BGSDetails.xlsx", sheet_name="Details", header=4)
    details = details.loc[details["ISIN Code"].str.fullmatch("GB[A-Z0-9]{10}", na=False)].rename(columns={
        "Sequence": "sequence", "ISIN Code": "isin", "Latest redemption date": "maturity", "%": "coupon",
    })
    details = details[["sequence", "isin", "maturity", "coupon", "Frequency"]]
    dates = pd.to_datetime(amounts.iloc[1], errors="coerce", format="mixed")
    columns = dates.index[dates.between(START, END)]
    assert pd.DatetimeIndex(month_end(dates.loc[columns])).to_period("M").equals(MONTHS.to_period("M"))
    long = amounts.loc[5:, [0, *columns]].rename(columns={0: "sequence"}).melt(
        id_vars="sequence", var_name="col", value_name="gross_mn"
    )
    long["gross_mn"] = pd.to_numeric(long.gross_mn, errors="coerce")
    long = long.loc[long.gross_mn.gt(0)].merge(details, on="sequence", validate="m:1")
    long["gross_date"] = long.col.map(dates)
    long["month"] = month_end(long.gross_date)
    long["maturity"] = pd.to_datetime(long.maturity, errors="raise", format="mixed")
    long["frequency"] = pd.to_numeric(long.Frequency).astype(int)
    assert long.frequency.isin([1, 2]).all()
    gross = long.assign(gross_lcu=long.gross_mn * 1e6)[
        ["month", "gross_date", "isin", "maturity", "coupon", "gross_lcu", "frequency"]]
    assert not gross.duplicated(["month", "isin"]).any()
    trades = apf_trades()
    holds = uk_holdings(trades, list(dates.loc[columns]) + [UK_SNAPSHOT])
    snapshot = pd.read_excel(OFFICIAL / "boe_apf.xlsx", header=1)
    official = snapshot.loc[pd.to_datetime(snapshot["Maturity Date"], errors="coerce").notna(), "Total Nominal (£bn)"].sum()
    assert abs(holds.loc[holds.hold_date.eq(UK_SNAPSHOT), "held_lcu"].sum() / 1e9 - official) < .15
    held = holds.loc[holds.hold_date.ne(UK_SNAPSHOT)]
    merged = gross.merge(held, on=["month", "isin", "maturity"], validate="1:1", indicator=True, how="outer")
    missing = merged.loc[merged._merge.eq("right_only") & merged.held_lcu.gt(1e4)]
    assert missing.empty, missing.to_string()
    matched = merged.loc[~merged._merge.eq("right_only")].drop(columns=["_merge", "flow_mn"]).copy()
    return matched.assign(hold_date=matched.gross_date, held_lcu=matched.held_lcu.fillna(0))


def supply_buckets(matched, *, allow_empty=False):
    assert matched.gross_lcu.gt(0).all()
    assert matched.held_lcu.between(0, matched.gross_lcu + 1e4).all(), matched.loc[matched.held_lcu.gt(matched.gross_lcu + 1e4)].to_string()
    matched["outside_face_bn"] = (matched.gross_lcu - matched.held_lcu).clip(lower=0) / 1e9
    matched["outside_dv01"] = matched.outside_face_bn * [
        unit_dv01(r.month, r.maturity, r.coupon, .04, frequency=r.frequency) for r in matched.itertuples()
    ]
    remaining = (matched.maturity - matched.month).dt.days / 365.25
    rows = []
    for band, tenors in BANDS.items():
        for tenor, (lo, hi) in tenors.items():
            subset = matched.loc[remaining.ge(lo) & remaining.lt(hi)]
            groups = subset.groupby("month")
            totals = groups[["outside_face_bn", "outside_dv01"]].sum()
            totals["bond_lines"] = groups.size()
            totals = totals.reindex(MONTHS, fill_value=0 if allow_empty else None)
            assert totals.notna().all().all()
            rows.append(totals.rename_axis("month").reset_index().assign(band=band, tenor=tenor))
    return pd.concat(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "output/all_country_supply")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cad, excluded = canada(args.raw)
    gbp = united_kingdom(args.raw)
    outputs = []
    for currency, bonds in [("CAD", cad), ("GBP", gbp)]:
        supply = supply_buckets(bonds)
        bonds.to_csv(args.output / f"{currency.lower()}_bond_matches.csv", index=False)
        outputs.append(complete(supply.merge(prices(currency), on=["month", "tenor"], validate="m:1"), currency))
    panel = pd.concat(outputs)
    lags, years = diagnostics(panel)
    for name, data in [("monthly_additional", panel), ("lag_diagnostics_additional", lags),
                       ("calendar_periods_additional", years), ("cad_excluded_holdings", excluded)]:
        data.to_csv(args.output / f"{name}.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
