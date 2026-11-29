"""Frozen-target input diagnostics, not an execution simulator or return model."""
from __future__ import annotations

import numpy as np
import pandas as pd

FLAGS = ('formation_quote_missing', 'formation_status_unknown', 'formation_st',
         'st_availability_unresolved', 'formation_list_date_unknown', 'prelisting',
         'instrument_missing', 'observed_delisted', 'entry_missing', 'exit_missing',
         'adjusted_pair_missing', 'entry_suspended', 'entry_suspension_unknown',
         'entry_amount_unavailable', 'entry_limit_unknown', 'entry_open_at_up_limit')


def codes(values):
    return pd.to_datetime(values.astype('string').str.slice(0,10).str.replace('-', ''),
                          format='%Y%m%d', errors='coerce').dt.strftime('%Y%m%d')


def audit_targets(targets, quotes, instruments, calendar):
    keys = ['date', 'scope', 'arm', 'symbol']
    if set(keys + ['weight']) - set(targets):
        raise ValueError('missing target fields')
    t = targets[keys + ['weight']].copy()
    t['date'] = codes(t.date)
    if t.empty or t[keys].isna().any().any() or t.duplicated(keys).any():
        raise ValueError('missing or duplicate target keys')
    t['weight'] = pd.to_numeric(t.weight, errors='raise')
    if not np.isfinite(t.weight).all() or not t.weight.gt(0).all():
        raise ValueError('weights must be finite and positive')
    group_keys = ['date', 'scope', 'arm']
    if not np.allclose(t.groupby(group_keys).weight.sum(), 1., atol=1e-10, rtol=0):
        raise ValueError('target weights do not sum to one')
    q = quotes.copy()
    fields = ['ts_code','trade_date','open','close','adj_open','adj_close','amount',
              'is_st','st_available_from','is_suspended','list_date','up_limit','down_limit']
    if set(fields) - set(q):
        raise ValueError('missing quote fields')
    q = q[fields]
    q['trade_date'] = codes(q.trade_date)
    if q[['ts_code','trade_date']].isna().any().any() or q.duplicated(['ts_code','trade_date']).any():
        raise ValueError('missing or duplicate quote keys')
    for c in ['is_st', 'is_suspended']:
        if any(not isinstance(v, (bool, np.bool_)) for v in q[c].dropna().unique()):
            raise ValueError('status fields must contain booleans or null, never strings')
        q[c] = q[c].astype('boolean')
    for c in ['open','close','adj_open','adj_close','amount','up_limit','down_limit']:
        q[c] = pd.to_numeric(q[c], errors='raise')
    for c in ['st_available_from','list_date']:
        q[c] = codes(q[c])
    i = instruments[['ts_code','list_date','delist_date']].copy()
    if i.ts_code.isna().any() or i.ts_code.duplicated().any():
        raise ValueError('missing or duplicate instrument keys')
    i['delist_date'] = codes(i.delist_date)
    sessions = sorted(set(codes(pd.Series(calendar)).dropna()))
    if not sessions or not set(t.date).issubset(sessions):
        raise ValueError('formation absent from official calendar')
    next_session = dict(zip(sessions[:-1], sessions[1:]))
    dates = sorted(t.date.unique())
    next_formation = dict(zip(dates[:-1], dates[1:]))
    t['entry_date'] = t.date.map(next_session)
    t['exit_date'] = t.date.map(next_formation)
    t['censored'] = t.exit_date.isna()
    if t.loc[~t.censored, 'entry_date'].isna().any():
        raise ValueError('next official session missing')

    def join(role, date_key, selected):
        nonlocal t
        source = q[['ts_code','trade_date',*selected]].copy()
        source[role+'_present'] = True
        source = source.rename(columns={'ts_code':'symbol','trade_date':date_key,
                                        **{c:role+'_'+c for c in selected}})
        t = t.merge(source, on=['symbol',date_key], how='left', validate='many_to_one')

    join('f','date',['is_st','st_available_from','list_date'])
    join('e','entry_date',['open','adj_open','amount','is_suspended','up_limit','down_limit'])
    join('x','exit_date',['close','adj_close'])
    i['instrument_present'] = True
    t = t.merge(i[['ts_code','delist_date','instrument_present']].rename(columns={'ts_code':'symbol'}),
                on='symbol', how='left', validate='many_to_one')
    def valid(s):
        return s.notna() & np.isfinite(s) & s.gt(0)
    t['formation_quote_missing'] = t.f_present.isna()
    t['formation_status_unknown'] = t.f_is_st.isna()
    t['formation_st'] = t.f_is_st.fillna(False)
    t['st_availability_unresolved'] = t.formation_st & (
        t.f_st_available_from.isna() | t.f_st_available_from.gt(t.date))
    t['formation_list_date_unknown'] = t.f_list_date.isna()
    t['prelisting'] = t.f_list_date.notna() & t.f_list_date.gt(t.date)
    t['instrument_missing'] = t.instrument_present.isna()
    t['observed_delisted'] = t.delist_date.notna() & t.delist_date.le(t.date)
    t['entry_missing'] = ~valid(t.e_open)
    t['exit_missing'] = ~valid(t.x_close)
    t['adjusted_pair_missing'] = ~valid(t.e_adj_open) | ~valid(t.x_adj_close)
    t['entry_suspended'] = t.e_is_suspended.fillna(False)
    t['entry_suspension_unknown'] = t.e_is_suspended.isna()
    t['entry_amount_unavailable'] = ~valid(t.e_amount)
    t['entry_limit_unknown'] = ~valid(t.e_up_limit) | ~valid(t.e_down_limit)
    t['entry_open_at_up_limit'] = valid(t.e_open) & valid(t.e_up_limit) & t.e_open.ge(t.e_up_limit)
    detail = t[[*keys,'weight','entry_date','exit_date','censored',*FLAGS]].copy()
    return detail, summarize_flags(detail)


def summarize_flags(detail):
    """Aggregate already-frozen member flags with a new explicit target weight set."""
    group_keys = ['date', 'scope', 'arm']
    if not np.allclose(detail.groupby(group_keys).weight.sum(),1.,atol=1e-10,rtol=0):
        raise ValueError('weights do not sum to one')
    rows = []
    for key, members in detail.groupby(group_keys, sort=True):
        censored = bool(members.censored.all())
        row = dict(zip(group_keys,key))
        row.update(selected_count=len(members), target_weight_sum=float(members.weight.sum()),
                   censored=censored, historical_eligibility_certified=False,
                   raw_share_ledger_admitted=False)
        for flag in FLAGS:
            interval_flag = flag.startswith(('entry_', 'exit_', 'adjusted_'))
            row[flag+'_weight'] = (np.nan if censored and interval_flag else
                                       float(members.loc[members[flag].fillna(False), 'weight'].sum()))
        row['price_pair_complete'] = not censored and not members[
            ['entry_missing','exit_missing','adjusted_pair_missing']].any().any()
        rows.append(row)
    return pd.DataFrame(rows)
