"""Matched target demand and lagged-volume proxies, never executable capacity."""
from __future__ import annotations

import numpy as np
import pandas as pd


def select_target(frame, k, gamma, buffer, previous):
    if (not isinstance(k,int) or k<1 or gamma not in [0,.5,1] or buffer not in [1,1.5]
            or frame.symbol.isna().any() or frame.symbol.duplicated().any()
            or not np.isfinite(frame.score).all()):
        raise ValueError('invalid target input or specification')
    ranked=frame.sort_values(['score','symbol'],ascending=[False,True])
    retained=[s for s in ranked.head(int(np.ceil(k*buffer))).symbol if s in previous][:k]
    chosen=retained+[s for s in ranked.symbol if s not in retained][:max(k-len(retained),0)]
    selected=ranked[ranked.symbol.isin(chosen)]
    n=len(selected)
    w=(np.arange(n,0,-1,dtype=float)/n)**gamma if n else np.array([])
    return pd.Series(w/w.sum() if n else w,index=selected.symbol,dtype=float)


def compare_targets(panel, *, counts=(10,30,50,100,150,300,400),gammas=(0,.5,1),buffers=(1,1.5)):
    d=panel.copy()
    if d.empty or d[['date','symbol']].isna().any().any() or d.duplicated(['date','symbol']).any():
        raise ValueError('invalid comparison keys')
    if np.isinf(d[['raw','residual']]).any().any():
        raise ValueError('infinite signals')
    previous={}
    rows=[]
    for date,group in d.groupby('date',sort=True):
        common=group.dropna(subset=['raw','residual'])
        adv=common.set_index('symbol').adv20_cny
        for signal in ['raw','residual']:
            for k in counts:
                for gamma in gammas:
                    for buffer in buffers:
                        key=(signal,k,gamma,buffer)
                        before=previous.get(key)
                        w=select_target(common[['symbol',signal]].rename(columns={signal:'score'}),k,gamma,buffer,[] if before is None else before.index)
                        if w.empty:
                            previous.pop(key,None)
                            continue
                        previous[key]=w
                        a=adv.reindex(w.index)
                        valid=np.isfinite(a)&a.gt(0)
                        row=dict(date=str(date),signal=signal,k=k,gamma=gamma,buffer=buffer,
                            common_names=len(common),selected_names=len(w),shortfall=len(w)<k,
                            effective_holdings=1/float((w*w).sum()),max_weight=float(w.max()),
                            target_half_l1=np.nan if before is None else float(w.subtract(before,fill_value=0).abs().sum()/2),
                            adv_coverage_weight=float(w[valid].sum()))
                        for capital,label in [(1e6,'1m'),(1e7,'10m'),(1e8,'100m')]:
                            for participation,p in [(.01,'1pct'),(.03,'3pct'),(.05,'5pct')]:
                                ratio=capital*w[valid]/(participation*a[valid])
                                row[f'position_budget_ratio_{label}_{p}']=float(ratio.max()) if len(ratio) else np.nan
                        rows.append(row)
    return pd.DataFrame(rows)


def lagged_adv(con):
    """Registered requests/calendar/quotes; amount in thousand CNY. Missing stays unknown."""
    if con.execute('SELECT count(*) FROM (SELECT date,symbol FROM requests GROUP BY ALL HAVING count(*)>1)').fetchall()[0][0]:
        raise ValueError('duplicate request keys')
    if con.execute('SELECT count(*) FROM requests r ANTI JOIN calendar c ON r.date=c.date').fetchall()[0][0]:
        raise ValueError('request date outside calendar')
    if con.execute('SELECT count(*) FROM (SELECT date,symbol FROM quotes GROUP BY ALL HAVING count(*)>1)').fetchall()[0][0]:
        raise ValueError('duplicate quote keys')
    if con.execute('SELECT count(*)-count(DISTINCT date) FROM calendar').fetchall()[0][0]:
        raise ValueError('duplicate calendar dates')
    return con.execute('''WITH support AS (
      SELECT r.date,r.symbol,count(q.amount) FILTER(WHERE isfinite(q.amount) AND q.amount>=0) valid_sessions,
      avg(q.amount)*1000 mean_amount
      FROM requests r JOIN calendar f ON f.date=r.date
      LEFT JOIN calendar h ON h.session>=f.session-20 AND h.session<f.session
      LEFT JOIN quotes q ON q.symbol=r.symbol AND q.date=h.date
      GROUP BY r.date,r.symbol)
      SELECT date,symbol,valid_sessions,
        CASE WHEN valid_sessions=20 AND mean_amount>0 THEN mean_amount ELSE NULL END adv20_cny
      FROM support ORDER BY date,symbol''').fetchdf()


def require_contiguous_support(formations, supported):
    """Allow unsupported warmup/tail, reject an interior gap before target changes."""
    actual=set(supported)
    if not actual:
        raise ValueError('no supported formations')
    expected={d for d in formations if min(actual)<=d<=max(actual)}
    if actual!=expected:
        raise ValueError('unsupported interior formation; target transitions cannot bridge')
