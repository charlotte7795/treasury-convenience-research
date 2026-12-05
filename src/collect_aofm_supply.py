"""Archive the official nominal Commonwealth bond files linked by the AOFM Data Hub."""

import hashlib
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data/official/aofm_2026-12-04"
FILES = {
    "nominal_bonds_settlement.xlsx": "2025-05-02/portfolio_aggregate_-_treasury_bonds_-_settlement.xlsx",
    "nominal_bond_issuance.xlsx": "2025-06-20/treasury%20bonds%20-%20issuance.xlsx",
    "nominal_bond_buybacks.xlsx": "2025-06-06/treasury%20bonds%20-%20buybacks.xlsx",
    "nominal_bond_switches.xlsx": "2025-06-06/treasury%20bonds%20-%20conversion%20and%20switch.xlsx",
}


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    records = []
    for name, suffix in FILES.items():
        url = "https://www.aofm.gov.au/sites/default/files/" + suffix
        try:
            response = requests.get(url, timeout=(10, 15))
            response.raise_for_status()
            if not response.content.startswith(b"PK"):
                raise ValueError(f"Expected XLSX, not an access/error page: {url}")
        except (requests.RequestException, ValueError) as error:
            records.append(dict(file=name, url=url, attempted="2026-12-04", status="access_failed",
                                error=str(error)))
            print(name, str(error), flush=True)
        else:
            (DEST / name).write_bytes(response.content)
            records.append(dict(file=name, url=url, downloaded="2026-12-04", status="downloaded",
                                sha256=hashlib.sha256(response.content).hexdigest(),
                                bytes=len(response.content), last_modified=response.headers.get("Last-Modified")))
            print(name, len(response.content), flush=True)
    (DEST / "source_manifest.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
