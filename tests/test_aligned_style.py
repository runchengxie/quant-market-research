import numpy as np
import pandas as pd
import pytest

from market_research.aligned_style import ARCHIVED, EXTENDED, diagnose, mean_interval, prepare, project


def inputs():
    n = 100
    extraction = pd.DataFrame(dict(date=pd.Timestamp("2020-01-31"),
        exit_date=pd.Timestamp("2020-02-28"), symbol=[f"s{i:03}" for i in range(n)],
        cap=np.arange(1, n + 1), turnover_1d=np.arange(n) + 1.,
        turnover_20d=np.arange(n) + 1., turnover_60d=np.arange(n) + 1.,
        forward_return=np.arange(n) / 1000, eligible=True))
    controls = extraction[["date", "symbol"]].rename(columns={"date": "trade_date"})
    for i, factor in enumerate(ARCHIVED):
        controls[factor] = np.sin(np.arange(n) / (i + 2))
    return extraction, controls


def test_outcomes_cannot_change_groups_standardization_or_descriptors():
    source, controls = inputs()
    original, identity = prepare(source, controls)
    source.loc[::3, "forward_return"] = np.nan
    source.loc[1::3, "forward_return"] = 100
    changed, _ = prepare(source, controls)
    pd.testing.assert_frame_equal(original[["size_bucket", "turnover_bucket", *EXTENDED]],
                                  changed[["size_bucket", "turnover_bucket", *EXTENDED]])
    assert len(changed) == 100 and identity["identity_rows"] == 100
    assert changed.outcome_observed.sum() == 66


def test_missing_control_preserves_member_and_unknown():
    source, controls = inputs()
    controls.loc[0, ARCHIVED[0]] = np.nan
    data, _ = prepare(source, controls)
    assert len(data) == 100
    assert data.descriptor_complete.sum() == 99
    assert pd.isna(data.loc[0, ARCHIVED[0]])


def test_exact_keys_and_finite_controls_required():
    source, controls = inputs()
    with pytest.raises(ValueError, match="key sets"):
        prepare(source, controls.iloc[1:])
    with pytest.raises(ValueError, match="duplicate"):
        prepare(source, pd.concat([controls, controls.iloc[:1]]))
    controls.loc[0, ARCHIVED[0]] = np.inf
    with pytest.raises(ValueError, match="infinite"):
        prepare(source, controls)


def test_block_interval_is_deterministic_and_not_zero_filled():
    assert mean_interval([1., 1., 1.]) == dict(mean=1., low=1., high=1., periods=3)
    assert mean_interval(np.arange(20)) == mean_interval(np.arange(20))
    with pytest.raises(ValueError, match="finite"):
        mean_interval([1., np.nan])


def test_provider_nested_fit_conserves_and_flags_singular_design():
    pytest.importorskip("quant_platform.analytics.risk_model")
    source, controls = inputs()
    data, _ = prepare(source, controls)
    coverage, monthly, diagnostics = diagnose(data)
    assert len(monthly) == 8
    assert diagnostics.status.eq("ok").all()
    assert np.allclose(monthly.active_return, monthly.reconciled, atol=1e-14)
    assert coverage.joint.sum() > 0
    import json
    unsupported = pd.DataFrame([dict(date="2019-12-31", model="both", status="insufficient", n=0)])
    public = project(coverage, monthly, pd.concat([unsupported, diagnostics]), {})
    json.dumps(public, allow_nan=False)
    assert public["diagnostics"]["unsupported"][0]["n"] == 0
    assert public["diagnostics"]["fits"] == 2
    assert public["diagnostics"]["diagnostic_records"] == 3
    data[ARCHIVED[1]] = data[ARCHIVED[0]]
    _, monthly, diagnostics = diagnose(data)
    assert monthly.empty
    assert diagnostics.status.eq("unsupported_design").all()
