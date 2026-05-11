"""Smoke tests for the carbon calculator core."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from carbon_calc.calculator import Workload, compare, estimate  # noqa: E402


def _wl():
    return Workload(name="test", hardware="A100-80GB", gpus=4, hours=24, utilisation=0.7)


def test_estimate_basic():
    r = estimate(_wl(), "aws:eu-north-1")
    assert r["energy_kwh"] > 0
    assert r["emissions_kg_co2"] > 0
    assert r["cost_usd"] > 0
    assert r["provider"] == "aws"


def test_compare_returns_all_scenarios():
    df = compare(_wl())
    assert len(df) >= 10
    assert df["emissions_kg_co2"].is_monotonic_increasing


def test_region_dominates():
    """Cleanest region should be at least 5x lower than dirtiest."""
    df = compare(_wl())
    spread = df["emissions_kg_co2"].max() / df["emissions_kg_co2"].min()
    assert spread >= 5


def test_unknown_scenario_raises():
    with pytest.raises(ValueError):
        estimate(_wl(), "made-up:nowhere")


def test_unknown_hardware_raises():
    with pytest.raises(ValueError):
        estimate(Workload(name="x", hardware="GPU-9000", gpus=1, hours=1), "aws:eu-north-1")
