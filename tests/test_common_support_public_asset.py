"""Keep the reviewed support projection free of private records and locators."""

import hashlib
import json
from pathlib import Path

ASSET = Path(__file__).resolve().parents[1] / "web/public/data/liquidity/common-support-grid.json"


def test_common_support_asset_matches_reviewed_bytes_and_public_allowlist():
    raw = ASSET.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == "dd70de565516cff373514f5cb8d17ebbf0cdc070352716f3c685a2f4796a9290"
    )
    data = json.loads(raw)
    assert set(data) == {
        "period",
        "common_date_count",
        "cells",
        "support",
        "semantics",
        "source_code_revision",
        "aggregate_content_sha256",
    }
    allowed = {
        "market",
        "cap_bucket",
        "adv_bucket",
        "min_daily_count",
        "median_daily_count",
        "p25_daily_count",
        "p75_daily_count",
        "empty_days",
        "present_days",
        "security_days",
        "unique_identifiers",
        "zero_adv_security_days",
    }
    assert len(data["cells"]) == 18
    assert {(r["market"], r["cap_bucket"], r["adv_bucket"]) for r in data["cells"]} == {
        (m, c, a) for m in ("US", "A-share") for c in range(3) for a in range(3)
    }
    for row in data["cells"]:
        assert set(row) == allowed
        assert row["present_days"] + row["empty_days"] == data["common_date_count"]
    assert len(data["support"]) == 9
    for row in data["support"]:
        assert set(row) == {
            "cap_bucket",
            "adv_bucket",
            "both_observed",
            "both_persistently_nonempty",
        }
        pair = [
            r
            for r in data["cells"]
            if (r["cap_bucket"], r["adv_bucket"]) == (row["cap_bucket"], row["adv_bucket"])
        ]
        assert row["both_persistently_nonempty"] == all(
            r["min_daily_count"] > 0 and r["empty_days"] == 0 for r in pair
        )
    assert b"/home/" not in raw and b"/mnt/" not in raw
    assert b'"symbol"' not in raw and b'"ticker"' not in raw
