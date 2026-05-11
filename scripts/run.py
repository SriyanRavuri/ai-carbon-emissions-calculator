"""End-to-end run script: estimates a fine-tuning workload across all
configured scenarios and writes outputs/ artifacts.

Run from the project root:

    python scripts/run.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from carbon_calc.calculator import Workload, compare, sensitivity  # noqa: E402
from carbon_calc.reporting import (  # noqa: E402
    chart_cost_vs_emissions,
    chart_emissions_by_option,
    write_comparison_csv,
    write_stakeholder_report,
)

OUTPUTS = ROOT / "outputs"


def main() -> None:
    workload = Workload(
        name="finetune-7b-24h",
        hardware="A100-80GB",
        gpus=4,
        hours=24,
        utilisation=0.7,
    )

    df = compare(workload)
    write_comparison_csv(df, OUTPUTS / "comparison.csv")
    chart_emissions_by_option(df, OUTPUTS / "emissions_by_option.png")
    chart_cost_vs_emissions(df, OUTPUTS / "cost_vs_emissions.png")
    write_stakeholder_report(df, workload.name, OUTPUTS / "report.md")

    # Sensitivity sweep on utilisation for the recommended scenario.
    sens = sensitivity(workload, "aws:eu-north-1", "utilisation", [0.3, 0.5, 0.7, 0.9, 1.0])
    write_comparison_csv(sens, OUTPUTS / "sensitivity_utilisation.csv")

    print(f"Wrote {len(df)} scenarios to {OUTPUTS}")
    print(df[["scenario_id", "energy_kwh", "emissions_kg_co2", "cost_usd"]].to_string(index=False))


if __name__ == "__main__":
    main()
