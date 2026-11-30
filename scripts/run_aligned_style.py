"""Join two fingerprinted retained public-study inputs; no vendor extraction."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd

from market_research.aligned_style import diagnose, prepare, project


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extraction", type=Path, required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    expected = {args.extraction: "29698d88464da2c91e347ce4078b844192e1d1aebcd965e57e50f6badbcadade",
                args.controls: "8dc7c10c3483163703dd1c0bf5cf03b82249d2ce471f676095ca7f2101efa3e5"}
    for p, digest in expected.items():
        if sha(p) != digest:
            raise ValueError("retained source fingerprint mismatch")
    repo = Path(__file__).resolve().parents[1]
    if args.output.exists() or args.output.resolve().is_relative_to(repo):
        raise ValueError("new external output directory required")
    data, identity = prepare(pd.read_parquet(args.extraction), pd.read_parquet(args.controls))
    args.output.mkdir(parents=True)
    (args.output / "alignment.json").write_text(json.dumps(identity, indent=2) + "\n")
    coverage, monthly, diagnostics = diagnose(data)
    for p, digest in expected.items():
        if sha(p) != digest:
            raise ValueError("retained input changed during read")
    coverage.to_csv(args.output / "coverage.csv", index=False)
    monthly.to_csv(args.output / "monthly.csv", index=False)
    diagnostics.to_csv(args.output / "diagnostics.csv", index=False)
    (args.output / "reviewed.json").write_text(json.dumps(
        project(coverage, monthly, diagnostics, identity), indent=2, allow_nan=False) + "\n")
    sources = [Path(__file__), repo / "src/market_research/aligned_style.py",
               repo / "src/market_research/size_turnover.py", repo / "uv.lock"]
    manifest = dict(source_revision=subprocess.check_output(["git", "rev-parse", "HEAD"],
                    cwd=repo, text=True).strip(), inputs={str(p): h for p, h in expected.items()},
                    sources={str(p.relative_to(repo)): sha(p) for p in sources},
                    outputs={p.name: sha(p) for p in args.output.iterdir()})
    (args.output / "manifest.private.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
