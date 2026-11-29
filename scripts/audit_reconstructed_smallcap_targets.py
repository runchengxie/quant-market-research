"""Reweight frozen member observations after a formation-only target revision."""
import argparse
import json
from pathlib import Path

import pandas as pd

from market_research.smallcap_admission import FLAGS, summarize_flags
from run_smallcap_admission import sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--targets',type=Path,required=True)
    p.add_argument('--member-flags',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    out=a.output.resolve()
    repo=Path(__file__).resolve().parents[1]
    if out==repo or repo in out.parents:
        raise ValueError('external output required')
    out.mkdir(parents=True,exist_ok=False)
    input_hashes={str(f):sha(f) for f in [a.targets,a.member_flags]}
    t=pd.read_parquet(a.targets)
    t['date']=pd.to_datetime(t.date).dt.strftime('%Y%m%d')
    f=pd.read_parquet(a.member_flags).query("scope=='all' and arm=='benchmark'")
    observation=['date','symbol','entry_date','exit_date','censored',*FLAGS]
    detail=t.merge(f[observation],on=['date','symbol'],how='left',validate='many_to_one',indicator=True)
    if not detail['_merge'].eq('both').all():
        raise ValueError('target missing a frozen source observation')
    g=summarize_flags(detail)
    g.to_csv(out/'group-admission.csv',index=False)
    numeric=[c for c in g if c not in ['date','scope','arm']]
    grouped=g.groupby(['scope','arm'])[numeric]
    grouped.mean().join(grouped.count().add_suffix('_valid_groups')).reset_index().to_csv(out/'summary.csv',index=False)
    if any(sha(Path(f))!=h for f,h in input_hashes.items()):
        raise ValueError('input changed during read')
    (out/'receipt.json').write_text(json.dumps({'schema':'smallcap.reweighted-admission.v1',
      'target_sha256':sha(a.targets),'member_flags_sha256':sha(a.member_flags),
      'groups':len(g),'censored_groups':int(g.censored.sum()),
      'complete_price_groups':int(g.price_pair_complete.sum()),'returns_computed':False,
      'historical_eligibility_certified':False,'raw_share_ledger_admitted':False,
      'outputs':{f.name:sha(f) for f in out.iterdir() if f.is_file()}},indent=2)+'\n')


if __name__=='__main__':
    main()
