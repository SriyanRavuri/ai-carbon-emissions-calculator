# Comparison report — finetune-7b-24h

## At a glance

- **Lowest emissions option:** `aws:eu-north-1` — 2.5 kg CO2eq, $294
- **Highest emissions option:** `onprem:nl-legacy` — 30.0 kg CO2eq, $178
- **Spread across options:** 12.2× — choice of region/provider matters more than any other variable.
- **Cheapest option:** `onprem:nl-typical` — $178, 26.7 kg CO2eq

## Recommendation

For a workload of this profile, **`aws:eu-north-1`** offers the best balance of emissions (2.5 kg CO2eq) and cost ($294).

Things to validate before committing:

1. Data residency / regulatory constraints — region choice may be constrained.
2. Network egress costs to other regions where your data lives.
3. Whether the provider's reported carbon intensity is location-based or market-based
   (this calculator uses location-based grid intensity).

## Full results

| workload        | scenario_id       | provider   | region        | country   | hardware   |   gpus |   hours |   utilisation |   pue |   grid_intensity_g_per_kwh |   cfe_percent |   energy_kwh |   emissions_kg_co2 |   cost_usd |
|:----------------|:------------------|:-----------|:--------------|:----------|:-----------|-------:|--------:|--------------:|------:|---------------------------:|--------------:|-------------:|-------------------:|-----------:|
| finetune-7b-24h | aws:eu-north-1    | aws        | eu-north-1    | SE        | A100-80GB  |      4 |      24 |           0.7 |  1.15 |                         42 |            96 |        58.51 |               2.46 |     293.76 |
| finetune-7b-24h | gcp:europe-north1 | gcp        | europe-north1 | FI        | A100-80GB  |      4 |      24 |           0.7 |  1.1  |                         79 |            97 |        55.97 |               4.42 |     281.28 |
| finetune-7b-24h | aws:us-west-2     | aws        | us-west-2     | US-OR     | A100-80GB  |      4 |      24 |           0.7 |  1.15 |                        108 |            71 |        58.51 |               6.32 |     293.76 |
| finetune-7b-24h | aws:eu-west-1     | aws        | eu-west-1     | IE        | A100-80GB  |      4 |      24 |           0.7 |  1.15 |                        287 |            72 |        58.51 |              16.79 |     293.76 |
| finetune-7b-24h | azure:northeurope | azure      | northeurope   | IE        | A100-80GB  |      4 |      24 |           0.7 |  1.18 |                        287 |            72 |        60.04 |              17.23 |     326.4  |
| finetune-7b-24h | gcp:europe-west4  | gcp        | europe-west4  | NL        | A100-80GB  |      4 |      24 |           0.7 |  1.1  |                        328 |            82 |        55.97 |              18.36 |     281.28 |
| finetune-7b-24h | azure:westeurope  | azure      | westeurope    | NL        | A100-80GB  |      4 |      24 |           0.7 |  1.18 |                        328 |            68 |        60.04 |              19.69 |     326.4  |
| finetune-7b-24h | aws:us-east-1     | aws        | us-east-1     | US-VA     | A100-80GB  |      4 |      24 |           0.7 |  1.15 |                        369 |            42 |        58.51 |              21.59 |     293.76 |
| finetune-7b-24h | azure:eastus      | azure      | eastus        | US-VA     | A100-80GB  |      4 |      24 |           0.7 |  1.18 |                        369 |            52 |        60.04 |              22.15 |     326.4  |
| finetune-7b-24h | onprem:nl-modern  | onprem     | nl-modern     | NL        | A100-80GB  |      4 |      24 |           0.7 |  1.4  |                        328 |             0 |        71.23 |              23.36 |     177.6  |
| finetune-7b-24h | onprem:nl-typical | onprem     | nl-typical    | NL        | A100-80GB  |      4 |      24 |           0.7 |  1.6  |                        328 |             0 |        81.41 |              26.7  |     177.6  |
| finetune-7b-24h | gcp:us-central1   | gcp        | us-central1   | US-IA     | A100-80GB  |      4 |      24 |           0.7 |  1.1  |                        486 |            68 |        55.97 |              27.2  |     281.28 |
| finetune-7b-24h | onprem:nl-legacy  | onprem     | nl-legacy     | NL        | A100-80GB  |      4 |      24 |           0.7 |  1.8  |                        328 |             0 |        91.58 |              30.04 |     177.6  |

## Notes

- Figures are operational (Scope 2) only. Embodied/Scope 3 emissions are out of scope.
- Carbon intensity is annual average; hourly intensity can vary 5–10×.
- On-premise scenarios use the IEA country grid intensity and a configurable PUE band.
- See METHODOLOGY.md for full sourcing and a sensitivity analysis.