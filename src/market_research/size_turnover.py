"""Formation-first size/turnover sorts with explicit conditional return coverage."""

from __future__ import annotations

import numpy as np
import pandas as pd

WINDOWS = ("1d", "20d", "60d")


def prior_turnover(values: pd.Series, window: int) -> pd.Series:
    """Caller supplies an exchange-calendar-aligned series; never compress gaps."""
    if window < 1:
        raise ValueError("positive window required")
    numeric = pd.to_numeric(values, errors="raise")
    valid = numeric.where(np.isfinite(numeric) & numeric.ge(0))
    return valid.shift(1).rolling(window, min_periods=window).mean()


def _buckets(group: pd.DataFrame, column: str) -> pd.Series:
    ordered = group.sort_values([column, "symbol"], kind="stable")
    result = pd.Series(
        np.minimum(np.arange(len(ordered)) * 5 // len(ordered) + 1, 5),
        index=ordered.index,
        dtype=float,
    )
    return result.reindex(group.index)


def assign_groups(panel: pd.DataFrame, window: str) -> pd.DataFrame:
    required = {"date", "symbol", "cap", "forward_return", *["turnover_" + w for w in WINDOWS]}
    if window not in WINDOWS or required - set(panel):
        raise ValueError("missing columns or invalid window")
    data = panel.copy()
    if data.empty or data[["date", "symbol"]].isna().any().any():
        raise ValueError("empty data or missing keys")
    if data.duplicated(["date", "symbol"]).any():
        raise ValueError("duplicate formation/security keys")
    numeric = ["cap", "forward_return", *["turnover_" + w for w in WINDOWS]]
    data[numeric] = data[numeric].apply(pd.to_numeric, errors="raise")
    if np.isinf(data[numeric].to_numpy()).any():
        raise ValueError("infinite numeric input")
    data["date"] = pd.to_datetime(data.date, errors="raise").dt.strftime("%Y-%m-%d")
    data = data.sort_values(["date", "symbol"]).reset_index(drop=True)
    data["size_bucket"] = np.nan
    for _, group in data.groupby("date", sort=True):
        valid = group.loc[group.cap.gt(0) & group.cap.notna()]
        if len(valid) >= 25:
            data.loc[valid.index, "size_bucket"] = _buckets(valid, "cap")
    # Size groups precede all signal/return support selection.
    support = data[["turnover_" + w for w in WINDOWS]].notna().all(axis=1)
    support &= data[["turnover_" + w for w in WINDOWS]].ge(0).all(axis=1)
    if "eligible" in data:
        support &= data.eligible.eq(True)
    data = data.loc[support & data.size_bucket.notna()].copy()
    data["turnover_bucket"] = np.nan
    for _, group in data.groupby(["date", "size_bucket"], sort=True):
        if len(group) >= 5 and group["turnover_" + window].nunique() >= 5:
            data.loc[group.index, "turnover_bucket"] = _buckets(group, "turnover_" + window)
    return data.reset_index(drop=True)


def _interval(values, draws, seed):
    a = np.asarray(values, dtype=float)
    if not len(a):
        return dict(periods=0, mean=None, ci_low=None, ci_high=None)
    rng = np.random.default_rng(seed)
    block = min(12, len(a))
    starts = rng.integers(0, len(a), size=(draws, int(np.ceil(len(a) / block))))
    indices = ((starts[..., None] + np.arange(block)) % len(a)).reshape(draws, -1)[:, : len(a)]
    means = a[indices].mean(axis=1)
    return dict(
        periods=len(a),
        mean=float(a.mean()),
        ci_low=float(np.quantile(means, 0.025)),
        ci_high=float(np.quantile(means, 0.975)),
    )


def summarize(panel: pd.DataFrame, draws=2000, seed=20261130):
    if draws < 20:
        raise ValueError("at least 20 bootstrap draws required")
    cells, contrasts, legs, yearly, arms, monthly = [], [], [], [], [], []
    for window in WINDOWS:
        data = assign_groups(panel, window)
        data = data.loc[data.turnover_bucket.notna()].copy()
        if "exit_date" in data:
            data = data.loc[data.exit_date.notna()].copy()
        grouped = data.groupby(["date", "size_bucket", "turnover_bucket"], sort=True)
        frame = grouped.agg(
            members=("symbol", "size"),
            observed=("forward_return", "count"),
            observed_return=("forward_return", "mean"),
        ).reset_index()
        frame["coverage"] = frame.observed / frame.members
        for row in frame.to_dict("records"):
            monthly.append(dict(window=window, **row))
        for (size, turnover), group in frame.groupby(["size_bucket", "turnover_bucket"]):
            cells.append(
                dict(
                    window=window,
                    size_bucket=int(size),
                    turnover_bucket=int(turnover),
                    mean_return=None
                    if group.observed_return.notna().sum() == 0
                    else float(group.observed_return.mean()),
                    mean_coverage=float(group.coverage.mean()),
                    minimum_coverage=float(group.coverage.min()),
                    mean_members=float(group.members.mean()),
                    periods=int(group.date.nunique()),
                    return_periods=int(group.observed_return.count()),
                )
            )
        # Contrasts use exactly the same dates for all 25 cells, disclose this conditioning.
        pivot = frame.pivot(
            index="date", columns=["size_bucket", "turnover_bucket"], values="observed_return"
        )
        expected = pd.MultiIndex.from_product([range(1, 6), range(1, 6)])
        matched = pivot.reindex(columns=expected).dropna()
        diff = (matched[(1, 1)] - matched[(1, 5)]) - (matched[(5, 1)] - matched[(5, 5)])
        contrasts.append(
            dict(
                window=window,
                **_interval(diff, draws, seed),
                supported_dates=int(frame.date.nunique()),
                formation_start=None if matched.empty else str(matched.index.min()),
                formation_end=None if matched.empty else str(matched.index.max()),
            )
        )
        for size in range(1, 6):
            if matched.empty:
                continue
            spread = matched[(size, 1)] - matched[(size, 5)]
            legs.append(
                dict(
                    window=window,
                    size_bucket=size,
                    low_mean=float(matched[(size, 1)].mean()),
                    high_mean=float(matched[(size, 5)].mean()),
                    **_interval(spread, draws, seed),
                )
            )
        for year, group in diff.groupby(pd.to_datetime(diff.index).year):
            yearly.append(
                dict(window=window, year=int(year), periods=len(group), mean=float(group.mean()))
            )
        # Arms share exactly the same signal support, with memberships fixed before returns.
        for (date, size), group in data.groupby(["date", "size_bucket"]):
            for arm, selection in [
                ("benchmark", group),
                ("exclude_high", group[group.turnover_bucket.lt(5)]),
                ("low_turnover", group[group.turnover_bucket.eq(1)]),
            ]:
                arms.append(
                    dict(
                        window=window,
                        date=date,
                        size_bucket=int(size),
                        arm=arm,
                        members=len(selection),
                        observed=int(selection.forward_return.count()),
                        coverage=float(selection.forward_return.notna().mean()),
                        observed_return=None
                        if not selection.forward_return.notna().any()
                        else float(selection.forward_return.mean()),
                    )
                )
    result = dict(
        schema="size-turnover.v1",
        stage="retrospective_conditional_return_diagnostic",
        executable_returns=False,
        pit_certified=False,
        bootstrap=dict(draws=draws, block=12, seed=seed),
        cells=cells,
        contrasts=contrasts,
        legs=legs,
        yearly=yearly,
        arms=arms,
        monthly=monthly,
    )
    return result


def extract_security(raw, calendar, requests):
    """Align one immutable quote leaf to explicit sessions and requested endpoints."""
    raw = raw.copy()
    raw["date"] = pd.to_datetime(raw.date, errors="raise")
    calendar = pd.DatetimeIndex(calendar)
    if (
        raw.date.duplicated().any()
        or calendar.duplicated().any()
        or not calendar.is_monotonic_increasing
    ):
        raise ValueError("duplicate quotes or invalid calendar")
    quotes = raw.set_index("date").reindex(calendar)
    dates = pd.to_datetime(requests.date)
    positions = calendar.get_indexer(dates)
    if (positions < 0).any():
        raise ValueError("formation outside calendar")
    out = requests.copy().reset_index(drop=True)
    formation = quotes.reindex(dates).reset_index(drop=True)
    out["cap"] = formation.cap.to_numpy()
    out["eligible"] = (
        formation.cap.gt(0)
        & formation.adj_close.gt(0)
        & formation.is_st.eq(False)
        & formation.is_suspended.eq(False)
    ).to_numpy()
    out["formation_st"] = formation.is_st.to_numpy()
    for window in WINDOWS:
        out["turnover_" + window] = (
            prior_turnover(quotes.turnover, int(window[:-1])).reindex(dates).to_numpy()
        )
    entry_dates = [calendar[i + 1] if i + 1 < len(calendar) else pd.NaT for i in positions]
    entry = quotes.reindex(entry_dates).reset_index(drop=True)
    exit_quotes = quotes.reindex(pd.to_datetime(out.exit_date)).reset_index(drop=True)
    good = entry.adj_open.gt(0) & exit_quotes.adj_close.gt(0) & entry.is_suspended.eq(False)
    out["forward_return"] = (exit_quotes.adj_close / entry.adj_open - 1).where(good).to_numpy()
    return out
