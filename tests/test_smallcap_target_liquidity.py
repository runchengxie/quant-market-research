import numpy as np
import pandas as pd
import pytest
from market_research.smallcap_target_liquidity import select_target, compare_targets, lagged_adv


def test_buffer_normalization_ties_and_shortfall():
    d=pd.DataFrame({'symbol':['C','A','B','D'],'score':[1.,3.,3.,0.]})
    w=select_target(d,2,.5,1.,[])
    assert list(w.index)==['A','B']
    assert w.sum()==pytest.approx(1)
    assert w.A>w.B
    b=select_target(d,2,0,1.5,['C'])
    assert set(b.index)=={'A','C'}
    assert len(select_target(d,10,0,1,[]))==4
    with pytest.raises(ValueError):
        select_target(d.assign(score=np.inf),2,0,1,[])


def test_common_support_first_transition_and_missing_liquidity():
    d=pd.DataFrame({'date':['2020-01-31']*3+['2020-02-28']*3,
        'symbol':['A','B','C']*2,'raw':[3.,2.,1.]*2,'residual':[np.nan,1.,2.]*2,
        'adv20_cny':[1e6,np.nan,1e6]*2})
    r=compare_targets(d,counts=[2],gammas=[0],buffers=[1])
    assert len(r)==4
    assert r.common_names.eq(2).all()
    assert r.iloc[0].target_half_l1!=r.iloc[0].target_half_l1
    assert r.iloc[2].target_half_l1==0
    assert r.adv_coverage_weight.eq(.5).all()
    assert r.iloc[0].position_budget_ratio_10m_1pct==pytest.approx(500)


def test_adv_excludes_formation_and_preserves_missing_official_session():
    import duckdb
    c=duckdb.connect()
    c.register('calendar',pd.DataFrame({'date':pd.date_range('2020-01-01',periods=22),'session':range(22)}))
    c.register('requests',pd.DataFrame({'date':pd.to_datetime(['2020-01-22']*2),'symbol':['A','B']}))
    q=pd.DataFrame({'date':pd.date_range('2020-01-01',periods=22),'symbol':['A']*22,'amount':[1.]*21+[999.]})
    q=pd.concat([q,q.iloc[:20].assign(symbol='B')],ignore_index=True)
    c.register('quotes',q)
    r=lagged_adv(c).set_index('symbol')
    assert r.loc['A','adv20_cny']==1000
    assert np.isnan(r.loc['B','adv20_cny'])
    c.close()


def test_adv_rejects_unmatched_request_dates_and_duplicate_requests():
    import duckdb
    c=duckdb.connect()
    c.register('calendar',pd.DataFrame({'date':pd.to_datetime(['2020-01-01']),'session':[0]}))
    c.register('quotes',pd.DataFrame({'date':pd.to_datetime(['2020-01-01']),'symbol':['A'],'amount':[1.]}))
    c.register('requests',pd.DataFrame({'date':pd.to_datetime(['2020-01-02']),'symbol':['A']}))
    with pytest.raises(ValueError,match='calendar'):
        lagged_adv(c)
    c.unregister('requests')
    c.register('requests',pd.DataFrame({'date':pd.to_datetime(['2020-01-01']*2),'symbol':['A']*2}))
    with pytest.raises(ValueError,match='request'):
        lagged_adv(c)
    c.close()


def test_interior_unsupported_formation_cannot_bridge_targets():
    from market_research.smallcap_target_liquidity import require_contiguous_support
    with pytest.raises(ValueError,match='interior'):
        require_contiguous_support([1,2,3,4],[2,4])
    require_contiguous_support([1,2,3,4],[3,4])


def test_published_funding_tail_names_identify_the_scenario():
    import json
    from pathlib import Path
    data=json.loads((Path(__file__).parents[1]/'studies/smallcap_investability/target-liquidity-reviewed.json').read_text())
    for row in data['rows']:
        assert 'funding_ratio_10m_1pct_median' in row
        assert 'funding_ratio_10m_1pct_p95' in row
