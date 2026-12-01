"""Retrospective average-traded-value/capitalization intensity, never share turnover."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .liquidity_rebuild import _identifier


MARKETS = ('A-share', 'US')
STATES = ('all', 'low', 'middle', 'high', 'unknown')


def classify_rank(rank):
    return 'low' if rank < .2 else 'high' if rank >= .8 else 'middle'


def activity_states(values):
    values = np.asarray(values, dtype=float)
    states = []
    for i, value in enumerate(values):
        past = values[max(0, i - 126):i]
        if len(past) != 126 or not np.isfinite(past).all() or not np.isfinite(value):
            states.append('unknown')
        else:
            rank = (np.count_nonzero(past < value) + .5 * np.count_nonzero(past == value)) / 126
            states.append(classify_rank(rank))
    return states


def summarize_activity(daily):
    records = []
    years = sorted({str(d.year) for d in daily.date})
    for (market, bucket), group in daily.groupby(['market', 'adv_bucket'], sort=True):
        for period in ['pooled', *years]:
            dates = group if period == 'pooled' else group.loc[
                group.date.map(lambda d: str(d.year)) == period]
            for state in STATES:
                part = dates if state == 'all' else dates.loc[dates.state == state]
                row = dict(market=market, adv_bucket=int(bucket), period=period,
                           state=state, dates=len(part))
                for field, label in [('median_intensity_bp', 'intensity'),
                                     ('median_adv20_usd', 'adv20'),
                                     ('excess_intensity_bp', 'excess')]:
                    for q, suffix in [(.1, 'p10'), (.5, 'p50'), (.9, 'p90')]:
                        unit = 'usd' if label == 'adv20' else 'bp'
                        row[f'{label}_{suffix}_{unit}'] = (
                            float(part[field].quantile(q, interpolation='linear'))
                            if len(part) else None)
                if 'n' in part:
                    row['min_daily_identifiers'] = int(part.n.min()) if len(part) else None
                    row['median_daily_identifiers'] = float(part.n.median()) if len(part) else None
                records.append(row)
    return pd.DataFrame(records)


def build_activity(con, source, common_dates):
    source = _identifier(source)
    days = list(common_dates)
    if not days or days != sorted(set(days)):
        raise ValueError('frozen calendar must be nonempty, unique and ordered')
    schema = {row[0]: row[1] for row in con.execute(f'DESCRIBE {source}').fetchall()}
    if schema.get('eligible') != 'BOOLEAN':
        raise ValueError('boolean eligibility required')
    con.register('_activity_calendar_input', pd.DataFrame({'date': days}))
    con.execute(f'''CREATE OR REPLACE TEMP VIEW activity_input AS
        SELECT f.market,f.symbol,f.date,f.eligible,f.market_cap_usd,f.adv20_usd
        FROM {source} f JOIN _activity_calendar_input c USING(date)''')
    if con.execute('''SELECT count(*) FROM activity_input WHERE market IS NULL OR
        market NOT IN ('US','A-share') OR symbol IS NULL OR trim(symbol)='' OR
        date IS NULL OR eligible IS NULL''').fetchone()[0]:
        raise ValueError('invalid feature keys')
    if con.execute('''SELECT count(*) FROM (SELECT market,symbol,date FROM activity_input
        GROUP BY ALL HAVING count(*)>1)''').fetchone()[0]:
        raise ValueError('duplicate feature keys')
    if con.execute('''SELECT count(*) FROM activity_input WHERE eligible AND
        (market_cap_usd IS NULL OR NOT isfinite(market_cap_usd) OR market_cap_usd<=0 OR
        adv20_usd IS NULL OR NOT isfinite(adv20_usd) OR adv20_usd<0 OR
        NOT isfinite(adv20_usd/market_cap_usd*10000))''').fetchone()[0]:
        raise ValueError('invalid eligible intensity inputs')
    con.execute('''CREATE OR REPLACE TEMP VIEW activity_eligible AS SELECT *,
        adv20_usd/market_cap_usd*10000 intensity_bp FROM activity_input WHERE eligible''')
    benchmark = con.execute('''SELECT market,date,count(*) n_total,
        median(intensity_bp) benchmark_intensity_bp FROM activity_eligible
        GROUP BY ALL ORDER BY market,date''').fetchdf()
    if len(benchmark) != 2 * len(days) or set(benchmark.market) != set(MARKETS):
        raise ValueError('missing market benchmark date on frozen calendar')
    benchmark['date'] = pd.to_datetime(benchmark.date).dt.date
    benchmark['state'] = benchmark.groupby('market', sort=False)[
        'benchmark_intensity_bp'].transform(lambda x: activity_states(x.to_numpy()))
    daily = con.execute('''SELECT market,date,
        CASE WHEN adv20_usd>=10000000 THEN 2 ELSE 1 END adv_bucket,
        count(*) n,median(intensity_bp) median_intensity_bp,
        median(adv20_usd) median_adv20_usd FROM activity_eligible
        WHERE market_cap_usd>=100000000 AND market_cap_usd<1000000000
        AND adv20_usd>=1000000 GROUP BY ALL ORDER BY market,adv_bucket,date''').fetchdf()
    daily['date'] = pd.to_datetime(daily.date).dt.date
    if len(daily) != 4 * len(days):
        raise ValueError('frozen two-cell membership no longer persistent')
    daily = daily.merge(benchmark, on=['market', 'date'], validate='many_to_one')
    daily['excess_intensity_bp'] = daily.median_intensity_bp - daily.benchmark_intensity_bp
    daily = daily.sort_values(['market', 'adv_bucket', 'date']).reset_index(drop=True)
    paired = daily.pivot(index=['date', 'adv_bucket'], columns='market',
                         values='median_intensity_bp').reset_index()
    paired['us_minus_a_bp'] = paired['US'] - paired['A-share']
    return daily, benchmark, summarize_activity(daily), paired
