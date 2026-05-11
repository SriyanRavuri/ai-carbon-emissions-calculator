"""Report writers — CSV, charts, and stakeholder-facing markdown summary."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def write_comparison_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def chart_emissions_by_option(df: pd.DataFrame, path: Path) -> None:
    """Horizontal bar chart of emissions per scenario, sorted ascending."""
    df_sorted = df.sort_values("emissions_kg_co2")
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#2ca02c" if p != "onprem" else "#ff7f0e" for p in df_sorted["provider"]]
    ax.barh(df_sorted["scenario_id"], df_sorted["emissions_kg_co2"], color=colors)
    ax.set_xlabel("Estimated emissions (kg CO2eq)")
    ax.set_title("AI workload emissions by deployment option")
    ax.invert_yaxis()
    for i, v in enumerate(df_sorted["emissions_kg_co2"]):
        ax.text(v, i, f"  {v:.1f}", va="center", fontsize=9)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def chart_cost_vs_emissions(df: pd.DataFrame, path: Path) -> None:
    """Scatter of cost vs emissions; lower-left is best."""
    fig, ax = plt.subplots(figsize=(9, 6))
    for provider, sub in df.groupby("provider"):
        ax.scatter(sub["cost_usd"], sub["emissions_kg_co2"], label=provider, s=80)
        for _, row in sub.iterrows():
            ax.annotate(row["scenario_id"].split(":")[1],
                        (row["cost_usd"], row["emissions_kg_co2"]),
                        xytext=(5, 5), textcoords="offset points", fontsize=8)
    ax.set_xlabel("Cost (USD, list-price)")
    ax.set_ylabel("Emissions (kg CO2eq)")
    ax.set_title("Cost vs emissions trade-off")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def write_stakeholder_report(df: pd.DataFrame, workload_name: str, path: Path) -> None:
    """Markdown report a non-technical stakeholder can read in 60 seconds."""
    best = df.iloc[0]
    worst = df.iloc[-1]
    best_cost = df.sort_values("cost_usd").iloc[0]
    cheapest_per_co2 = df.copy()
    cheapest_per_co2["score"] = cheapest_per_co2["emissions_kg_co2"] + cheapest_per_co2["cost_usd"] / 10
    recommended = cheapest_per_co2.sort_values("score").iloc[0]

    spread = worst["emissions_kg_co2"] / best["emissions_kg_co2"]

    lines = [
        f"# Comparison report — {workload_name}",
        "",
        "## At a glance",
        "",
        f"- **Lowest emissions option:** `{best['scenario_id']}` — {best['emissions_kg_co2']:.1f} kg CO2eq, ${best['cost_usd']:.0f}",
        f"- **Highest emissions option:** `{worst['scenario_id']}` — {worst['emissions_kg_co2']:.1f} kg CO2eq, ${worst['cost_usd']:.0f}",
        f"- **Spread across options:** {spread:.1f}× — choice of region/provider matters more than any other variable.",
        f"- **Cheapest option:** `{best_cost['scenario_id']}` — ${best_cost['cost_usd']:.0f}, {best_cost['emissions_kg_co2']:.1f} kg CO2eq",
        "",
        "## Recommendation",
        "",
        f"For a workload of this profile, **`{recommended['scenario_id']}`** offers the best balance "
        f"of emissions ({recommended['emissions_kg_co2']:.1f} kg CO2eq) and cost (${recommended['cost_usd']:.0f}).",
        "",
        "Things to validate before committing:",
        "",
        "1. Data residency / regulatory constraints — region choice may be constrained.",
        "2. Network egress costs to other regions where your data lives.",
        "3. Whether the provider's reported carbon intensity is location-based or market-based",
        "   (this calculator uses location-based grid intensity).",
        "",
        "## Full results",
        "",
        df.to_markdown(index=False),
        "",
        "## Notes",
        "",
        "- Figures are operational (Scope 2) only. Embodied/Scope 3 emissions are out of scope.",
        "- Carbon intensity is annual average; hourly intensity can vary 5–10×.",
        "- On-premise scenarios use the IEA country grid intensity and a configurable PUE band.",
        "- See METHODOLOGY.md for full sourcing and a sensitivity analysis.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
