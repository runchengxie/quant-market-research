"""Freeze published data references and audit every retained target member."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import duckdb
import pandas as pd
import yaml

from market_research.smallcap_admission import audit_targets


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):
            h.update(b)
    return h.hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--targets',type=Path,required=True)
    p.add_argument('--asset-index',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    out=a.output.resolve()
    repo=Path(__file__).resolve().parents[1]
    if out==repo or repo in out.parents:
        raise ValueError('output must be outside source checkout')
    out.mkdir(parents=True,exist_ok=False)
    scratch=out/'duckdb-scratch'
    scratch.mkdir()
    index_bytes=a.asset_index.read_bytes()
    index=json.loads(index_bytes)
    (out/'source-index.private.json').write_bytes(index_bytes)
    assets=index['assets']
    paths={k:Path(assets[k]['resolved_path']).resolve() for k in
           ['daily_clean','trade_cal','instruments']}
    manifest=paths['daily_clean']/'manifest.yml'
    clean=yaml.safe_load(manifest.read_text())
    if clean.get('status')!='completed' or clean.get('schema_version')!='tushare.a_share.daily_clean.v2':
        raise ValueError('completed v2 clean daily release required')
    st=Path(clean['inputs']['st_history_file']).resolve()
    st_receipt=st.with_suffix('.receipt.json')
    tracked={'targets':a.targets,'calendar':paths['trade_cal'],'instruments':paths['instruments'],
             'clean_manifest':manifest,'st_receipt':st_receipt,'st_history':st}
    fingerprints={k:sha(v) for k,v in tracked.items()}
    target=pd.read_parquet(a.targets)
    cal=pd.read_parquet(paths['trade_cal'])
    sessions=sorted(cal.loc[cal.exchange.eq('SSE')&cal.is_open.eq(1),'cal_date'].astype(str).unique())
    dates=pd.to_datetime(target.date).dt.strftime('%Y%m%d').unique()
    next_day=dict(zip(sessions[:-1],sessions[1:]))
    requested=sorted(set(dates)|{next_day[d] for d in dates if d in next_day})
    query_dates=pd.DataFrame({'day':requested})
    fields='ts_code,trade_date,open,close,adj_open,adj_close,amount,is_st,st_available_from,is_suspended,list_date,up_limit,down_limit'
    files=sorted((paths['daily_clean']/'data').glob('*.parquet'))
    # Immutable file-byte identities are checked around the actual read.
    leaf_hashes={str(f):sha(f) for f in files}
    con=duckdb.connect()
    try:
        con.execute("SET memory_limit='512MB'")
        con.execute('SET threads=2')
        con.execute('SET temp_directory=?',[str(scratch)])
        con.register('wanted_dates',query_dates)
        quotes=con.execute(f'SELECT {fields} FROM read_parquet(?) WHERE trade_date IN (SELECT day FROM wanted_dates)',
                           [[str(f) for f in files]]).fetchdf()
    finally:
        con.close()
    detail,groups=audit_targets(target,quotes,pd.read_parquet(paths['instruments']),sessions)
    if any(sha(v)!=fingerprints[k] for k,v in tracked.items()) or any(sha(f)!=h for f,h in leaf_hashes.items()):
        raise ValueError('consumed source changed during audit')
    detail.to_parquet(out/'member-flags.private.parquet',index=False)
    groups.to_csv(out/'group-admission.csv',index=False)
    numeric=[c for c in groups if c not in ['date','scope','arm']]
    g=groups.groupby(['scope','arm'])[numeric]
    summary=g.mean().join(g.count().add_suffix('_valid_groups')).reset_index()
    summary.to_csv(out/'summary.csv',index=False)
    receipt=json.loads(st_receipt.read_text())
    capabilities={}
    for key in ['pit_fundamentals','industry_changes','universe_by_date','namechange']:
        v=assets.get(key,{})
        capabilities[key]={'available':v.get('availability')=='available',
                           'schema':v.get('manifest',{}).get('schema_version'),
                           'certified_for_this_experiment':False}
    capabilities['corporate_actions']={'in_current_index':any(k in assets for k in ['dividend','corporate_actions']),
                                      'complete_entitlements_certified':False}
    result={'schema':'smallcap.admission.v1','source_hashes':fingerprints,
            'runner_sha256':sha(Path(__file__)),
            'implementation_sha256':sha(repo/'src/market_research/smallcap_admission.py'),
            'source_index_sha256':hashlib.sha256(index_bytes).hexdigest(),
            'daily_leaf_inventory_sha256':hashlib.sha256(json.dumps({Path(k).name:v for k,v in leaf_hashes.items()},sort_keys=True).encode()).hexdigest(),
            'daily_files':len(files),'target_rows':len(target),'quote_rows':len(quotes),
            'groups':len(groups),'censored_groups':int(groups.censored.sum()),
            'interval_groups':int((~groups.censored).sum()),
            'complete_price_groups':int(groups.price_pair_complete.sum()),
            'returns_computed':False,'orders_simulated':False,'historical_eligibility_certified':False,
            'raw_share_ledger_admitted':False,'source_revision_safe':receipt.get('revision_safe'),
            'source_pit_class':receipt.get('pit_class'),'capabilities':capabilities,
            'outputs':{f.name:sha(f) for f in sorted(out.glob('*')) if f.is_file()}}
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    (out/'source-locators.private.json').write_text(json.dumps(
        {'paths':{k:str(v) for k,v in tracked.items()},'daily_files':leaf_hashes},indent=2)+'\n')
    if not any(scratch.iterdir()):
        scratch.rmdir()
    print(json.dumps({k:result[k] for k in ['target_rows','groups','censored_groups','complete_price_groups']}))


if __name__=='__main__':
    main()
