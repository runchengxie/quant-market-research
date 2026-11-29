"""Study supplied-fill requests; all financial state belongs to Engine paper_account."""
from math import isfinite, isclose


def positive(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and isfinite(value) and value>0


def entry_requests(weights, quotes, capital, fee_bps):
    if (not weights or not positive(capital) or not isfinite(fee_bps) or not 0<=fee_bps<10000
            or any(not positive(w) for w in weights.values())
            or not isclose(sum(weights.values()),1,abs_tol=1e-9)):
        raise ValueError('invalid normalized weights, capital or fee assumption')
    rows=[]
    for symbol,weight in sorted(weights.items()):
        q=quotes.get(symbol)
        reason=('missing_quote' if q is None else 'missing_open' if not positive(q.get('open'))
            else 'unknown_suspension' if str(q.get('is_suspended')) not in {'True','False'}
            else 'suspended' if q['is_suspended'] else 'amount_unavailable' if not positive(q.get('amount'))
            else 'unknown_upper_limit' if not positive(q.get('up_limit'))
            else 'open_at_upper_limit' if q['open']>=q['up_limit'] else None)
        budget=capital*weight
        quantity=budget/(q['open']*(1+fee_bps/10000)) if reason is None else 0.
        rows.append(dict(symbol=symbol,weight=weight,budget=budget,quantity=quantity,
            price=q['open'] if reason is None else None,
            fee=quantity*q['open']*fee_bps/10000 if reason is None else 0.,reason=reason))
    return rows


def quote_lookup(frame):
    if frame.duplicated(['entry_date','symbol']).any():
        raise ValueError('duplicate entry quotes')
    return {d:g.loc[g.source_symbol.notna()].drop(columns='source_symbol').set_index('symbol').to_dict('index')
            for d,g in frame.groupby('entry_date')}
