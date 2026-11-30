"""Descriptive archived-proxy attribution; never a full-member account return."""

from __future__ import annotations

import numpy as np
import pandas as pd

from market_research.size_turnover import assign_groups

ARCHIVED = (
    "lowvol_score", "activity_20d_score", "illiquidity_20d_score",
    "momentum_126_21d_score", "reversal_21d_score",
)
BASE = ("intercept", "log_cap", *ARCHIVED)
EXTENDED = (*BASE, "low_turnover_60d")
ARMS = ("small_benchmark", "small_exclude_high", "small_low", "small_high")


def prepare(extraction: pd.DataFrame, controls: pd.DataFrame):
    """Freeze groups/standardization before consulting forward outcomes."""
    controls = controls.rename(columns={"trade_date": "date"}).copy()
    controls["date"] = pd.to_datetime(controls.date)
    if controls.duplicated(["date", "symbol"]).any():
        raise ValueError("duplicate control keys")
    if set(ARCHIVED) - set(controls):
        raise ValueError("missing archived control")
    data = assign_groups(extraction, "60d")
    data["date"] = pd.to_datetime(data.date)
    # Exact one-to-one identity includes keys outside the admitted signal support.
    keys = extraction[["date", "symbol"]].copy()
    keys["date"] = pd.to_datetime(keys.date)
    audit = keys.merge(controls[["date", "symbol"]], how="outer", indicator=True,
                       validate="one_to_one")
    if not audit._merge.eq("both").all():
        raise ValueError("extraction and controls key sets differ")
    data = data.merge(controls[["date", "symbol", *ARCHIVED]],
                      on=["date", "symbol"], validate="one_to_one")
    data = data.loc[data.turnover_bucket.notna()].copy()
    for column in ARCHIVED:
        data[column] = pd.to_numeric(data[column], errors="raise")
    if np.isinf(data[list(ARCHIVED)].to_numpy()).any():
        raise ValueError("infinite control")
    data["log_cap"] = np.log(data.cap)
    data["low_turnover_60d"] = -np.log1p(data.turnover_60d)
    # Full admitted broad formation support, before outcome or descriptor complete-case filtering.
    for _, group in data.groupby("date"):
        for factor in EXTENDED[1:]:
            values = group[factor]
            sd = values.std(ddof=0)
            data.loc[group.index, factor] = (values - values.mean()) / sd if sd > 0 else np.nan
    data["intercept"] = 1.0
    data["descriptor_complete"] = data[list(EXTENDED)].notna().all(axis=1)
    data["outcome_observed"] = data.forward_return.notna()
    return data, {"identity_rows": len(keys), "joined_rows": len(audit),
                  "censored_rows": int(data.exit_date.isna().sum()),
                  "censored_dates": int(data.loc[data.exit_date.isna(), "date"].nunique())}


def arm_mask(group, arm):
    small = group.size_bucket.eq(1)
    return {
        "small_benchmark": small,
        "small_exclude_high": small & group.turnover_bucket.lt(5),
        "small_low": small & group.turnover_bucket.eq(1),
        "small_high": small & group.turnover_bucket.eq(5),
    }[arm]


def diagnose(data: pd.DataFrame):
    """Use the public Platform estimator and attribution APIs, with fixed EW OLS."""
    from quant_platform.analytics.factor_attribution import attribute_factor_return
    from quant_platform.analytics.risk_model import RiskModelConfig, estimate_factor_returns

    coverage, monthly, diagnostics = [], [], []
    data = data.loc[data.exit_date.notna()].copy()
    for date, original in data.groupby("date", sort=True):
        complete = original.descriptor_complete & original.outcome_observed
        for arm in ("broad", *ARMS):
            mask = pd.Series(True, index=original.index) if arm == "broad" else arm_mask(original, arm)
            members = original.loc[mask]
            supported = complete.loc[members.index]
            coverage.append(dict(date=str(date.date()), arm=arm, members=len(members),
                                 descriptors=int(members.descriptor_complete.sum()),
                                 observed=int(members.outcome_observed.sum()),
                                 joint=int(supported.sum()),
                                 full_member_attribution_supported=bool(supported.all())))
        sample = original.loc[complete].set_index("symbol").sort_index()
        if len(sample) < 30:
            diagnostics.append(dict(date=str(date.date()), model="both", status="insufficient", n=len(sample)))
            continue
        # Both nested models see identical securities/outcomes; no performance-based variable changes.
        for model, factors in [("base", BASE), ("with_turnover", EXTENDED)]:
            x = sample[list(factors)]
            rank = int(np.linalg.matrix_rank(x.to_numpy()))
            condition = float(np.linalg.cond(x.to_numpy()))
            if rank < len(factors) or condition > 1e8:
                diagnostics.append(dict(date=str(date.date()), model=model, status="unsupported_design",
                                        n=len(sample), rank=rank, condition=condition))
                continue
            indexed = x.copy()
            indexed.index = pd.MultiIndex.from_arrays(
                [[date] * len(sample), sample.index], names=["as_of_date", "symbol"])
            returns = pd.Series(sample.forward_return.to_numpy(), index=indexed.index)
            result = estimate_factor_returns(indexed, returns, config=RiskModelConfig(
                periods_per_year=12, min_cross_section=30, ridge=0))
            diagnostic = result.diagnostics.iloc[0]
            diagnostics.append(dict(date=str(date.date()), model=model, status=str(diagnostic.status),
                                    n=len(sample), rank=rank, condition=condition,
                                    r2=float(diagnostic.weighted_r2)))
            coefficients = result.factor_returns.iloc[0]
            broad = pd.Series(1 / len(sample), index=sample.index)
            benchmark_return = float(broad @ sample.forward_return)
            # Structural zero portfolio weights describe nonmembers; never missing input replacement.
            for arm in ARMS:
                chosen = arm_mask(sample, arm)
                if not chosen.any():
                    continue
                weights = chosen.astype(float) / chosen.sum()
                portfolio_return = float(weights @ sample.forward_return)
                attribution = attribute_factor_return(
                    weights=weights, benchmark_weights=broad, exposures=x,
                    factor_returns=coefficients, portfolio_return=portfolio_return,
                    benchmark_return=benchmark_return)
                row = dict(date=str(date.date()), model=model, arm=arm,
                           conditional_return=portfolio_return, broad_return=benchmark_return,
                           active_return=attribution.active_return,
                           residual=attribution.specific_return,
                           reconciled=attribution.reconciled_active_return)
                row.update({"contribution_" + k: float(v) for k, v in attribution.factor_contributions.items()})
                monthly.append(row)
    return pd.DataFrame(coverage), pd.DataFrame(monthly), pd.DataFrame(diagnostics)


def mean_interval(values, seed=20261130, draws=2000):
    """Fixed circular 12-formation blocks; descriptive historical uncertainty only."""
    values = np.asarray(values, dtype=float)
    if not len(values) or not np.isfinite(values).all():
        raise ValueError("finite nonempty history required")
    block = min(12, len(values))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, len(values), size=(draws, int(np.ceil(len(values) / block))))
    indices = ((starts[..., None] + np.arange(block)) % len(values)).reshape(draws, -1)[:, :len(values)]
    estimates = values[indices].mean(axis=1)
    return dict(mean=float(values.mean()), low=float(np.quantile(estimates, .025)),
                high=float(np.quantile(estimates, .975)), periods=len(values))


def project(coverage, monthly, diagnostics, identity):
    """Explicit aggregate allowlist: no securities, paths, coefficients or raw rows."""
    summaries = []
    for (model, arm), group in monthly.groupby(["model", "arm"], sort=True):
        metrics = ["conditional_return", "broad_return", "active_return", "residual"]
        metrics += [c for c in monthly if c.startswith("contribution_") and group[c].notna().all()]
        summaries.append(dict(model=model, arm=arm, metrics={
            m: mean_interval(group.sort_values("date")[m]) for m in metrics}))
    contrasts = []
    for model, group in monthly.groupby("model"):
        pivot = group.pivot(index="date", columns="arm")
        for left, right in [("small_low", "small_high"), ("small_low", "small_benchmark"),
                            ("small_exclude_high", "small_benchmark")]:
            metrics = ["conditional_return", "residual"]
            contrasts.append(dict(model=model, left=left, right=right, metrics={
                m: mean_interval((pivot[m][left] - pivot[m][right]).dropna()) for m in metrics}))
    coverage_summary = []
    fitted_dates = set(monthly.date)
    for arm, group in coverage.groupby("arm"):
        fitted = group.loc[group.date.isin(fitted_dates)]
        coverage_summary.append(dict(arm=arm, formations=len(group), members=int(group.members.sum()),
            descriptors=int(group.descriptors.sum()), observed=int(group.observed.sum()),
            joint=int(group.joint.sum()),
            mean_joint_weight=float((group.joint / group.members).mean()),
            min_joint_weight=float((group.joint / group.members).min()),
            fitted_formations=len(fitted),
            fitted_mean_joint_weight=float((fitted.joint / fitted.members).mean()),
            fitted_min_joint_weight=float((fitted.joint / fitted.members).min()),
            fully_supported_formations=int(group.full_member_attribution_supported.sum())))
    return dict(schema="aligned-style-reviewed.v1", stage="retrospective_archived_proxy_association",
        return_unit="decimal", contribution_unit="decimal_return", exposure_unit="formation_cross_section_sd",
        pit_certified=False, executable_returns=False, value_included=False, industry_included=False,
        identity=identity, formation_start=coverage.date.min(), formation_end=coverage.date.max(),
        coverage=coverage_summary, summaries=summaries, contrasts=contrasts,
        diagnostics=dict(fits=int(diagnostics.status.eq("ok").sum()), diagnostic_records=len(diagnostics),
            status_counts=diagnostics.status.value_counts().to_dict(),
            min_n=int(diagnostics.n.min()), min_rank=int(diagnostics['rank'].min()),
            maximum_condition=float(diagnostics.condition.max()),
            mean_r2=diagnostics.loc[diagnostics.status.eq("ok")].groupby("model").r2.mean().to_dict(),
            unsupported=diagnostics.loc[~diagnostics.status.eq("ok"),
                ["date", "model", "status", "n"]].to_dict("records"),
            fitted_formation_start=monthly.date.min(), fitted_formation_end=monthly.date.max(),
            max_reconciliation_error=float((monthly.active_return - monthly.reconciled).abs().max())),
        bootstrap=dict(block=12, draws=2000, seed=20261130,
                       selection_adjusted=False, untouched_out_of_sample=False))
