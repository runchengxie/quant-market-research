"""Audit ROE metadata coverage under two explicit availability conventions."""
import argparse
import hashlib
import json
from pathlib import Path

import duckdb
import pandas as pd

from market_research.smallcap_financial_support import query_support
from run_smallcap_admission import sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--targets',type=Path,required=True)
    p.add_argument('--financial-root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    out=a.output.resolve()
    repo=Path(__file__).resolve().parents[1]
    if out==repo or repo in out.parents:
        raise ValueError('external output required')
    out.mkdir(parents=True,exist_ok=False)
    input_hashes={str(f):sha(f) for f in [a.targets]}
    files=sorted((a.financial_root/'data').rglob('*.parquet'))
    fingerprints={str(f):sha(f) for f in files}
    target=pd.read_parquet(a.targets)
    requests=target[['date','symbol']].drop_duplicates()
    scratch=out/'duckdb-scratch'
    scratch.mkdir()
    con=duckdb.connect()
    con.execute('SET temp_directory=?',[str(scratch)])
    try:
        con.execute("SET memory_limit='512MB'")
        con.execute('SET threads=2')
        con.register('requests',requests)
        con.read_parquet([str(f) for f in files]).create_view('raw_financials')
        con.execute("""CREATE VIEW financials AS SELECT symbol,roe,
          try_strptime(substr(replace(CAST(disclosure_date AS VARCHAR),'-',''),1,8),'%Y%m%d')::DATE disclosure_date,
          try_strptime(substr(replace(CAST(_source_bundle_available_date AS VARCHAR),'-',''),1,8),'%Y%m%d')::DATE bundle_available_date
          FROM raw_financials WHERE roe IS NOT NULL AND isfinite(roe)""")
        support=query_support(con)
        extent=con.execute('SELECT min(bundle_available_date),max(bundle_available_date),count(*) FROM financials').fetchone()
    finally:
        con.close()
    if any(sha(f)!=h for f,h in fingerprints.items()):
        raise ValueError('financial input changed')
    joined=target.merge(support,on=['date','symbol'],validate='many_to_one',how='left')
    if joined[['disclosure_only','observed_vintage']].isna().any().any():
        raise ValueError('support join lost targets')
    rows=[]
    for keys,g in joined.groupby(['date','scope','arm']):
        rows.append(dict(zip(['date','scope','arm'],keys))|{
            f+'_weight':float(g.loc[g[f],'weight'].sum()) for f in ['disclosure_only','observed_vintage']})
    pd.DataFrame(rows).to_csv(out/'group-support.csv',index=False)
    summary=pd.DataFrame(rows).groupby(['scope','arm'])[['disclosure_only_weight','observed_vintage_weight']].mean().reset_index()
    summary.to_csv(out/'summary.csv',index=False)
    if any(sha(Path(f))!=h for f,h in input_hashes.items()):
        raise ValueError('input changed during read')
    receipt={'schema':'smallcap.financial-support.v1','target_sha256':sha(a.targets),
        'runner_sha256':sha(Path(__file__)),
        'implementation_sha256':sha(repo/'src/market_research/smallcap_financial_support.py'),
        'input_inventory_sha256':hashlib.sha256(json.dumps({str(Path(k).relative_to(a.financial_root)):v for k,v in fingerprints.items()},sort_keys=True).encode()).hexdigest(),
        'bundle_available_start':str(extent[0]),'bundle_available_end':str(extent[1]),
        'finite_roe_rows':extent[2], 'freshness_days':550,'source_dates':len(requests.date.unique()),
        'returns_computed':False,'financial_factors_admitted':False,
        'outputs':{f.name:sha(f) for f in out.iterdir() if f.is_file()}}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (out/'source-files.private.json').write_text(json.dumps(fingerprints,indent=2)+'\n')
    if not any(scratch.iterdir()):
        scratch.rmdir()
    print(summary.to_string(index=False))


if __name__=='__main__':
    main()
