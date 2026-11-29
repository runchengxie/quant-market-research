"""A formation-only reconstructed eligibility counterfactual; not PIT certified."""
import argparse
import json
from pathlib import Path

import pandas as pd

from market_research.smallcap_target_support import build_target_support
from run_smallcap_admission import sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--panel',type=Path,required=True)
    p.add_argument('--member-flags',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    out=a.output.resolve()
    repo=Path(__file__).resolve().parents[1]
    if out==repo or repo in out.parents:
        raise ValueError('external output required')
    out.mkdir(parents=True,exist_ok=False)
    input_hashes={str(f):sha(f) for f in [a.panel,a.member_flags]}
    source=pd.read_parquet(a.panel)
    f=pd.read_parquet(a.member_flags)
    # The full-universe benchmark contains every finite raw-score member.
    f=f.query("scope=='all' and arm=='benchmark'").copy()
    if f.duplicated(['date','symbol']).any():
        raise ValueError('duplicate formation flags')
    reject=['formation_quote_missing','formation_status_unknown','formation_st',
            'formation_list_date_unknown','prelisting','instrument_missing','observed_delisted']
    f['formation_eligible']=~f[reject].any(axis=1)
    f['trade_date']=pd.to_datetime(f.date,format='%Y%m%d')
    source=source.merge(f[['trade_date','symbol','formation_eligible']],
                        on=['trade_date','symbol'],how='left',validate='one_to_one')
    targets,support,metrics=build_target_support(source,eligibility_column='formation_eligible')
    targets.to_parquet(out/'targets.private.parquet',index=False)
    support.to_csv(out/'support.csv',index=False)
    metrics.to_csv(out/'formation-metrics.csv',index=False)
    numeric=[c for c in metrics if c not in ['date','scope','arm']]
    metrics.groupby(['scope','arm'])[numeric].mean().reset_index().to_csv(out/'summary.csv',index=False)
    if any(sha(Path(f))!=h for f,h in input_hashes.items()):
        raise ValueError('input changed during read')
    result={'schema':'smallcap.reconstructed-targets.v1','input_panel_sha256':sha(a.panel),
            'formation_flags_sha256':sha(a.member_flags),
            'formations':int(targets.date.nunique()),'groups':int(metrics.shape[0]),
            'historical_eligibility_certified':False,'returns_computed':False,
            'used_future_price_availability':False,
            'cohort_policy':'original size cohorts retained before formation-only mask',
            'reject_flags':reject,'outputs':{f.name:sha(f) for f in out.iterdir() if f.is_file()}}
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    print(metrics.groupby(['scope','arm'])[['selected_count','target_change_half_l1']].mean().to_string())


if __name__=='__main__':
    main()
