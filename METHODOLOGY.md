# Methodology — AI Carbon Emissions Calculator

This document describes how the calculator estimates operational CO2 emissions for AI workloads, what data sources it uses, and how sensitive the results are to the most important assumptions.

## 1. Calculation flow

```
energy_kwh        = (gpu_count × gpu_tdp_w × utilisation + host_overhead_w) × hours × pue / 1000
emissions_kg_co2  = energy_kwh × carbon_intensity_g_per_kwh / 1000
cost_usd          = hours × hourly_rate_usd
```

All figures are operational (Scope 2). Embodied emissions from hardware manufacture and Scope 3 logistics are out of scope and would need to be added separately for a full lifecycle view.

## 2. Inputs

### 2.1 Hardware power profiles (`data/hardware_profiles.csv`)

Manufacturer-published TDP for the primary accelerator, plus a fixed `host_overhead_w` accounting for CPU, RAM, NICs, and storage on the host. Where multiple SKUs exist (e.g. A100-40GB vs A100-80GB), each is a separate row.

| Field | Source |
|-------|--------|
| `gpu_tdp_w` | NVIDIA / AMD datasheets |
| `host_overhead_w` | Estimated 200–400 W per accelerator based on common 4-/8-GPU server platforms (e.g. DGX, HGX) |
| `utilisation` | Default 0.7; many published carbon studies assume 1.0 which over-estimates |

### 2.2 Regional carbon intensity (`data/carbon_intensity.csv`)

Annual average grid carbon intensity in gCO2eq/kWh per region. Priority order:

1. **Cloud-provider published figures** when the provider reports per-region intensity (e.g. Google's Carbon Free Energy %, Azure's regional emissions).
2. **Country / sub-region grid averages** from Ember's open electricity data and the IEA's Electricity Information dataset for regions not separately reported.
3. **Documented fallback** for regions with no published data, flagged in the dataset with `source = estimate`.

Annual averages are used rather than hourly/marginal intensity. Hourly intensity can vary 5–10× during the day; for production decisions where workloads can be time-shifted this matters significantly, but for the comparative methodology here annual averages give defensible apples-to-apples numbers.

### 2.3 PUE (Power Usage Effectiveness)

PUE is the ratio of total facility energy to IT energy. Cooling, lighting, and power distribution losses all sit in PUE.

| Scenario | PUE used | Source |
|----------|----------|--------|
| Hyperscale cloud | 1.10–1.15 | AWS, Azure, GCP published global averages |
| On-prem, modern (post-2018) | 1.4 | Uptime Institute median for new builds |
| On-prem, typical | 1.6 | Uptime Institute industry average |
| On-prem, legacy | 1.8 | Uptime Institute upper quartile |

For on-premise scenarios where measured PUE is not available, the calculator runs all three PUE assumptions and reports the band, not a point estimate.

### 2.4 Cost

Cloud hourly rates are list prices for on-demand instances at the time of writing. On-premise hourly cost is amortised TCO from a configurable purchase price + 5-year lifetime + maintenance %. The cost number is illustrative; the emissions number is the focus.

## 3. Cloud vs on-premise: where the comparison breaks down

A naïve comparison favours cloud almost universally because of low hyperscale PUE. Three things to keep in mind:

1. **Utilisation.** A dedicated on-prem GPU running 70%+ of the year often matches cloud cost-per-GPU-hour. A poorly utilised on-prem cluster does not.
2. **Carbon-free energy mix.** A region's grid intensity does not capture whether the cloud provider has matched 100% of consumption with renewables on an annual basis. The calculator reports the grid number; provider-level CFE % is shown alongside in the report for context.
3. **Marginal vs average.** Adding load to a saturated grid pulls in the marginal generator, which in many regions is gas. Annual-average intensity under-counts this. Out of scope here, flagged as a limitation.

## 4. Sensitivity

Across the bundled scenario (4× A100, 24h fine-tune), holding everything else constant:

| Variable | Range tested | Δ in emissions |
|----------|--------------|----------------|
| Region (eu-west-3 → us-west-1) | 24 → 268 gCO2/kWh | ~11× |
| PUE (1.10 → 1.80) | hyperscale → legacy on-prem | ~1.6× |
| Utilisation (0.5 → 1.0) | half-loaded → fully loaded | 2× |
| Hardware (A100 → H100) | 400W → 700W | ~1.75× per accelerator |

**Region dominates.** A 10× swing across regions overwhelms every other variable. This is the single most actionable finding for siting decisions.

## 5. Validation

The calculator's output for the bundled scenario has been spot-checked against:

- CodeCarbon's tracker output for an equivalent compute profile (within 5%).
- AWS's Customer Carbon Footprint Tool figures for a comparable EC2 hour count in `us-east-1` (within 10%; AWS uses location-based and market-based methods which differ from this tool's location-based-only approach).

Where the numbers diverge, the divergence is documented in the comparison report.

## 6. What's deliberately not modelled

- Embodied emissions of the hardware (Scope 3 upstream).
- Network transit emissions.
- Storage emissions (negligible for compute-bound AI workloads, non-negligible for inference at scale).
- Water usage — increasingly relevant for sustainability reporting but a separate metric.

These are flagged so that users extending the framework know where to start.
