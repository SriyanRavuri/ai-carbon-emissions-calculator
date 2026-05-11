"""Core energy / emissions / cost calculator for AI workloads.

The calculation flow follows the methodology in METHODOLOGY.md:

    energy_kwh   = (gpu_count * gpu_tdp_w * utilisation + host_overhead_w) * hours * pue / 1000
    emissions_kg = energy_kwh * carbon_intensity_g_per_kwh / 1000
    cost_usd     = hours * gpu_count * hourly_rate_usd_per_gpu

All inputs come from data/*.csv so the methodology is auditable and the data
sources are documented per row.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@dataclass
class Workload:
    """A configured AI workload to estimate.

    Attributes:
        name: human-readable label used in reports.
        hardware: key into hardware_profiles.csv (e.g. "A100-80GB").
        gpus: number of accelerators in the job.
        hours: wall-clock duration.
        utilisation: average GPU utilisation 0-1. Default 0.7 — published carbon
            studies often assume 1.0 which over-estimates real-world workloads.
    """

    name: str
    hardware: str
    gpus: int
    hours: float
    utilisation: float = 0.7


def _load_regions() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "carbon_intensity.csv")


def _load_hardware() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "hardware_profiles.csv")


def estimate(workload: Workload, scenario_id: str) -> dict:
    """Estimate energy, emissions, and cost for a single workload+scenario."""
    regions = _load_regions().set_index("scenario_id")
    hardware = _load_hardware().set_index("hardware")

    if scenario_id not in regions.index:
        raise ValueError(f"Unknown scenario_id: {scenario_id}")
    if workload.hardware not in hardware.index:
        raise ValueError(f"Unknown hardware: {workload.hardware}")

    region = regions.loc[scenario_id]
    hw = hardware.loc[workload.hardware]

    # Power draw of all accelerators + host overhead per accelerator.
    accelerator_w = workload.gpus * hw["gpu_tdp_w"] * workload.utilisation
    host_w = workload.gpus * hw["host_overhead_w_per_gpu"]
    total_it_w = accelerator_w + host_w

    # Apply PUE, convert W·h → kWh.
    energy_kwh = total_it_w * workload.hours * region["pue"] / 1000.0

    # Apply grid carbon intensity.
    emissions_kg = energy_kwh * region["grid_intensity_g_per_kwh"] / 1000.0

    # Cost is illustrative — list-price hourly per GPU.
    cost_usd = workload.hours * workload.gpus * region["hourly_rate_usd_per_gpu"]

    return {
        "workload": workload.name,
        "scenario_id": scenario_id,
        "provider": region["provider"],
        "region": region["region"],
        "country": region["country"],
        "hardware": workload.hardware,
        "gpus": workload.gpus,
        "hours": workload.hours,
        "utilisation": workload.utilisation,
        "pue": region["pue"],
        "grid_intensity_g_per_kwh": region["grid_intensity_g_per_kwh"],
        "cfe_percent": region["cfe_percent"],
        "energy_kwh": round(energy_kwh, 2),
        "emissions_kg_co2": round(emissions_kg, 2),
        "cost_usd": round(cost_usd, 2),
    }


def compare(workload: Workload, scenarios: Iterable[str] | None = None) -> pd.DataFrame:
    """Compare a workload across multiple deployment scenarios.

    If `scenarios` is None, all scenarios in carbon_intensity.csv are used.
    """
    regions = _load_regions()
    if scenarios is None:
        scenarios = regions["scenario_id"].tolist()

    rows = [estimate(workload, s) for s in scenarios]
    df = pd.DataFrame(rows)
    return df.sort_values("emissions_kg_co2").reset_index(drop=True)


def sensitivity(workload: Workload, scenario_id: str, variable: str, values: Iterable[float]) -> pd.DataFrame:
    """Run a one-at-a-time sensitivity sweep on a single variable.

    Supported variables: 'utilisation', 'hours', 'gpus'.
    """
    rows = []
    for v in values:
        kwargs = {"name": workload.name, "hardware": workload.hardware,
                  "gpus": workload.gpus, "hours": workload.hours,
                  "utilisation": workload.utilisation}
        if variable not in kwargs:
            raise ValueError(f"Cannot sweep variable: {variable}")
        kwargs[variable] = v
        wl = Workload(**kwargs)
        result = estimate(wl, scenario_id)
        result["swept_variable"] = variable
        result["swept_value"] = v
        rows.append(result)
    return pd.DataFrame(rows)
