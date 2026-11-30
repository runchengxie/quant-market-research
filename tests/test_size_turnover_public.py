import json
from pathlib import Path


def test_reviewed_projection_has_only_aggregates_and_discloses_conditional_scope():
    path = Path(__file__).parents[1] / "web/src/data/size-turnover-reviewed.json"
    text = path.read_text()
    data = json.loads(text)
    assert data["stage"] == "retrospective_conditional_return_diagnostic"
    assert not data["pit_certified"] and not data["executable_returns"]
    assert data["last_formation_censored"]
    assert data["audit"]["paired_rows"] == 521325
    assert data["audit"]["fraction_close_1e_8"] == 1
    assert "symbol" not in text and "/home/" not in text and "ts_code" not in text
    for sample in data["samples"].values():
        assert len(sample["cells"]) == 75
        assert all(c["minimum_coverage"] > 0 for c in sample["cells"])
        assert all(c["periods"] == 135 for c in sample["contrasts"])
        assert all(c["ci_low"] < 0 < c["ci_high"] for c in sample["contrasts"])
