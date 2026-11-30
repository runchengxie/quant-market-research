import numpy as np
import pandas as pd
import pytest
from market_research.size_turnover import assign_groups, summarize, prior_turnover


def panel():
    rows = []
    for month in pd.date_range("2020-01-31", periods=24, freq="ME"):
        for size in range(5):
            for turn in range(10):
                rows.append(
                    dict(
                        date=month,
                        symbol=f"{size}-{turn:02}",
                        cap=100 + size,
                        turnover_1d=turn,
                        turnover_20d=turn,
                        turnover_60d=turn,
                        forward_return=(0.10 if size == 0 and turn < 2 else 0.0),
                    )
                )
    return pd.DataFrame(rows)


def test_known_interaction_and_missing_members_are_not_reranked():
    p = panel()
    groups = assign_groups(p, "60d")
    p.loc[p.symbol.eq("0-00"), "forward_return"] = np.nan
    changed = assign_groups(p, "60d")
    pd.testing.assert_frame_equal(
        groups[["date", "symbol", "size_bucket", "turnover_bucket"]],
        changed[["date", "symbol", "size_bucket", "turnover_bucket"]],
    )
    out = summarize(p, draws=50)
    cell = next(
        r
        for r in out["cells"]
        if r["window"] == "60d" and r["size_bucket"] == 1 and r["turnover_bucket"] == 1
    )
    assert cell["mean_return"] == pytest.approx(0.1)
    assert cell["mean_coverage"] == 0.5
    assert cell["mean_members"] == 2
    assert next(r for r in out["contrasts"] if r["window"] == "60d")["mean"] == pytest.approx(0.1)


def test_assignment_uses_cap_before_signal_support_and_no_future_eligibility():
    p = panel()
    p.loc[p.symbol.eq("0-00"), "turnover_60d"] = np.nan
    a = assign_groups(p, "20d")
    b = assign_groups(p.sample(frac=1, random_state=4), "20d")
    pd.testing.assert_frame_equal(a, b)
    assert a.query("symbol=='0-01'").size_bucket.eq(1).all()
    assert not a.symbol.eq("0-00").any()


def test_strict_calendar_window_excludes_formation_and_missing_days():
    x = pd.Series([1.0, 2.0, 3.0, 4.0, 500.0])
    assert prior_turnover(x, 3).iloc[4] == 3
    x.iloc[2] = np.nan
    assert np.isnan(prior_turnover(x, 3).iloc[4])


def test_constant_scores_are_not_fabricated_and_invalid_inputs_fail():
    p = panel()
    p["turnover_60d"] = 1
    assert assign_groups(p, "60d").turnover_bucket.isna().all()
    with pytest.raises(ValueError, match="duplicate"):
        assign_groups(pd.concat([panel(), panel().iloc[:1]]), "60d")
    p = panel()
    p.loc[0, "forward_return"] = np.inf
    with pytest.raises(ValueError, match="infinite"):
        summarize(p, draws=20)


def test_bootstrap_is_deterministic_and_preserves_paired_constant_contrast():
    a = summarize(panel(), draws=50)
    b = summarize(panel(), draws=50)
    assert a == b
    r = next(r for r in a["contrasts"] if r["window"] == "60d")
    assert r["ci_low"] == pytest.approx(0.1) and r["ci_high"] == pytest.approx(0.1)
    assert a["stage"] == "retrospective_conditional_return_diagnostic"
    assert not a["executable_returns"]


def test_labels_use_exact_next_session_and_do_not_bridge_missing_entry():
    from market_research.size_turnover import extract_security

    calendar = pd.date_range("2020-01-01", periods=8, freq="B")
    raw = pd.DataFrame(
        {
            "date": calendar,
            "cap": 100.0,
            "turnover": 1.0,
            "adj_open": 10.0,
            "adj_close": 12.0,
            "is_st": False,
            "is_suspended": False,
        }
    )
    requests = pd.DataFrame({"date": [calendar[1]], "exit_date": [calendar[6]]})
    out = extract_security(raw, calendar, requests)
    assert out.forward_return.iloc[0] == pytest.approx(0.2)
    raw = raw[raw.date.ne(calendar[2])]
    out = extract_security(raw, calendar, requests)
    assert pd.isna(out.forward_return.iloc[0])


def test_eligibility_filter_does_not_redefine_size_buckets():
    p = panel()
    p["eligible"] = ~p.symbol.eq("0-00")
    out = assign_groups(p, "60d")
    assert not out.symbol.eq("0-00").any()
    assert out.query("symbol=='0-01'").size_bucket.eq(1).all()


def test_censored_final_formation_is_not_zero_endpoint_coverage():
    p = panel()
    dates = sorted(p.date.unique())
    p["exit_date"] = p.date.map(dict(zip(dates[:-1], dates[1:])))
    p.loc[p.exit_date.isna(), "forward_return"] = np.nan
    out = summarize(p, draws=20)
    assert all(r["minimum_coverage"] == 1 for r in out["cells"])
    assert all(r["periods"] == 23 for r in out["cells"])


def test_absent_quote_leaf_retains_unknown_labels_and_support():
    from market_research.size_turnover import extract_security

    raw = pd.DataFrame(
        columns=["date", "cap", "turnover", "adj_open", "adj_close", "is_st", "is_suspended"]
    )
    dates = pd.date_range("2020-01-01", periods=90, freq="B")
    requests = pd.DataFrame({"date": [dates[65]], "exit_date": [dates[85]]})
    out = extract_security(raw, dates, requests)
    assert len(out) == 1
    assert pd.isna(out.cap.iloc[0]) and pd.isna(out.forward_return.iloc[0])
    assert pd.isna(out.turnover_60d.iloc[0]) and not out.eligible.iloc[0]
