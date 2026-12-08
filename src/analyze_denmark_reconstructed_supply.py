"""Denmark timing sensitivity from annual anchors plus detailed nominal trading flows."""

import argparse
import json
from pathlib import Path
import re

import pandas as pd

from src.analyze_additional_country_supply import MONTHS, supply_buckets
from src.analyze_australia_supply_timing import prices
from src.analyze_two_country_supply import complete, diagnostics

REPORT_ROW = re.compile(
    r"^DGB (\d+\.\d+) per cent \d{4}(G?) ([\d,]+|-) ([\d,]+|-) ([\d,]+|-) "
    r"([\d,]+|-) (\d{1,2} \w{3} \d{4}) (DK\w{10})$", re.M
)


def anchors(raw):
    terms, values = {}, {}
    table = next(t for t in pd.read_html(raw / "dk_report_2023.html")
                 if 6 in t and t[6].eq("DK0009923567").any())
    for label, face22, _, _, face23, maturity, isin in table.itertuples(index=False, name=None):
        coupon = re.match(r"^DGB ([0-9.]+)%", str(label))
        if coupon and "Green" not in label:
            terms[isin] = (pd.Timestamp(maturity), float(coupon[1]))
            values[isin, 2022] = float(face22)
            values[isin, 2023] = float(face23)
    for year in (2024, 2025):
        text = (raw / f"dk_report_{year}.txt").read_text()
        body = text.split(f"Domestic government loans end of {year}", 1)[1].split("Inflation-indexed bullet", 1)[0]
        for coupon, green, before, _, _, after, maturity, isin in REPORT_ROW.findall(body):
            if not green:
                parsed = (pd.Timestamp(maturity), float(coupon))
                assert terms.setdefault(isin, parsed) == parsed
                for ref, face in [(year - 1, before), (year, after)]:
                    face = 0 if face == "-" else int(face.replace(",", ""))
                    assert values.setdefault((isin, ref), face) == face
    last = json.loads((raw / "dk_nominal.json").read_text())["data"]
    for issue in last:
        parsed = pd.Timestamp(issue["Maturity"]), float(issue["Coupon"])
        assert terms.setdefault(issue["ISIN"], parsed) == parsed
    return terms, values


def build(raw):
    terms, values = anchors(raw)
    balance = pd.read_csv(raw / "dk_balance_gov_asset.csv", sep=";")
    window = balance.loc[balance.TID.isin(MONTHS.strftime("%YM%m"))]
    assert len(window) == 40 and window.INDHOLD.eq(0).all()
    trades = pd.read_csv(raw / "dk_trades.csv", sep=";", parse_dates=["Trade Date"])
    trade_name = trades.Bond.str.fullmatch(r"DGB [\d.]+ per cent \d{4}")
    active = trades.loc[trade_name & trades["Trade Date"].between("2023-01-01", MONTHS[-1])]
    assert set(active.ISIN) <= set(terms)
    reconstruction, bridge = [], []
    for isin, (maturity, coupon) in terms.items():
        dated = trades.loc[trades.ISIN.eq(isin)].groupby("Trade Date")["Net-issuance, Nominal"].sum().sort_index()
        for month in MONTHS:
            if maturity <= month:
                continue
            since = pd.Timestamp(month.year - 1, 12, 31)
            initial = values.get((isin, since.year), 0)
            flow = dated.loc[(dated.index > since) & (dated.index <= month)].sum()
            face = initial + flow
            # At December use the published stock as an anchor. The discrepancy
            # is reported separately and is not spread across other months.
            if month.month == 12:
                official = values.get((isin, month.year))
                if official is None:
                    assert face == 0, (isin, month)
                    continue
                bridge.append(dict(month=month, isin=isin, predicted_mn=face,
                                   official_mn=official, official_minus_predicted_mn=official-face))
                face = official
            assert face >= 0
            if face:
                reconstruction.append(dict(month=month, isin=isin, maturity=maturity,
                                           coupon=coupon, gross_lcu=face*1e6, held_lcu=0, frequency=1))
    return pd.DataFrame(reconstruction), pd.DataFrame(bridge), window


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    bonds, bridge, balance = build(args.raw)
    totals = supply_buckets(bonds, allow_empty=True)
    panel = complete(totals.merge(prices("DKK"), on=["month", "tenor"], validate="m:1"), "DKK")
    lags, years = diagnostics(panel)
    for name, data in [("dk_bonds_reconstructed", bonds), ("dk_annual_reconciliation", bridge),
                       ("dk_balance_audit", balance), ("dk_monthly_reconstructed", panel),
                       ("dk_lags_reconstructed", lags), ("dk_calendar_reconstructed", years)]:
        data.to_csv(args.out / (name + ".csv"), index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
