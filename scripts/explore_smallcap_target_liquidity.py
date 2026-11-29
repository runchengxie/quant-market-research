"""Run matched target and strictly lagged volume diagnostics; external outputs only."""
import argparse
import hashlib
import json
from pathlib import Path

import duckdb
import pandas as pd

from market_research.smallcap_target_liquidity import compare_targets, lagged_adv, require_contiguous_support
from run_smallcap_admission import sha

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--panel',type=Path,required=True)
p.add_argument('--source-locators',type=Path,required=True)
p.add_argument('--member-flags',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
repo=Path(__file__).resolve().parents[1]
if a.output.resolve().is_relative_to(repo) or a.output.exists():
    raise ValueError('new external output required')
a.output.mkdir(parents=True)
loc=json.loads(a.source_locators.read_text())
files=[a.panel,a.source_locators,a.member_flags,Path(loc['paths']['calendar']),*map(Path,loc['daily_files'])]
before={str(f):sha(f) for f in files}
if any(before[f]!=h for f,h in loc['daily_files'].items()):
    raise ValueError('daily source differs from frozen admission')
d=pd.read_parquet(a.panel)
d['date']=pd.to_datetime(d.trade_date)
# Original archive size cohorts precede eligibility and common-score filtering.
d=d.sort_values(['date','symbol'])
d=d[d.groupby('date').size_score.rank(method='first',pct=True).le(.2)].copy()
archive_dates=sorted(d.date.unique())
f=pd.read_parquet(a.member_flags).query("scope=='all' and arm=='benchmark'")
f['date']=pd.to_datetime(f.date,format='%Y%m%d')
reject=['formation_quote_missing','formation_status_unknown','formation_st','formation_list_date_unknown','prelisting','instrument_missing','observed_delisted']
f['eligible']=~f[reject].any(axis=1)
d=d.merge(f[['date','symbol','eligible']],on=['date','symbol'],how='left',validate='one_to_one')
d=d[d.eligible.eq(True)].copy()
d['raw']=d.signal_low_turnover
d['residual']=d.signal_low_turnover_residual_size_lowvol_liquidity_returns
d=d.dropna(subset=['raw','residual'])
require_contiguous_support(archive_dates,d.date.unique())
requests=d[['date','symbol']].drop_duplicates()
calendar=pd.read_parquet(loc['paths']['calendar'])
calendar=calendar[calendar.exchange.eq('SSE')&calendar.is_open.eq(1)][['cal_date']].drop_duplicates().sort_values('cal_date')
calendar['date']=pd.to_datetime(calendar.cal_date.astype(str),format='%Y%m%d')
calendar['session']=range(len(calendar))
c=duckdb.connect()
scratch=a.output/'duckdb-scratch'
scratch.mkdir()
c.execute('SET temp_directory=?',[str(scratch)])
c.execute("SET memory_limit='512MB'")
c.execute('SET threads=2')
c.register('requests',requests)
c.register('calendar',calendar[['date','session']])
c.read_parquet(list(loc['daily_files'])).create_view('raw_quotes')
c.execute("CREATE VIEW quotes AS SELECT strptime(replace(trade_date,'-',''),'%Y%m%d')::DATE date,ts_code symbol,amount FROM raw_quotes")
adv=lagged_adv(c)
c.close()
d=d.merge(adv[['date','symbol','adv20_cny']],on=['date','symbol'],validate='one_to_one')
metrics=compare_targets(d[['date','symbol','raw','residual','adv20_cny']])
metrics.to_csv(a.output/'formation-metrics.csv',index=False)
numeric=[x for x in metrics if x not in ['date','signal','k','gamma','buffer']]
g=metrics.groupby(['signal','k','gamma','buffer'])[numeric]
summary=g.mean().join(g.count().add_suffix('_valid_dates')).reset_index()
summary.to_csv(a.output/'summary.csv',index=False)
if any(sha(Path(f))!=h for f,h in before.items()):
    raise ValueError('input changed during run')
receipt={'schema':'smallcap.target-liquidity.v1','formations':int(metrics.date.nunique()),'groups':len(metrics),
    'formation_min':str(d.date.min().date()),'formation_max':str(d.date.max().date()),
    'scope':'original smallest20pct then formation-only observed eligibility and common raw/residual finite support',
    'historical_eligibility_certified':False,'returns_computed':False,'execution_simulated':False,
    'amount_input_unit':'thousand_cny','adv_sessions':20,'formation_session_excluded':True,
    'ratio_definition':'max_i [capital * weight_i / (participation * adv20_cny_i)] over known positive ADV only; not capacity',
    'input_inventory_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),
    'runner_sha256':sha(Path(__file__)),'implementation_sha256':sha(repo/'src/market_research/smallcap_target_liquidity.py'),
    'outputs':{f.name:sha(f) for f in a.output.iterdir() if f.is_file()}}
(a.output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
(a.output/'inputs.private.json').write_text(json.dumps(before,indent=2)+'\n')
if not any(scratch.iterdir()):
    scratch.rmdir()
print(json.dumps(receipt))
