"""Synthetic support counts, never strategy returns or securities publication."""

from datetime import date
import importlib

import duckdb
import pandas as pd
import pytest


def build(con):
    try:
        module = importlib.import_module("market_research.liquidity_support_grid")
    except ModuleNotFoundError:
        pytest.fail("support-grid implementation is missing")
    return module.build_support_grid(con, "features", date(2020, 1, 1), date(2024, 12, 31))


def rows():
    specs = [
        ("US", "U1", "2020-01-02", 99e6, 0.0),
        ("US", "U2", "2020-01-02", 100e6, 1e6),
        ("US", "U3", "2020-01-02", 1e9, 10e6),
        ("US", "U1", "2020-01-03", 99e6, 0.0),
        ("US", "ONLY_US", "2020-01-06", 99e6, 0.0),
        ("A-share", "A1", "2020-01-02", 99e6, 0.0),
        ("A-share", "A2", "2020-01-03", 1e9, 10e6),
    ]
    f = pd.DataFrame(specs, columns=["market", "symbol", "date", "market_cap_usd", "adv20_usd"])
    f["date"] = pd.to_datetime(f.date).dt.date
    f["eligible"] = True
    f["exclusion_reason"] = None
    f["currency"] = f.market.map({"US": "USD", "A-share": "CNY"})
    f["market_cap_native"] = f.market_cap_usd
    f["adv20_native"] = f.adv20_usd
    f["median20_native"] = f.adv20_usd
    f["median20_usd"] = f.adv20_usd
    f["usd_per_native"] = 1.0
    f["fx_date"] = pd.to_datetime(f.date) - pd.Timedelta(days=1)
    f["fx_date"] = f.fx_date.dt.date
    for c in ["session_distance", "history_count", "turnover_count"]:
        f[c] = 20
    f["prior_eligible"] = True
    return f


def connection(frame):
    con = duckdb.connect()
    con.register("features", frame)
    return con


def test_two_market_intersection_and_fixed_edges_include_zero_cell_days():
    out = build(connection(rows()))
    assert out["common_dates"] == ["2020-01-02", "2020-01-03"]
    assert out["market_dates_excluded"] == {"US": ["2020-01-06"], "A-share": []}
    assert len(out["cells"]) == 18
    us = next(
        c
        for c in out["cells"]
        if c["market"] == "US" and c["cap_bucket"] == 1 and c["adv_bucket"] == 1
    )
    assert us["security_days"] == 1
    assert us["min_daily_count"] == 0
    assert us["median_daily_count"] == 0.5
    assert us["p25_daily_count"] == 0.25
    assert us["p75_daily_count"] == 0.75
    assert us["empty_days"] == 1
    high = next(
        c
        for c in out["cells"]
        if c["market"] == "US" and c["cap_bucket"] == 2 and c["adv_bucket"] == 2
    )
    assert high["security_days"] == 1
    low = next(
        c
        for c in out["cells"]
        if c["market"] == "US" and c["cap_bucket"] == 0 and c["adv_bucket"] == 0
    )
    assert low["zero_adv_security_days"] == 2
    assert low["min_daily_count"] == 1
    flag = next(c for c in out["common_support"] if c["cap_bucket"] == 0 and c["adv_bucket"] == 0)
    assert flag["both_observed"] is True
    assert flag["both_persistently_nonempty"] is False
    assert all("symbol" not in row for row in out["daily_counts"])


def test_missing_and_ineligible_never_become_zero_adv():
    f = rows()
    f.loc[0, "adv20_usd"] = None
    f.loc[0, "eligible"] = False
    f.loc[0, "exclusion_reason"] = "missing_turnover"
    out = build(connection(f))
    low = next(
        c
        for c in out["cells"]
        if c["market"] == "US" and c["cap_bucket"] == 0 and c["adv_bucket"] == 0
    )
    assert low["security_days"] == low["zero_adv_security_days"] == 1
    assert out["exclusions"]["US"]["missing_turnover"] == 1


@pytest.mark.parametrize(
    "field,value",
    [
        ("adv20_usd", -1.0),
        ("market_cap_usd", 0.0),
        ("history_count", 19),
        ("prior_eligible", False),
    ],
)
def test_invalid_eligible_feature_contract_fails(field, value):
    f = rows()
    f.loc[0, field] = value
    with pytest.raises(ValueError, match="eligible feature"):
        build(connection(f))


def test_duplicates_fail_and_missing_market_never_silently_drops():
    f = rows()
    with pytest.raises(ValueError, match="duplicate"):
        build(connection(pd.concat([f, f.iloc[[0]]])))
    with pytest.raises(ValueError, match="both markets"):
        build(connection(f.loc[f.market.eq("US")]))


def test_non_boolean_or_contradictory_eligibility_rejected():
    f = rows()
    f["eligible"] = 1
    with pytest.raises(ValueError, match="boolean"):
        build(connection(f))
    f = rows()
    f.loc[0, "exclusion_reason"] = "missing_turnover"
    with pytest.raises(ValueError, match="reason"):
        build(connection(f))


def test_cli_hash_binding_rejects_changed_synthetic_input(tmp_path):
    import hashlib
    import json
    from importlib.util import module_from_spec, spec_from_file_location
    from pathlib import Path

    script = Path(__file__).parents[1] / "scripts/build_liquidity_support_grid.py"
    assert script.exists(), "hash-bound CLI is not implemented"
    spec = spec_from_file_location("support_cli", script)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    us = tmp_path / "US.parquet"
    a = tmp_path / "A.parquet"
    f = rows()
    f.loc[f.market.eq("US")].to_parquet(us, index=False)
    f.loc[f.market.eq("A-share")].to_parquet(a, index=False)
    preflight = tmp_path / "preflight.json"
    preflight.write_text(
        json.dumps(
            {
                "features": {
                    k: {
                        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                        "rows_from_footer": len(f.loc[f.market.eq(k)]),
                    }
                    for k, p in [("US", us), ("A-share", a)]
                }
            }
        )
    )
    verified = module.verify_feature_inputs(preflight, us, a)
    assert set(verified) == {"US", "A-share"}
    us.write_bytes(us.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="hash"):
        module.verify_feature_inputs(preflight, us, a)
