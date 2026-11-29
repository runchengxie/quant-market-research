import numpy as np
import pandas as pd
import pytest

from market_research.smallcap_admission import audit_targets


def targets():
    return pd.DataFrame({'date':['2025-01-02','2025-01-02','2025-01-06'],
                         'scope':['smallest_20pct']*3,'arm':['benchmark']*3,
                         'symbol':['A','B','A'],'weight':[.5,.5,1.]})


def quotes():
    rows=[]
    for day in ['20250102','20250103','20250106']:
        for name in ['A','B']:
            rows.append(dict(trade_date=day,ts_code=name,open=10.,close=11.,adj_open=10.,
                             adj_close=11.,amount=100.,is_st=False,st_available_from=None,
                             is_suspended=False,list_date='20200101',up_limit=12.,down_limit=8.))
    return pd.DataFrame(rows)


def instruments():
    return pd.DataFrame({'ts_code':['A','B'],'list_date':['20200101']*2,
                         'delist_date':[None,None]})


CAL=['20250102','20250103','20250106']


def test_all_targets_retained_and_last_formation_censored():
    detail,grouped=audit_targets(targets(),quotes(),instruments(),CAL)
    assert len(detail)==3
    first=grouped.iloc[0]
    assert first.price_pair_complete
    assert first.target_weight_sum==pytest.approx(1)
    assert grouped.iloc[1].censored
    assert np.isnan(grouped.iloc[1].entry_missing_weight)
    assert not grouped.iloc[1].price_pair_complete


def test_missing_entry_is_not_bridged_to_later_security_quote():
    q=quotes().query("not (ts_code=='B' and trade_date=='20250103')")
    detail,g=audit_targets(targets(),q,instruments(),CAL)
    assert detail.query("symbol=='B'").entry_date.iloc[0]=='20250103'
    assert g.iloc[0].entry_missing_weight==pytest.approx(.5)
    assert not g.iloc[0].price_pair_complete
    assert len(detail)==3


def test_observed_st_availability_and_listing_flags_remain_separate():
    q=quotes()
    q.loc[(q.ts_code=='A')&(q.trade_date=='20250102'),'is_st']=True
    q.loc[(q.ts_code=='A')&(q.trade_date=='20250102'),'st_available_from']='20250103'
    q.loc[(q.ts_code=='B')&(q.trade_date=='20250102'),'list_date']='20250105'
    _,g=audit_targets(targets(),q,instruments(),CAL)
    assert g.iloc[0].formation_st_weight==pytest.approx(.5)
    assert g.iloc[0].st_availability_unresolved_weight==pytest.approx(.5)
    assert g.iloc[0].prelisting_weight==pytest.approx(.5)
    assert g.iloc[0].price_pair_complete
    assert not g.iloc[0].historical_eligibility_certified


def test_bad_prices_and_suspension_do_not_turn_into_zero_return():
    q=quotes()
    q.loc[(q.ts_code=='A')&(q.trade_date=='20250103'),'open']=np.nan
    q.loc[(q.ts_code=='B')&(q.trade_date=='20250103'),'is_suspended']=True
    _,g=audit_targets(targets(),q,instruments(),CAL)
    assert g.iloc[0].entry_missing_weight==pytest.approx(.5)
    assert g.iloc[0].entry_suspended_weight==pytest.approx(.5)
    assert 'return' not in g.columns


def test_duplicate_keys_invalid_calendar_and_unknown_boolean_fail_closed():
    with pytest.raises(ValueError,match='duplicate'):
        audit_targets(targets(),pd.concat([quotes(),quotes()]),instruments(),CAL)
    with pytest.raises(ValueError,match='official'):
        audit_targets(targets(),quotes(),instruments(),['20250103','20250106'])
    q=quotes()
    q['is_st']=q.is_st.astype(object)
    q.loc[0,'is_st']='False'
    with pytest.raises(ValueError,match='boolean'):
        audit_targets(targets(),q,instruments(),CAL)


def test_missing_instrument_and_unknown_flags_do_not_certify_membership():
    q=quotes()
    q['is_st']=q.is_st.astype(object)
    q.loc[0,'is_st']=None
    _,g=audit_targets(targets(),q,instruments().query("ts_code=='B'"),CAL)
    assert g.iloc[0].instrument_missing_weight==pytest.approx(.5)
    assert g.iloc[0].formation_status_unknown_weight==pytest.approx(.5)
    assert not g.iloc[0].historical_eligibility_certified


def test_reweighted_flags_preserve_unknown_last_interval():
    from market_research.smallcap_admission import summarize_flags
    detail,_=audit_targets(targets(),quotes().query("not (ts_code=='B' and trade_date=='20250103')"),instruments(),CAL)
    detail.loc[(detail.date=='20250102')&(detail.symbol=='A'),'weight']=.8
    detail.loc[(detail.date=='20250102')&(detail.symbol=='B'),'weight']=.2
    result=summarize_flags(detail)
    assert result.iloc[0].entry_missing_weight==pytest.approx(.2)
    assert result.iloc[1].censored
