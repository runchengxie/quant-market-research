#!/usr/bin/env python3
"""Build private return-free common US/A-share size × ADV support aggregates."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import inspect
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

import duckdb
import pandas as pd
import pyarrow.parquet as pq

from market_research.liquidity_support_grid import build_support_grid


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, default=str, allow_nan=False) + "\n")


def verify_feature_inputs(preflight_path, us_path, a_path):
    preflight = json.loads(Path(preflight_path).read_text())
    receipts = {}
    for market, path in (("US", Path(us_path)), ("A-share", Path(a_path))):
        expected = preflight["features"][market]
        before = (path.stat().st_size, path.stat().st_mtime_ns)
        digest = sha(path)
        if digest != expected["sha256"]:
            raise ValueError(f"{market} feature hash mismatch")
        footer = pq.ParquetFile(path)
        if footer.metadata.num_rows != expected["rows_from_footer"]:
            raise ValueError(f"{market} feature row count mismatch")
        if before != (path.stat().st_size, path.stat().st_mtime_ns):
            raise ValueError(f"{market} feature changed during hashing")
        receipts[market] = {
            "alias": str(path.absolute()),
            "resolved_path": str(path.resolve()),
            "sha256": digest,
            "bytes": before[0],
            "mtime_ns": before[1],
            "rows": footer.metadata.num_rows,
        }
    return receipts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("us-features", "a-features", "preflight", "data-root", "output", "scratch"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    if not args.output.is_absolute() or not args.output.resolve().is_relative_to(
        args.data_root.resolve()
    ):
        parser.error("absolute output under DATA_ROOT required")
    if args.output.resolve().is_relative_to(repo) or args.scratch.resolve().is_relative_to(repo):
        parser.error("outputs and scratch must be outside the source checkout")
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=repo, text=True)
    if status.strip():
        raise ValueError("clean committed source required")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    args.output.mkdir(parents=True, exist_ok=False)
    args.scratch.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    module = Path(inspect.getfile(build_support_grid))
    protocol = {
        "schema_version": "liquidity.support_protocol.v1",
        "source_revision": revision,
        "source_hashes": {str(p.relative_to(repo)): sha(p) for p in (Path(__file__), module)},
        "lock_sha256": sha(repo / "uv.lock"),
        "preflight_sha256": sha(args.preflight),
        "requested_period": ["2020-01-01", "2024-12-31"],
        "markets": ["US", "A-share"],
        "cap_edges_usd": [100_000_000, 1_000_000_000],
        "adv_edges_usd": [1_000_000, 10_000_000],
        "calendar": "intersection of two eligible local-market date labels, not four markets",
        "empty_cell_days": "count zero on the frozen common date calendar",
        "zero_ADV": "observed zeros included; missing invalid eligible rows fail",
        "measure_difference": "US close-times-volume proxy; A reported traded value",
        "historical_pit_eligible": False,
        "execution_calibrated": False,
        "returns_computed": False,
        "security_level_output": False,
        "runtime": {
            "python": sys.version,
            "executable": sys.executable,
            "packages": {
                p: importlib.metadata.version(p) for p in ("duckdb", "numpy", "pandas", "pyarrow")
            },
        },
        "duckdb": {"threads": 2, "memory_limit": "1GB"},
    }
    write_json(args.output / "protocol.json", protocol)
    try:
        before = verify_feature_inputs(args.preflight, args.us_features, args.a_features)
        write_json(args.output / "inputs_before.json", before)
        with duckdb.connect(
            config={"threads": 2, "memory_limit": "1GB", "temp_directory": str(args.scratch)}
        ) as con:
            con.read_parquet([str(args.us_features), str(args.a_features)]).create_view("features")
            print("input hashes verified; validating and aggregating support", flush=True)
            result = build_support_grid(con, "features")
        counts = pd.DataFrame(result.pop("daily_counts"))
        counts.to_parquet(args.output / "daily_counts.parquet", index=False)
        calendar = result["common_dates"]
        write_json(args.output / "common_dates.json", calendar)
        result["common_dates_sha256"] = sha(args.output / "common_dates.json")
        write_json(args.output / "support.json", result)
        pd.DataFrame(result["cells"]).to_csv(args.output / "cells.csv", index=False)
        after = verify_feature_inputs(args.preflight, args.us_features, args.a_features)
        write_json(args.output / "inputs_after.json", after)
        if before != after:
            raise ValueError("feature bytes/stat changed during execution")
        (args.output / "REPRODUCE.md").write_text(
            f"# Fixed common support statistics\n\nSource `{revision}` at `{repo}`. "
            "Protocol/runtime/lock and feature hashes are retained in JSON receipts. "
            "Run the identical CLI with these unchanged files in a NEW task-storage task/output "
            "and a task-owned disposable scratch directory. No return/account computation, "
            "data acquisition, source/publication pointer change or security-level output. "
            "US proxy/A reported turnover, source-local calendars and uncertified PIT remain limits. "
            "Keep aggregates, source identities, logs and audit records; only the task cache is disposable.\n"
        )
        outputs = {
            p.name: {"bytes": p.stat().st_size, "sha256": sha(p)}
            for p in args.output.iterdir()
            if p.is_file()
        }
        write_json(
            args.output / "completion.json",
            {
                "status": "completed_descriptive_support_only",
                "source_revision": revision,
                "inputs_unchanged": True,
                "common_dates": len(calendar),
                "cells": len(result["cells"]),
                "daily_cell_rows": len(counts),
                "wall_seconds": time.monotonic() - started,
                "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                "outputs": outputs,
                "returns_computed": False,
            },
        )
        print(
            "completed", len(calendar), "common dates", len(counts), "daily cell rows", flush=True
        )
    except Exception as error:
        write_json(args.output / "failure.json", {"error": f"{type(error).__name__}: {error}"})
        raise


if __name__ == "__main__":
    main()
