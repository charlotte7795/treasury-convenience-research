"""Extract and cross-check Swedish conventional ISINs from official PDF text."""

import argparse
import re
from pathlib import Path

import pandas as pd

AMOUNT = r"\d{1,3}(?:[ \u00a0]\d{3})+"
ISO_DATE = r"\d{4}-\d{2}-\d{2}"
SECURITY = r"SGB (1\d{3})[ \t]+(\d+(?:[.,]\d+)?)%"
APPENDIX = rf"(?m)^{SECURITY}[^\n]*\n\1\nSEK\n(SE[A-Z0-9]{{10}})\n[^\n]+\n[^\n]+\n({ISO_DATE})\n({ISO_DATE})\n[^\n]*?[ \t]+({AMOUNT})[ \t]*$"
STOCK = rf"(?m)^{SECURITY}[^\n]*\n{ISO_DATE}\n[^\n]*?[ \t]+({AMOUNT})[ \t]*$"


def face_amount(s):
    return int(re.sub(r"\s+", "", s))


def extract(file):
    data = file.read_text(encoding="utf-8")
    start = data.index("\nCAPITAL MARKET\n")
    end = data.index("\nInflation-linked bonds", start)
    main = data[start:end]
    rows = re.findall(APPENDIX, data)
    stocks = {series: face_amount(face) for series, _, face in re.findall(STOCK, main)}
    total = re.search(rf"(?m)^Government bonds\n({AMOUNT})[ \t]*$", data)
    # One PDF lays out the nominal column separately. Its appendix still carries
    # each complete ISIN row, and the separate total must reconcile in all months.
    if not stocks:
        assert file.stem == "2023-07-31", file
        stocks = {series: face_amount(face) for series, _, _, _, _, face in rows}
    assert rows and stocks and total, file
    zero_lines = set(re.findall(r"(?m)^SGB (1\d{3})[^\n]*\n[0-9-]+\n- [^\n]+ 0[ \t]*$", main))
    assert set(stocks) | zero_lines == set(re.findall(r"SGB (1\d{3})", main)), file
    assert len(rows) == len(stocks) and sum(stocks.values()) == face_amount(total[1]), file
    result = []
    for series, coupon, isin, issued, maturity, face in rows:
        assert face_amount(face) == stocks[series], (file, series)
        result.append(dict(month=file.stem, series=series, isin=isin, first_issue=issued,
                           maturity=maturity, coupon_pct=float(coupon.replace(",", ".")),
                           outstanding_sek=stocks[series]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text_dir", type=Path)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    files = sorted(args.text_dir.glob("*.txt"))
    assert len(files) == 40
    rows = [row for file in files for row in extract(file)]
    frame = pd.DataFrame(rows)
    assert not frame.duplicated(["month", "isin"]).any()
    frame.to_csv(args.csv, index=False)


if __name__ == "__main__":
    main()
