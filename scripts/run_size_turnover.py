"""Recompute declared past-session turnover sorts from frozen quote leaves."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from market_research.size_turnover import extract_security, summarize


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def clean(value):
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, (float, np.floating)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    return value


def projection(result):
    """Keep only aggregate cells, paired contrasts and arm summaries in public data."""
    arms = pd.DataFrame(result["arms"])
    summaries = []
    for (window, size, arm), group in arms.groupby(["window", "size_bucket", "arm"]):
        summaries.append(
            dict(
                window=window,
                size_bucket=int(size),
                arm=arm,
                mean_return=group.observed_return.mean(),
                mean_coverage=group.coverage.mean(),
                minimum_coverage=group.coverage.min(),
                mean_members=group.members.mean(),
                periods=group.observed_return.count(),
            )
        )
    return {k: v for k, v in result.items() if k not in ["arms", "monthly"]} | {"arms": summaries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--locators", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    if args.output.resolve().is_relative_to(repo) or args.output.exists():
        raise ValueError("new external output directory required")
    args.output.mkdir(parents=True)
    frozen = {str(p): sha(p) for p in [args.panel, args.locators]}
    locators = json.loads(args.locators.read_text())
    calendar_path = Path(locators["paths"]["calendar"])
    frozen[str(calendar_path)] = sha(calendar_path)
    cal = pd.read_parquet(calendar_path)
    calendar = pd.DatetimeIndex(
        pd.to_datetime(
            sorted(
                cal.loc[cal.exchange.eq("SSE") & cal.is_open.eq(1), "cal_date"].astype(str).unique()
            ),
            format="%Y%m%d",
        )
    )
    source = pd.read_parquet(args.panel)
    source["date"] = pd.to_datetime(source.trade_date)
    dates = sorted(source.date.unique())
    exits = dict(zip(dates[:-1], dates[1:]))
    source["exit_date"] = source.date.map(exits)
    columns = [
        "trade_date",
        "total_mv",
        "turnover_rate",
        "adj_open",
        "adj_close",
        "is_st",
        "is_suspended",
    ]
    files = {Path(f).stem: (Path(f), h) for f, h in locators["daily_files"].items()}
    panels, consumed = [], {}
    for i, (symbol, requests) in enumerate(source.groupby("symbol", sort=True)):
        if symbol not in files:
            raw = pd.DataFrame(
                columns=[
                    "date",
                    "cap",
                    "turnover",
                    "adj_open",
                    "adj_close",
                    "is_st",
                    "is_suspended",
                ]
            )
        else:
            path, expected = files[symbol]
            before = sha(path)
            if before != expected:
                raise ValueError("frozen quote leaf differs from admission receipt")
            raw = pd.read_parquet(path, columns=columns).rename(
                columns={"trade_date": "date", "total_mv": "cap", "turnover_rate": "turnover"}
            )
            raw["date"] = pd.to_datetime(raw.date.astype(str), format="%Y%m%d")
            if sha(path) != before:
                raise ValueError("quote leaf changed during read")
            consumed[str(path)] = before
        extracted = extract_security(raw, calendar, requests[["date", "exit_date"]])
        extracted["symbol"] = symbol
        extracted["archived_60d"] = requests.turnover_lagged_mean_60d.to_numpy()
        panels.append(extracted)
        if i % 1000 == 0:
            print(f"extracted {i} archived symbols", flush=True)
    if any(sha(f) != h for f, h in frozen.items()):
        raise ValueError("formation/calendar input changed during read")
    panel = pd.concat(panels, ignore_index=True).sort_values(["date", "symbol"])
    panel.to_parquet(args.output / "formation-panel.private.parquet", index=False)
    pairs = panel[["archived_60d", "turnover_60d"]].dropna()
    audit = dict(
        paired_rows=len(pairs),
        archived_finite=int(panel.archived_60d.notna().sum()),
        recomputed_finite=int(panel.turnover_60d.notna().sum()),
        median_absolute_difference=float((pairs.archived_60d - pairs.turnover_60d).abs().median()),
        mean_absolute_difference=float((pairs.archived_60d - pairs.turnover_60d).abs().mean()),
        fraction_close_1e_8=float(
            np.isclose(pairs.archived_60d, pairs.turnover_60d, atol=1e-8, rtol=1e-8).mean()
        ),
        rank_correlation=float(pairs.archived_60d.rank().corr(pairs.turnover_60d.rank())),
    )
    samples = {}
    for sample in ["archive", "observed_nonst"]:
        frame = panel.drop(columns=["eligible"]) if sample == "archive" else panel
        result = summarize(frame)
        (args.output / (sample + "-detail.json")).write_text(
            json.dumps(clean(result), allow_nan=False) + "\n"
        )
        samples[sample] = projection(result)
    public = clean(
        dict(
            schema="size-turnover-reviewed.v1",
            reviewed_on="2026-11-30",
            formation_start=str(panel.date.min().date()),
            formation_end=str(panel.date.max().date()),
            last_formation_censored=True,
            formation_dates=len(dates),
            archived_rows=len(panel),
            stage="retrospective_conditional_return_diagnostic",
            executable_returns=False,
            pit_certified=False,
            size_definition="formation total_mv quintiles within archived membership, before turnover/status support",
            turnover_definition="mean turnover_rate over strictly preceding exchange sessions; all windows share finite 60-session support",
            return_definition="next exchange session adjusted open to next archived formation adjusted close",
            missing_policy="groups fixed before labels; means condition on observed endpoints, with original-member coverage",
            audit=audit,
            samples=samples,
        )
    )
    (args.output / "reviewed.json").write_text(
        json.dumps(public, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    )
    manifest = dict(
        schema="size-turnover-run.v1",
        source_revision=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=repo, text=True
        ).strip(),
        source_hashes={
            str(p.relative_to(repo)): sha(p)
            for p in [Path(__file__), repo / "src/market_research/size_turnover.py"]
        },
        input_hashes=frozen,
        consumed_leaf_count=len(consumed),
        leaf_inventory_sha256=hashlib.sha256(
            json.dumps(consumed, sort_keys=True).encode()
        ).hexdigest(),
        input_panel_sha256=sha(args.panel),
        eligibility_revision_safe=False,
        replay_120d_resolved=False,
        output_hashes={p.name: sha(p) for p in args.output.iterdir() if p.is_file()},
    )
    (args.output / "consumed-leaves.private.json").write_text(json.dumps(consumed, indent=2) + "\n")
    (args.output / "manifest.private.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        json.dumps({"audit": audit, "contrasts": samples["observed_nonst"]["contrasts"]}, indent=2)
    )


if __name__ == "__main__":
    main()
