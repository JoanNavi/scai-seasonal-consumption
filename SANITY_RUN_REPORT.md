# Sanity run report

Date: 2026-12-03. Purpose: confirm that the two notebooks reproduce the dissertation results from `README.md` alone.

## Environment

| Item | Value |
|---|---|
| OS | Windows 11 Education (10.0.26300) |
| Shell used for the runs | Git Bash |
| Python | 3.13.1 (64-bit), in `.venv` |
| Packages (as installed and now pinned) | pandas 3.1.2, numpy 2.5.5, scipy 1.18.1, statsmodels 0.15.0, scikit-learn 1.9.1, matplotlib 3.11.2, jupyter 1.1.1, nbconvert 7.17.2, ipykernel 7.4.0 |
| Supporting packages | nbclient 0.11.0, nbformat 5.11.1, jupyter_client 8.10.0, jupyter_core 5.9.1, ipython 9.19.1, patsy 1.0.3, pyzmq 27.3.0 |
| Kernel | registered as `scai` ("Python (scai)"); the runs use the notebooks' own `python3` kernel with the venv activated |

## Result per step

| Step | Result | Notes |
|---|---|---|
| 1. Environment | PASS | `.venv` created, `requirements.txt` installed, kernel registered. Pins added (see changes). |
| 2. Input check | FAIL, then PASS | The first run failed: the files had been downloaded from Google Drive and placed flat in `data/`, four of them with browser suffixes (`DIM_FOOD_CATEGORY (8).csv`, `PRODUCTION_ANNUAL (4).csv`, `SPEI_all_zones (1).csv`, `eurostat_supply_import_export_1 (1).csv`). The author confirmed these are the intended files, and they were moved into the documented layout. All required files and columns are then present, including the `NATIONAL` SPEI zone. The optional `Macro/IPC_FOOD_MONTHLY.csv` is absent (skipped by design). |
| 3. Notebook 01 | FAIL, then PASS | The first run failed in the first data cell (`FileNotFoundError: 'data\\DIM_FOOD_CATEGORY.csv'`) for two reasons. (a) nbconvert starts the kernel in `notebooks/`, so `./data` pointed to `notebooks/data`; fixed by the path change in cell 2. (b) The venv was not activated, so the `python3` kernel ran the system Python; this is an environment issue, fixed by activating the venv as the README says. After the fixes it runs to completion. No assertion fired. |
| 4. Notebook 02 | PASS | Ran to completion with no errors and nothing on stderr. |
| 5. Output validation | PASS | `scripts/validate_outputs.py`: all structure checks pass; 11/11 dissertation targets match. |
| 6. Fresh-clone test | PASS | Repo copied without `outputs/`, `.venv/` and `data/`; `data/` linked back with a directory junction (Windows equivalent of a symlink). The README "Reproduce" block, run line by line (Git Bash activation variant), worked as written. The notebooks in `notebooks/` were unchanged afterwards. All 42 CSV tables and `EDA_summary.md` are byte-identical to the first run. |

## Runtime

| Notebook | Main run | Fresh-clone run |
|---|---|---|
| `01_data_parsing.ipynb` | 22 s | 24 s |
| `02_scai_eda_analysis.ipynb` | 43 s | 42 s |

The package install takes a few minutes and comes on top of this.

## Changes made

No analysis logic, threshold, transform or model specification was changed.

| # | File | Location | Before | After | Reason |
|---|---|---|---|---|---|
| 1 | `data/` (not tracked) | file layout | 6 CSVs flat in `data/`, 4 with download suffixes | Moved and renamed to the layout in `data/README.md`; contents untouched | Input check failed; the author confirmed the files are the intended ones |
| 2 | `notebooks/01_data_parsing.ipynb` | cell 2 (config) | `DATA_DIR = Path(os.environ.get("SCAI_DATA_BASE", "./data"))`<br>`OUTPUT_DIR = Path(os.environ.get("SCAI_OUTPUT_DIR", "./outputs"))` | `REPO_ROOT` = cwd if it contains `notebooks/`, else its parent; relative paths (defaults and env values) resolved from `REPO_ROOT`; absolute paths unchanged. 2 comment lines added. | nbconvert and Jupyter run the kernel in `notebooks/`, so the relative defaults pointed to a non-existent folder; the README commands failed as shipped |
| 3 | `notebooks/02_scai_eda_analysis.ipynb` | cell 2 (config) | `OUTPUT_DIR = Path(os.environ.get("SCAI_OUTPUT_DIR", "./outputs"))` | Same `REPO_ROOT` resolution as #2 | Same as #2 |
| 4 | `requirements.txt` | whole file | 8 unpinned names, no `ipykernel` | Pinned to the versions above; `ipykernel` added; tested Python version noted | Reproducibility |
| 5 | `README.md` | Reproduce | `--inplace` runs; POSIX-only activation | Windows activation variants; `check_inputs.py` before and `validate_outputs.py` after; executed copies to `outputs/_executed/` (originals not modified); `--ExecutePreprocessor.timeout=1800`; note that the venv must stay activated; tested Python version; path note now says relative values resolve from the repo root | Commands as shipped failed (path issue) and wrote outputs into the tracked notebooks |
| 6 | `README.md` | Repository layout | — | `scripts/` with the two check scripts listed | New files |
| 7 | `data/README.md` | intro sentence | — | Exact file names required; strip browser ` (1)` suffixes; run `check_inputs.py` | The problem met in step 2 |
| 8 | `scripts/check_inputs.py` | new | — | Checks files and required columns (headers only, stdlib only), the `NATIONAL` SPEI zone, optional IPC file; PASS/FAIL table; suggests near-miss file names; exit 1 on failure | Step 2 |
| 9 | `scripts/validate_outputs.py` | new | — | Structure checks (files, unique keys, no NaN keys, no inf, no fan-out, every figure/table the notebook saves) plus recomputed dissertation numbers; target mismatches are reported, never adjusted | Step 5 |

Outside the repository: `.venv/` (ignored by `.gitignore`) and a Jupyter kernelspec `scai` in the user's Jupyter data folder. Nothing was committed; the folder is not a git repository.

Update, 2026-12-03: the repository was later published, raw data included, at https://github.com/JoanNavi/scai-seasonal-consumption (first commit `b4e317b`). A fresh clone of the published repository passed the same checks: input check PASS, both notebooks ran, and 11/11 dissertation numbers match.

## Expected vs obtained

All values are recomputed from the CSVs in `outputs/` by `scripts/validate_outputs.py`.

| Check | Dissertation | Obtained | Difference |
|---|---|---|---|
| DIM_DATE months (2013-01 to 2023-12) | 132 | 132 | 0 |
| FACT_SUPPLY_MONTHLY rows | 5,148 | 5,148 | 0 |
| FACT_SUPPLY_MONTHLY categories | 39 | 39 | 0 |
| FACT_SUPPLY_MONTHLY duplicate (`food_category_id`, `date_id`) | 0 | 0 | 0 |
| FACT_DEMAND_MONTHLY rows | 6,864 | 6,864 | 0 |
| FACT_DEMAND_MONTHLY categories | 52 | 52 | 0 |
| ANALYSIS_ANNUAL rows | 572 | 572 | 0 |
| Category-years with a valid IDR (`trade_dependency_pct` finite) | 363 | 363 | 0 |
| Categories with pooled SCAI defined | 40 | 40 | 0 |
| Pooled SCAI median | ≈ 0.73 | 0.7344 | +0.0044 (rounds to 0.73) |
| Panel model M2 n | 236 | 236 | 0 |
| M2 `spei_min` p-value | ≈ 0.036 | 0.03604 | +0.00004 (rounds to 0.036) |

Integrity: no NaN in key columns and no ±inf in numeric columns of any Analysis table; no duplicate keys; `ANALYSIS_MONTHLY` rows = `FACT_DEMAND_MONTHLY` rows (no fan-out); `spei_drought_index` has no NaN; `scai_corr` stays within [-1, 1]. The notebook's own fan-out and integrity assertions all held.

Outputs in `outputs/EDA_outputs/`:

- `EDA_summary.md`
- figures (19): 03_missing_distributions, 04_scai_distribution, 06_1_seasonal_heatmaps, 06_2_profile_examples, 06_3_timeseries_overview, 06_4_anomaly_share, 06_5a_imports_fill_the_gap, 06_5b_scai_stability_by_year, 06_5c_idr_vs_scai_headline, 06_5d_filomena_case_study, 07_drivers_vs_scai, 08_3_clusters_pca, 08_3_heatmaps_and_clusters, 08_3a_cluster_3d_and_season, 08_3c_cluster_peak_months, 08_3c_scai_vs_driver_trends, 08_3d_scai_trend_by_family, 08_4b_drought_mechanism_by_group, 08_4c_category_driver_ranking
- tables (33): 02_column_info, 02_monthly_summary, 03_coverage_by_category, 03_missing_strategy, 05_distribution_summary_annual, 05_distribution_summary_monthly, 06_4_anomaly_list, 06_4_event_windows, 06_4_share_flagged_by_month, 07_bivariate_associations, 07_ttests_scai_bins, 08_1_r2_ranking, 08_2_pc_vs_scai, 08_2_pca_loadings, 08_2_pca_variance, 08_3_category_clusters, 08_3_cluster_profiles, 08_3a_cluster_by_season, 08_3a_scai_by_cluster_secondary, 08_3c_cluster_composition, 08_3c_drivers_by_year, 08_3c_scai_by_cluster_year, 08_3c_scai_pooled_by_year, 08_3d_excluded_incomplete_coverage, 08_3d_scai_trend_all, 08_3d_scai_trend_fruit, 08_3d_scai_trend_vegetable, 08_4_regression_results, 08_4b_drought_by_cluster, 08_4b_drought_by_zone_id, 08_4c_drought_by_category, 08_4c_output_decline_by_category, 08_5_robustness

## Open issues

1. **Tested on one setup only.** Windows 11, Python 3.13.1, Git Bash. The PowerShell activation line and macOS/Linux (`.venv/bin/activate`) were not run end to end, and neither was any other Python version.
2. **Pins are the versions installed on the test date,** not necessarily the versions used to produce the dissertation (those were not recorded). The results match, so this is not an issue for the reported numbers.
3. **Optional food CPI file absent.** `Macro/IPC_FOOD_MONTHLY.csv` was not supplied, so `household_unit_price_real_eur_kg` is not produced. None of the validated numbers depend on it.
4. **Opening the notebooks in VS Code.** The editor's selected interpreter is the system Python. To run the notebooks interactively, select the `.venv` interpreter or the `Python (scai)` kernel.
5. **Gap in the validator's name scan.** `validate_outputs.py` finds expected outputs by scanning the notebook for `save_fig`/`save_table` calls on one line. `08_3_category_clusters` is saved by a multi-line call and is not in the expected list, although it is produced.

**Verdict: Reproducible after the changes above.**
