#!/usr/bin/env python3
"""Private fixed feature-only activity/state aggregates, with frozen input gates."""
from __future__ import annotations

import argparse
from datetime import date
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

from market_research.liquidity_activity import build_activity
from market_research.liquidity_support_grid import validate_features
from scripts.build_liquidity_support_grid import sha, verify_feature_inputs, write_json

CALENDAR_SHA = 'd62b2869cd86896f2e9d2658dc5a0c403fdaaf0cf6d43aa1f1ba7fef0f8340cf'
PROTOCOL_SHA = '966b6b1e952b5c1863119b11583388fc2d70441da1f4d72a99bee2693401e051'


def read_calendar(path, expected_hash=CALENDAR_SHA):
    if sha(path) != expected_hash:
        raise ValueError('calendar hash mismatch')
    days = [date.fromisoformat(x) for x in json.loads(Path(path).read_text())]
    if not days or days != sorted(set(days)):
        raise ValueError('invalid frozen calendar')
    return days


def verify_protocol(path):
    if sha(path) != PROTOCOL_SHA:
        raise ValueError('unapproved protocol hash')


def verify_runtime(repo, receipt):
    frozen = json.loads(Path(receipt).read_text())
    if sha(repo / 'uv.lock') != frozen['qmr_lock_sha256']:
        raise ValueError('dependency lock differs from admitted receipt')
    if sys.version.split()[0] != frozen['python_full_version']:
        raise ValueError('Python differs from admitted runtime')
    packages = {}
    for name, entry in frozen['active_locked_packages'].items():
        dist = importlib.metadata.distribution(name)
        metadata_hash = hashlib.sha256(dist.read_text('METADATA').encode()).hexdigest()
        if dist.version != entry['active_lock_version'] or metadata_hash != entry['METADATA_sha256']:
            raise ValueError(f'{name} runtime differs from admitted lock metadata')
        packages[name] = {'version': dist.version, 'metadata_sha256': metadata_hash}
    return packages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('us-features', 'a-features', 'preflight', 'calendar', 'protocol',
                 'dependency-receipt', 'data-root', 'output', 'scratch'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    if not args.output.is_absolute() or not args.output.resolve().is_relative_to(
            args.data_root.resolve()):
        parser.error('absolute output under DATA_ROOT required')
    if args.output.resolve().is_relative_to(repo) or args.scratch.resolve().is_relative_to(repo):
        parser.error('output and scratch must be outside source')
    if subprocess.check_output(['git', 'status', '--porcelain'], cwd=repo, text=True).strip():
        raise ValueError('clean committed source required')
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
    module = Path(inspect.getfile(build_activity)).resolve()
    if not module.is_relative_to(repo):
        raise ValueError('wrong implementation imported')
    verify_protocol(args.protocol)
    days = read_calendar(args.calendar)
    if len(days) != 1170 or days[0] != date(2020, 1, 2) or days[-1] != date(2024, 12, 31):
        raise ValueError('wrong frozen period')
    runtime = verify_runtime(repo, args.dependency_receipt)
    args.output.mkdir(parents=True, exist_ok=False)
    args.scratch.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    write_json(args.output / 'protocol.json', {
        'source_revision': revision, 'protocol_sha256': PROTOCOL_SHA,
        'calendar_sha256': CALENDAR_SHA, 'lock_sha256': sha(repo / 'uv.lock'),
        'source_hashes': {str(p.relative_to(repo)): sha(p) for p in (Path(__file__), module)},
        'dependency_receipt_sha256': sha(args.dependency_receipt),
        'preflight_sha256': sha(args.preflight), 'runtime': runtime,
        'python': sys.version, 'python_executable': sys.executable,
        'threads': 2, 'memory_limit': '1GB', 'returns_computed': False,
        'measure': 'average traded value / total capitalization in bp per source session',
        'benchmark': 'same-market all-source-eligible cross-sectional median; noninvestable',
        'state': 'strict prior126 common dates; midrank; low<.2 middle[.2,.8) high>=.8',
        'price_inputs_read': False, 'security_level_output': False})
    try:
        before = verify_feature_inputs(args.preflight, args.us_features, args.a_features)
        write_json(args.output / 'inputs_before.json', before)
        print('hash/lock/calendar/protocol gates passed; validating frozen features', flush=True)
        with duckdb.connect(config={'threads': 2, 'memory_limit': '1GB',
                                    'temp_directory': str(args.scratch)}) as con:
            con.read_parquet([str(args.us_features), str(args.a_features)]).create_view('features')
            validate_features(con, 'features')
            print('feature predicates passed; aggregating fixed activity cells', flush=True)
            daily, benchmark, summary, paired = build_activity(con, 'features', days)
        for name, frame in [('daily_cells', daily), ('market_reference', benchmark),
                            ('paired_differences', paired)]:
            frame.to_parquet(args.output / (name + '.parquet'), index=False)
        write_json(args.output / 'summary.json', json.loads(summary.to_json(orient='records')))
        contrast = []
        for bucket, group in paired.groupby('adv_bucket'):
            for period in ['pooled', '2020', '2021', '2022', '2023', '2024']:
                part = group if period == 'pooled' else group.loc[
                    group.date.map(lambda d: str(d.year)) == period]
                contrast.append({'adv_bucket': int(bucket), 'period': period, 'dates': len(part),
                                 **{f'us_minus_a_p{int(q*100)}_bp': float(
                                     part.us_minus_a_bp.quantile(q, interpolation='linear'))
                                    for q in [.1, .5, .9]}})
        write_json(args.output / 'paired_summary.json', contrast)
        after = verify_feature_inputs(args.preflight, args.us_features, args.a_features)
        if before != after:
            raise ValueError('features changed during run')
        verify_protocol(args.protocol)
        read_calendar(args.calendar)
        verify_runtime(repo, args.dependency_receipt)
        write_json(args.output / 'inputs_after.json', after)
        write_json(args.output / 'completion.json', {
            'status': 'completed_feature_only_activity', 'source_revision': revision,
            'common_dates': len(days), 'daily_cell_rows': len(daily),
            'benchmark_rows': len(benchmark), 'paired_rows': len(paired),
            'wall_seconds': time.monotonic() - start,
            'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'inputs_unchanged': True, 'returns_computed': False,
            'outputs': {p.name: sha(p) for p in args.output.iterdir() if p.is_file()}})
        print('completed fixed activity/state comparison; no price returns', flush=True)
    except Exception as error:
        write_json(args.output / 'failure.json', {'error': f'{type(error).__name__}: {error}'})
        raise


if __name__ == '__main__':
    main()
