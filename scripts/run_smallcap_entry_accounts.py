"""Independent raw-price entry-day paper accounts; no continuous/net strategy replay."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys

import duckdb
import pandas as pd

from market_research.smallcap_entry_requests import entry_requests, positive, quote_lookup, verify_projection
from run_smallcap_admission import sha

p=argparse.ArgumentParser(description=__doc__)
for name in ['targets','source-locators','engine-root','output']:
    p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args()
repo=Path(__file__).resolve().parents[1]
if a.output.exists() or a.output.resolve().is_relative_to(repo):
    raise ValueError('new external output required')
a.output.mkdir(parents=True)
revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=a.engine_root,text=True).strip()
if subprocess.check_output(['git','status','--porcelain'],cwd=a.engine_root,text=True).strip():
    raise ValueError('provider source must be clean')
roots=[a.engine_root/'packages/core/src',a.engine_root/'packages/python-sdk/src']
provider_files=[f for root in roots for f in sorted(root.rglob('*.py'))]
for root in roots:
    sys.path.insert(0,str(root))
loc=json.loads(a.source_locators.read_text())
files=[a.targets,a.source_locators,Path(loc['paths']['calendar']),*map(Path,loc['daily_files']),*provider_files]
before={str(f):sha(f) for f in files}
engine=importlib.import_module('quant_backtest_core.backtest.paper_account')
if any(before[f]!=h for f,h in loc['daily_files'].items()):
    raise ValueError('daily source differs from frozen admission')
t=pd.read_parquet(a.targets).query("scope=='smallest_20pct'").copy()
if t.duplicated(['date','arm','symbol']).any():
    raise ValueError('duplicate targets')
t['date']=pd.to_datetime(t.date).dt.strftime('%Y%m%d')
cal=pd.read_parquet(loc['paths']['calendar'])
days=sorted(cal.loc[cal.exchange.eq('SSE')&cal.is_open.eq(1),'cal_date'].astype(str).unique())
entry={d:days[days.index(d)+1] for d in t.date.unique()}
requests=t[['date','symbol']].drop_duplicates().copy()
requests['entry_date']=requests.date.map(entry)
c=duckdb.connect()
c.execute("SET memory_limit='512MB'")
c.execute('SET threads=2')
scratch=a.output/'duckdb-scratch'
scratch.mkdir()
c.execute('SET temp_directory=?',[str(scratch)])
c.register('requests',requests)
c.read_parquet(list(loc['daily_files'])).create_view('daily')
q=c.execute("SELECT r.entry_date,r.symbol,d.ts_code source_symbol,d.open,d.close,d.amount,d.is_suspended,d.up_limit FROM requests r LEFT JOIN daily d ON d.ts_code=r.symbol AND replace(d.trade_date,'-','')=r.entry_date").fetchdf()
c.close()
quotes=quote_lookup(q)
rows=[]
orders=[]
checks=[]
for (date,arm),g in t.groupby(['date','arm']):
    day=entry[date]
    at=pd.Timestamp(day+' 09:30',tz='Asia/Shanghai')
    opening=at-pd.Timedelta(minutes=1)
    close=pd.Timestamp(day+' 15:00',tz='Asia/Shanghai')
    for fee in [0.,10.]:
        req=entry_requests(g.set_index('symbol').weight.to_dict(),quotes[day],1e7,fee)
        filled=[x for x in req if x['reason'] is None]
        state=engine.PaperState(opening,1e7,{}, {})
        def project(state,time,marks,fills=()):
            return engine.project_paper_account(state,as_of=time,marks={s:engine.Observed(v,time) for s,v in marks.items()},borrow_rates={},locate_quantities={},financing_rate=engine.Observed(0.,state.as_of),financing_basis='cash',margin=engine.HouseMargin(1.,1.,1.),max_age=pd.Timedelta(days=1),fills=fills)
        buy=project(state,at,{x['symbol']:x['price'] for x in filled},[engine.PaperFill(x['symbol'],x['quantity'],x['price'],at,x['fee']) for x in filled])
        expected_quantities={x['symbol']:x['quantity'] for x in filled}
        audit=verify_projection(expected_quantities,sum(x['fee'] for x in filled),buy)
        missing=[s for s in buy.state.quantities if not positive(quotes[day][s].get('close'))]
        end=None if missing else project(buy.state,close,{s:quotes[day][s]['close'] for s in buy.state.quantities})
        # Independent arithmetic oracle; never substituted as financial owner output.
        cash=1e7-sum(x['quantity']*x['price']+x['fee'] for x in filled)
        cash_error=abs(cash-buy.state.cash)
        nav_error=abs(end.nav-(cash+sum(x['quantity']*quotes[day][x['symbol']]['close'] for x in filled))) if end else None
        if cash_error>1e-6 or (nav_error is not None and nav_error>1e-6):
            raise AssertionError('independent account reconciliation failed')
        close_audit=verify_projection(expected_quantities,0.,end) if end else dict(quantity_error=0.,fee_error=0.)
        checks.append(dict(cash_error=cash_error,nav_error=nav_error,quantity_error=max(audit['quantity_error'],close_audit['quantity_error']),fee_error=max(audit['fee_error'],close_audit['fee_error'])))
        rows.append(dict(date=date,arm=arm,fee_bps=fee,target_names=len(req),filled_names=len(filled),failed_weight=sum(x['weight'] for x in req if x['reason']),cash_fraction=buy.state.cash/1e7,fill_fees=buy.fill_fees,held_names=len(buy.state.quantities),unresolved_marks=len(missing),close_projection_complete=end is not None,paper_only=True,executable=False))
        for x in req:
            orders.append(dict(date=date,entry_date=day,arm=arm,fee_bps=fee,**x))
pd.DataFrame(rows).to_csv(a.output/'account-diagnostics.csv',index=False)
pd.DataFrame(orders).to_parquet(a.output/'supplied-fills.private.parquet',index=False)
summary=pd.DataFrame(rows).groupby(['arm','fee_bps']).mean(numeric_only=True).reset_index()
summary.to_csv(a.output/'summary.csv',index=False)
if any(sha(Path(f))!=h for f,h in before.items()) or subprocess.check_output(['git','rev-parse','HEAD'],cwd=a.engine_root,text=True).strip()!=revision:
    raise ValueError('source changed during run')
receipt={'schema':'smallcap.entry-day-paper-account.v1','provider_revision':revision,'provider_mode':'clean source core+SDK, not installed release admission','formations':int(t.date.nunique()),'accounts':len(rows),'capital_cny':1e7,'fee_bps_scenarios':[0,10],'max_quantity_error':max(x['quantity_error'] for x in checks),'max_fee_error':max(x['fee_error'] for x in checks),'max_cash_error':max(x['cash_error'] for x in checks),'max_nav_error':max(x['nav_error'] or 0 for x in checks),'complete_close_accounts':sum(x['close_projection_complete'] for x in rows),'historical_eligibility_certified':False,'executable':False,'continuous_strategy_returns_computed':False,'fractional_shares':True,'quote_gates':'observed daily open/suspension/upper-limit and ex-post amount support; not09:30arrival certification','input_inventory_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest(),'runner_sha256':sha(Path(__file__)),'adapter_sha256':sha(repo/'src/market_research/smallcap_entry_requests.py'),'outputs':{f.name:sha(f) for f in a.output.iterdir() if f.is_file()}}
(a.output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
(a.output/'inputs.private.json').write_text(json.dumps(before,indent=2)+'\n')
if not any(scratch.iterdir()):
    scratch.rmdir()
print(json.dumps(receipt))
