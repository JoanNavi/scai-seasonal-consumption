"""Check that the raw inputs expected by notebooks/01_data_parsing.ipynb are present.

Usage:
    python scripts/check_inputs.py [DATA_DIR]

DATA_DIR defaults to $SCAI_DATA_BASE, or ./data. Only CSV headers are read (plus the
SPEI zone_id column, to confirm a NATIONAL zone exists). Nothing is modified.
Exit code 0 = all required checks pass; 1 = at least one required check fails.
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

DEMAND_DIR = "Consumer Demand/Aggregated Demand/aggregated totals, no demography segment"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# (label, candidate relative paths (first existing wins), required columns, required?)
SPECS = [
    ("DIM_FOOD_CATEGORY", ["DIM_FOOD_CATEGORY.csv"],
     ["food_category_id", "food_category_name_en", "category_group", "mapping_tier",
      "member_foods_es", "production_data_limitation", "zone_confidence", "candidate_climate_zone"], True),
    ("Eurostat supply", ["Supply/eurostat_supply_import_export_1.csv"],
     ["product", "partner", "flow", "indicators", "TIME_PERIOD", "OBS_VALUE"], True),
    ("PRODUCTION_ANNUAL", ["Supply/PRODUCTION_ANNUAL.csv"],
     ["food_category_id", "year", "production_t", "production_eur", "price_eur_100kg"], True),
    ("Demand (unpivoted)", [f"{DEMAND_DIR}/FACT_DEMAND_MONTHLY_unpivoted.csv"],
     ["Food_ES", "date_id", "consumption_per_capita", "spending_per_capita"], True),
    ("Seasonal calendar", [f"{DEMAND_DIR}/spain_seasonal_calendar.csv"],
     ["Category", "Food_ES", "Food_EN", *MONTHS], True),
    ("SPEI", ["Drought/SPEI_all_zones.csv", "Agricultural/SPEI_all_zones.csv"],
     ["zone_id", "date_id", "spei"], True),
    ("IPC food (optional)", ["Macro/IPC_FOOD_MONTHLY.csv"], ["date_id", "ipc_food_index"], False),
]


def read_header(path: Path) -> list[str]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [c.strip() for c in next(csv.reader(fh), [])]


def spei_has_national(path: Path) -> bool:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return any(row.get("zone_id", "").strip() == "NATIONAL" for row in csv.DictReader(fh))


def near_misses(data_dir: Path, rel: str) -> list[str]:
    """Files anywhere under data_dir whose name starts with the expected stem (hint only)."""
    stem = Path(rel).stem.lower()
    hits = []
    for p in data_dir.rglob("*.csv"):
        if p.name.lower().startswith(stem) and p.relative_to(data_dir).as_posix() != rel:
            hits.append(p.relative_to(data_dir).as_posix())
    return sorted(hits)


def main() -> int:
    data_dir = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SCAI_DATA_BASE", "./data"))
    print(f"Checking inputs under: {data_dir.resolve()}\n")
    if not data_dir.is_dir():
        print(f"FAIL: data directory does not exist: {data_dir}")
        return 1

    rows, hints, failed = [], [], False
    for label, cands, cols, required in SPECS:
        path = next((data_dir / c for c in cands if (data_dir / c).is_file()), None)
        if path is None:
            status = "FAIL" if required else "SKIP"
            failed |= required
            rows.append((status, label, " | ".join(cands), "file missing"))
            for c in cands:
                for h in near_misses(data_dir, c):
                    hints.append(f"  {label}: expected '{c}', found similar file '{h}'")
            continue
        rel = path.relative_to(data_dir).as_posix()
        missing = [c for c in cols if c not in read_header(path)]
        detail = ("missing columns: " + ", ".join(missing)) if missing else "all columns present"
        if label == "SPEI" and not missing and not spei_has_national(path):
            missing, detail = ["NATIONAL"], "no zone_id == 'NATIONAL' row"
        status = "PASS" if not missing else ("FAIL" if required else "WARN")
        failed |= bool(missing) and required
        rows.append((status, label, rel, detail))

    w = [max(len(r[i]) for r in [("STATUS", "INPUT", "PATH", ""), *rows]) for i in range(3)]
    print(f"{'STATUS':<{w[0]}}  {'INPUT':<{w[1]}}  {'PATH':<{w[2]}}  DETAIL")
    for s, lab, p, d in rows:
        print(f"{s:<{w[0]}}  {lab:<{w[1]}}  {p:<{w[2]}}  {d}")
    if hints:
        print("\nHints (not used automatically; move/rename the file if it is the right one):")
        print("\n".join(hints))
    print("\nRESULT:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
