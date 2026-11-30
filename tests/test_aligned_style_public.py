"""Reviewed aggregate conservation and the public publication boundary."""
import hashlib
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_reviewed_aggregate_identity_and_return_accounting():
    path = ROOT / "web/src/data/aligned-style-reviewed.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "2892019f02b424f1900597ebdf432d01b8a938dbe83fb536424de51c2c6b9bef")
    data = json.loads(path.read_text())
    assert data["return_unit"] == "decimal"
    assert data["diagnostics"]["status_counts"] == {"ok": 266, "insufficient": 2}
    assert not data["pit_certified"] and not data["executable_returns"]
    grouped = {}
    for row in data["summaries"]:
        metrics = row["metrics"]
        represented = sum(v["mean"] for k, v in metrics.items() if k.startswith("contribution_"))
        assert represented + metrics["residual"]["mean"] == pytest.approx(
            metrics["active_return"]["mean"], abs=1e-14)
        assert metrics["active_return"]["periods"] == 133
        grouped.setdefault(row["arm"], []).append(metrics["conditional_return"]["mean"])
    for values in grouped.values():
        assert len(values) == 2 and values[0] == values[1]


def test_public_asset_contains_aggregates_only_and_documents_match():
    path = ROOT / "web/src/data/aligned-style-reviewed.json"
    data = json.loads(path.read_text())
    forbidden = {"symbol", "symbols", "securities", "locators", "paths", "coefficients", "monthly"}

    def check(value):
        if isinstance(value, dict):
            assert not forbidden.intersection(value)
            for child in value.values():
                check(child)
        elif isinstance(value, list):
            for child in value:
                check(child)
        elif isinstance(value, str):
            assert "/home/" not in value and "quant-research" not in value

    check(data)
    for locale in ["", ".zh-CN"]:
        doc = (ROOT / f"docs/research/experiments/aligned-style-20261130{locale}.md").read_text()
        assert hashlib.sha256(path.read_bytes()).hexdigest() in doc
        for phrase in ["133", "43.18%", "0.5463", "6.48%", "7.91%"]:
            assert phrase in doc
