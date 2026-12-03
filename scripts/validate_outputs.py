"""Validate the tables and figures written by the two notebooks.

Usage:
    python scripts/validate_outputs.py [OUTPUT_DIR]

OUTPUT_DIR defaults to $SCAI_OUTPUT_DIR, or ./outputs. Reads OUTPUT_DIR/Analysis and
OUTPUT_DIR/EDA_outputs. Nothing is modified.

Two kinds of check:
  STRUCTURE  integrity of the outputs (files exist, unique keys, no fan-out, no NaN/inf in key
             columns, every figure/table the notebook saves is present). Any FAIL -> exit code 1.
  TARGET     numbers quoted in the dissertation, recomputed from the CSVs. A DIFF is reported as a
             finding; it does not change the exit code and nothing is adjusted to match.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]

# Values quoted in the dissertation. Tolerance: integers exact; "about" values at the quoted precision.
TARGETS = [
    # (label, key, target, decimals or None for exact)
    ("DIM_DATE months (2013-01..2023-12)", "dim_date_rows", 132, None),
    ("FACT_SUPPLY_MONTHLY rows", "supply_rows", 5148, None),
    ("FACT_SUPPLY_MONTHLY categories", "supply_cats", 39, None),
    ("FACT_DEMAND_MONTHLY rows", "demand_rows", 6864, None),
    ("FACT_DEMAND_MONTHLY categories", "demand_cats", 52, None),
    ("ANALYSIS_ANNUAL rows", "annual_rows", 572, None),
    ("Category-years with valid IDR (trade_dependency_pct finite)", "annual_valid_idr", 363, None),
    ("Categories with pooled SCAI defined", "pooled_scai_n", 40, None),
    ("Pooled SCAI median (about 0.73)", "pooled_scai_median", 0.73, 2),
    ("Panel model M2 n", "m2_n", 236, None),
    ("M2 spei_min p-value (about 0.036)", "m2_spei_min_p", 0.036, 3),
]

results: list[tuple[str, str, str]] = []  # (status, check, detail)


def check(ok: bool, name: str, detail: str = "") -> bool:
    results.append(("PASS" if ok else "FAIL", name, detail))
    return ok


def load(path: Path) -> pd.DataFrame | None:
    if not check(path.is_file(), f"exists: {path.relative_to(path.parents[1]).as_posix()}"):
        return None
    return pd.read_csv(path)


def keys_ok(df: pd.DataFrame, name: str, keys: list[str]) -> None:
    missing = [k for k in keys if k not in df.columns]
    if not check(not missing, f"{name}: key columns present {keys}", f"missing {missing}" if missing else ""):
        return
    nan = int(df[keys].isna().any(axis=1).sum())
    check(nan == 0, f"{name}: no NaN in key columns", f"{nan} rows with NaN keys" if nan else "")
    dup = int(df.duplicated(keys).sum())
    check(dup == 0, f"{name}: no duplicate {tuple(keys)}", f"{dup} duplicates" if dup else "")


def no_inf(df: pd.DataFrame, name: str) -> None:
    num = df.select_dtypes(include=[np.number])
    bad = {c: int(np.isinf(num[c]).sum()) for c in num.columns if np.isinf(num[c]).any()}
    check(not bad, f"{name}: no +/-inf in numeric columns", str(bad) if bad else "")


def saved_names(nb_path: Path, func: str) -> tuple[set[str], set[str]]:
    """Literal names and f-string prefixes passed to save_fig/save_table in the notebook source."""
    src = "\n".join("".join(c["source"]) for c in json.loads(nb_path.read_text(encoding="utf-8"))["cells"]
                    if c["cell_type"] == "code")
    # Output names in this notebook all start with a two-digit section number (e.g. "08_4_regression_results").
    literal = set(re.findall(rf'{func}\([^;\n]*?"(\d{{2}}_[^"{{}}]+)"', src))
    prefixes = set(re.findall(rf'{func}\([^;\n]*?f"(\d{{2}}_[^"{{]+)\{{', src))
    return literal, prefixes


def main() -> int:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("SCAI_OUTPUT_DIR", "./outputs"))
    ana, eda = out / "Analysis", out / "EDA_outputs"
    print(f"Validating outputs under: {out.resolve()}\n")
    got: dict[str, float] = {}

    # ---- Analysis tables (notebook 01) ----
    dim_date = load(ana / "DIM_DATE.csv")
    if dim_date is not None:
        keys_ok(dim_date, "DIM_DATE", ["date_id"])
        got["dim_date_rows"] = len(dim_date)
        ids = dim_date["date_id"].astype(int)
        check(ids.min() == 201301 and ids.max() == 202312, "DIM_DATE: spans 201301..202312",
              f"{ids.min()}..{ids.max()}")

    supply = load(ana / "FACT_SUPPLY_MONTHLY.csv")
    if supply is not None:
        keys_ok(supply, "FACT_SUPPLY_MONTHLY", ["food_category_id", "date_id"])
        no_inf(supply, "FACT_SUPPLY_MONTHLY")
        n_spei_nan = int(supply["spei_drought_index"].isna().sum())
        check(n_spei_nan == 0, "FACT_SUPPLY_MONTHLY: spei_drought_index has no NaN", f"{n_spei_nan} NaN")
        got["supply_rows"], got["supply_cats"] = len(supply), supply["food_category_id"].nunique()

    demand = load(ana / "FACT_DEMAND_MONTHLY.csv")
    if demand is not None:
        keys_ok(demand, "FACT_DEMAND_MONTHLY", ["food_category_id", "date_id"])
        no_inf(demand, "FACT_DEMAND_MONTHLY")
        got["demand_rows"], got["demand_cats"] = len(demand), demand["food_category_id"].nunique()

    monthly = load(ana / "ANALYSIS_MONTHLY.csv")
    if monthly is not None:
        keys_ok(monthly, "ANALYSIS_MONTHLY", ["food_category_id", "date_id"])
        no_inf(monthly, "ANALYSIS_MONTHLY")
        if demand is not None:
            check(len(monthly) == len(demand), "ANALYSIS_MONTHLY: no fan-out (rows == FACT_DEMAND_MONTHLY rows)",
                  f"{len(monthly)} vs {len(demand)}")

    for name, keys in [("ANALYSIS_CALENDAR_MONTH", ["food_category_id", "month_num"]),
                       ("ANALYSIS_INTRA_YEAR_STDDEV", ["food_category_id", "year"]),
                       ("VARIABLE_TREATMENT_REGISTER", [])]:
        df = load(ana / f"{name}.csv")
        if df is not None and keys:
            keys_ok(df, name, keys)

    annual = load(ana / "ANALYSIS_ANNUAL.csv")
    if annual is not None:
        keys_ok(annual, "ANALYSIS_ANNUAL", ["food_category_id", "year"])
        no_inf(annual, "ANALYSIS_ANNUAL")
        got["annual_rows"] = len(annual)
        idr = pd.to_numeric(annual["trade_dependency_pct"], errors="coerce")
        got["annual_valid_idr"] = int(np.isfinite(idr).sum())
        sc = annual["scai_corr"].dropna()
        check(sc.between(-1, 1).all(), "ANALYSIS_ANNUAL: scai_corr within [-1, 1]")

    category = load(ana / "ANALYSIS_CATEGORY.csv")
    if category is not None:
        keys_ok(category, "ANALYSIS_CATEGORY", ["food_category_id"])
        no_inf(category, "ANALYSIS_CATEGORY")
        pooled = category["scai_corr_pooled"].dropna()
        got["pooled_scai_n"], got["pooled_scai_median"] = len(pooled), float(pooled.median())

    # ---- EDA outputs (notebook 02) ----
    reg = load(eda / "tables" / "08_4_regression_results.csv")
    if reg is not None:
        m2 = reg[reg["model"].str.startswith("M2  ")]
        if check(len(m2) > 0, "regression results: main model M2 present"):
            got["m2_n"] = int(m2["n"].max())
            row = m2[m2["driver"] == "spei_min"]
            if check(len(row) == 1, "regression results: M2 has a spei_min row"):
                got["m2_spei_min_p"] = float(row["p"].iloc[0])
    check((eda / "EDA_summary.md").is_file(), "exists: EDA_outputs/EDA_summary.md")

    nb02 = REPO / "notebooks" / "02_scai_eda_analysis.ipynb"
    produced: dict[str, list[str]] = {}
    for func, sub, ext in [("save_fig", "figures", ".png"), ("save_table", "tables", ".csv")]:
        literal, prefixes = saved_names(nb02, func)
        have = {p.stem for p in (eda / sub).glob(f"*{ext}")}
        produced[sub] = sorted(have)
        miss = sorted(literal - have)
        miss += [p + "*" for p in sorted(prefixes) if not any(h.startswith(p) for h in have)]
        check(not miss, f"EDA_outputs/{sub}: all {len(literal)} named + {len(prefixes)} templated outputs present",
              f"missing: {miss}" if miss else f"{len(have)} files")

    # ---- Report ----
    w = max(len(r[1]) for r in results)
    print("STRUCTURE CHECKS")
    for s, n, d in results:
        print(f"  {s:<4}  {n:<{w}}  {d}")

    print("\nTARGETS (dissertation value vs value recomputed from outputs)")
    print(f"  {'STATUS':<6}  {'CHECK':<62}  {'TARGET':>8}  {'OBTAINED':>10}  {'DIFF':>9}")
    n_diff = 0
    for label, key, target, dec in TARGETS:
        if key not in got:
            print(f"  {'N/A':<6}  {label:<62}  {target:>8}  {'missing':>10}  {'':>9}")
            n_diff += 1
            continue
        v = got[key]
        match = (round(v, dec) == target) if dec is not None else (v == target)
        n_diff += not match
        obt = f"{v:.{dec + 2}f}" if dec is not None else f"{int(v)}"
        diff = f"{v - target:+.{dec + 2}f}" if dec is not None else f"{int(v - target):+d}"
        print(f"  {'MATCH' if match else 'DIFF':<6}  {label:<62}  {target:>8}  {obt:>10}  {diff:>9}")

    for sub, names in produced.items():
        print(f"\nEDA_outputs/{sub} ({len(names)}): " + ", ".join(names))

    n_fail = sum(r[0] == "FAIL" for r in results)
    print(f"\nRESULT: structure {'PASS' if n_fail == 0 else f'FAIL ({n_fail})'}; "
          f"targets {len(TARGETS) - n_diff}/{len(TARGETS)} match")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
