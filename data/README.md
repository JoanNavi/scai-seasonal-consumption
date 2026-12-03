# Raw data

All raw inputs needed to reproduce the results are included in this repository, in the layout below. `notebooks/01_data_parsing.ipynb` reads them from these relative paths and exact file names. Run `python scripts/check_inputs.py` to confirm the layout.

```
data/
  DIM_FOOD_CATEGORY.csv                      curated category crosswalk and tiering
  Supply/
    eurostat_supply_import_export_1.csv      Eurostat COMEXT trade
    PRODUCTION_ANNUAL.csv                    MAPA Anuario production volume, value, farm-gate price
  Consumer Demand/Aggregated Demand/aggregated totals, no demography segment/
    FACT_DEMAND_MONTHLY_unpivoted.csv        monthly household purchases per food
    spain_seasonal_calendar.csv              seasonal availability calendar (High / Low / blank)
  Drought/
    SPEI_all_zones.csv                       CSIC SPEIbase drought index
  Macro/
    IPC_FOOD_MONTHLY.csv                     optional food CPI index; not included, skipped if absent
```

## Files and sources

| File | Content | Source |
|---|---|---|
| `Supply/eurostat_supply_import_export_1.csv` | Spain's monthly imports and exports of fresh fruit and vegetables (quantity in 100 kg and value in EUR), intra- and extra-EU27 partners, 2013–2023 | Eurostat, international trade in goods (COMEXT), dataset DS-045409 |
| `Supply/PRODUCTION_ANNUAL.csv` | Annual national production (t), production value (EUR) and farm-gate price (EUR/100 kg) per food category | Ministerio de Agricultura, Pesca y Alimentación (MAPA), Anuario de Estadística |
| `Consumer Demand/.../FACT_DEMAND_MONTHLY_unpivoted.csv` | Monthly household consumption and spending per capita per food, national totals with no demographic segmentation | MAPA, Panel de Consumo Alimentario en Hogares (household consumption panel) |
| `Consumer Demand/.../spain_seasonal_calendar.csv` | Month-by-month seasonal availability (High / Low) per food | Compiled by the author for this project |
| `DIM_FOOD_CATEGORY.csv` | Food category crosswalk (Spanish panel names, Eurostat products, MAPA series), mapping tier, data limitations and assigned climate zone | Compiled by the author for this project |
| `Drought/SPEI_all_zones.csv` | Monthly SPEI drought index for the national average and the production zones used in the analysis | CSIC, SPEIbase (Global SPEI database) |

`FACT_DEMAND_MONTHLY_unpivoted.csv` is provided already reshaped to long format (one row per food and month). The Excel-to-long reshaping of the original MAPA tables is not part of the notebooks. The file also ends with a few explanatory "Notes:" rows (blank `Food_ES`), which notebook 01 drops.

## Licences

The third-party data keep the licences of their original providers and are redistributed here for academic reproducibility only.

- **Eurostat:** reuse is authorised provided Eurostat is acknowledged as the source (Commission Decision 2011/833/EU; Eurostat copyright notice). Source: Eurostat, DS-045409.
- **MAPA:** the MAPA website legal notice allows reuse of its content, with the source credited, under Ley 37/2007 on the reuse of public-sector information. Source: Ministerio de Agricultura, Pesca y Alimentación. TODO: confirm that the Anuario de Estadística and household panel pages carry no notice more restrictive than the general MAPA legal notice.
- **CSIC SPEIbase:** released under the Open Database License (ODbL 1.0), with individual contents under the Database Contents License. `SPEI_all_zones.csv` is an extract of SPEIbase and is therefore made available under the ODbL 1.0. Source: Beguería, S., Vicente-Serrano, S. M. et al., SPEIbase, CSIC.
- **Author-compiled files** (`spain_seasonal_calendar.csv`, `DIM_FOOD_CATEGORY.csv`): MIT licence, like the code of this repository (see `LICENSE`).

Notebook 01 writes its outputs to `outputs/Analysis/`; notebook 02 reads them from there and writes figures and tables to `outputs/EDA_outputs/`.
