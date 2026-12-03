# SCAI: Seasonal Consumption Alignment Index (Spain)

Code for the MSc Data Science dissertation *Seasonality and Consumer Demand in Open Food Markets: A Quantitative Analysis of Fresh Produce Consumption in Spain and its Main Drivers* (Edinburgh Napier University). Two notebooks build the analysis tables and run the exploratory, clustering and panel-regression analysis.

## Repository layout

```
notebooks/
  01_data_parsing.ipynb        raw files -> DIM / FACT / ANALYSIS_* tables
  02_scai_eda_analysis.ipynb   EDA, clustering, panel regression, robustness
data/                          raw inputs, included (see data/README.md)
outputs/                       generated tables and figures (created by the notebooks, not tracked)
scripts/
  check_inputs.py              checks raw files and columns before running
  validate_outputs.py          checks generated tables against the dissertation values
docs/                          data model schema
requirements.txt
```

## Reproduce

Tested with Python 3.13.1. Run from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows Git Bash: source .venv/Scripts/activate ; PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/check_inputs.py
jupyter nbconvert --to notebook --execute notebooks/01_data_parsing.ipynb --output-dir outputs/_executed --ExecutePreprocessor.timeout=1800
jupyter nbconvert --to notebook --execute notebooks/02_scai_eda_analysis.ipynb --output-dir outputs/_executed --ExecutePreprocessor.timeout=1800
python scripts/validate_outputs.py
```

Keep the virtual environment activated: the notebook kernel starts the `python` found on `PATH`, so without activation it runs on the system Python and its packages.

`check_inputs.py` lists any missing input file or column and stops before the notebooks run. Executed copies of the notebooks are written to `outputs/_executed/`; the notebooks in `notebooks/` are left unchanged. `validate_outputs.py` checks the integrity of the generated tables (unique keys, no fan-out, no NaN/inf in key columns, every figure and table present) and prints the headline numbers next to the values reported in the dissertation.

Run the notebooks in order: notebook 02 reads the tables written by notebook 01 to `outputs/Analysis/`.

Paths can be changed with environment variables: `SCAI_DATA_BASE` (default `data`) and `SCAI_OUTPUT_DIR` (default `outputs`). Relative values are resolved from the repository root, whether the notebooks run from the root or from `notebooks/`.

## Notebook to dissertation mapping

| Notebook | Dissertation |
|---|---|
| 01 data parsing | Section 3 (data and SCAI construction), Section 4.1 (analysis datasets) |
| 02 EDA, clustering | Section 4 (RQ1) |
| 02 panel regression, robustness | Section 4 (RQ2, RQ3) |

## Data availability

All raw inputs needed to reproduce the results are included in `data/`. They come from public sources (Eurostat COMEXT, MAPA Anuario de Estadística, MAPA household consumption panel, CSIC SPEIbase) plus a seasonal availability calendar and a food category crosswalk (`DIM_FOOD_CATEGORY.csv`) compiled for this project. `data/README.md` lists each file and its source.

`FACT_DEMAND_MONTHLY_unpivoted.csv` is provided already reshaped to long format (one row per food and month). The Excel-to-long reshaping of the original MAPA tables is not part of the notebooks.

## Data licence and sources

The third-party data keep the licences of their original providers and are redistributed here for academic reproducibility only: Eurostat data may be reused with acknowledgement of Eurostat as the source; MAPA data are reused under the MAPA legal notice (Ley 37/2007, source credited); the SPEIbase extract is made available under the Open Database License (ODbL 1.0), as SPEIbase requires. Details per file are in `data/README.md`. The code and the author-compiled files (`spain_seasonal_calendar.csv`, `DIM_FOOD_CATEGORY.csv`) are under the MIT licence (`LICENSE`).

## Citation

Navarro Solanes, J. M. (2026). *Seasonality and Consumer Demand in Open Food Markets: A Quantitative Analysis of Fresh Produce Consumption in Spain and its Main Drivers*. MSc dissertation, Edinburgh Napier University.
