"""Synthetic activity comparisons, never price returns or investment capacity."""
from datetime import date, timedelta
import importlib

import duckdb
import numpy as np
import pandas as pd
import pytest


def module():
    try:
        return importlib.import_module('market_research.liquidity_activity')
    except ModuleNotFoundError:
        pytest.fail('activity implementation missing')


def fixture():
    days = [date(2020, 1, 2) + timedelta(days=i) for i in range(130)]
    rows = [(m, f'{m}{i}', d, True, cap, adv)
            for m in ['US', 'A-share'] for d in days
            for i, (cap, adv) in enumerate([(100e6, 1e6), (999e6, 10e6),
                                           (1e9, 1e6), (50e6, 0)])]
    return pd.DataFrame(rows, columns=['market', 'symbol', 'date', 'eligible',
                                      'market_cap_usd', 'adv20_usd']), days


def run(frame, days):
    with duckdb.connect() as con:
        con.register('features', frame)
        return module().build_activity(con, 'features', days)


def test_states_use_strict_past_126_ties_and_fixed_boundaries():
    m = module()
    assert m.activity_states([1.] * 130) == ['unknown'] * 126 + ['middle'] * 4
    assert m.classify_rank(.199) == 'low'
    assert m.classify_rank(.2) == 'middle'
    assert m.classify_rank(.8) == 'high'
    assert m.activity_states(list(range(126)) + [-1.])[-1] == 'low'
    assert m.activity_states(list(range(126)) + [999.])[-1] == 'high'
    a = [1.] * 130
    b = a[:127] + [999., -5., 100.]
    assert m.activity_states(a)[:127] == m.activity_states(b)[:127]
    assert m.activity_states([np.nan] + [1.] * 126)[-1] == 'unknown'


def test_fixed_two_cells_broad_reference_and_unknown_date_conservation():
    frame, days = fixture()
    daily, benchmarks, summary, contrasts = run(frame, days)
    assert len(daily) == 520
    row = daily.iloc[0]
    assert row.adv_bucket == 1 and row.n == 1
    assert row.median_intensity_bp == pytest.approx(100.)
    assert row.benchmark_intensity_bp == pytest.approx(55.)
    assert row.excess_intensity_bp == pytest.approx(45.)
    assert len(benchmarks) == 260
    assert daily.groupby(['market', 'adv_bucket']).state.apply(
        lambda s: (s.eq('unknown').sum(), s.eq('middle').sum())).tolist() == [(126, 4)] * 4
    assert len(contrasts) == 260
    assert contrasts.us_minus_a_bp.eq(0).all()
    for _, group in summary.groupby(['market', 'adv_bucket', 'period']):
        assert group.loc[group.state.ne('all'), 'dates'].sum() == group.loc[
            group.state.eq('all'), 'dates'].iloc[0]


@pytest.mark.parametrize('bad', ['duplicate', 'nan', 'negative', 'missing_date', 'calendar'])
def test_bad_inputs_fail_instead_of_silently_cleaning(bad):
    frame, days = fixture()
    if bad == 'duplicate':
        frame = pd.concat([frame, frame.iloc[:1]])
    elif bad == 'nan':
        frame.loc[0, 'adv20_usd'] = np.nan
    elif bad == 'negative':
        frame.loc[0, 'market_cap_usd'] = -1
    elif bad == 'missing_date':
        frame = frame.loc[~((frame.market == 'US') & (frame.date == days[0]))]
    else:
        days = days[::-1]
    with pytest.raises(ValueError):
        run(frame, days)


def test_common_currency_scale_cancels_and_dates_have_equal_weight():
    frame, days = fixture()
    original = run(frame, days)[0]
    # Scaling both money quantities inside a fixed cell changes traded-value
    # levels but must not change intensity or the market-state reference.
    changed = frame.copy()
    low = changed.symbol.str.endswith('0')
    changed.loc[low, 'adv20_usd'] *= 2
    changed.loc[low, 'market_cap_usd'] *= 2
    scaled = run(changed, days)[0]
    for field in ['median_intensity_bp', 'benchmark_intensity_bp',
                  'excess_intensity_bp', 'state']:
        assert original[field].tolist() == scaled[field].tolist()
    assert scaled.loc[scaled.adv_bucket == 1, 'median_adv20_usd'].eq(2e6).all()
    f = pd.DataFrame({'market':['US']*3, 'adv_bucket':[1]*3,
                      'date':days[:3], 'state':['middle']*3,
                      'median_intensity_bp':[1., 2., 100.],
                      'median_adv20_usd':[1e6]*3, 'excess_intensity_bp':[0.]*3,
                      'n':[1000, 1, 1]})
    s = module().summarize_activity(f)
    row = s.loc[(s.period == 'pooled') & (s.state == 'all')].iloc[0]
    assert row.intensity_p50_bp == 2.
