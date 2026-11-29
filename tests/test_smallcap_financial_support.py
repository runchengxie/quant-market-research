import duckdb
import pandas as pd

from market_research.smallcap_financial_support import query_support


def test_disclosure_does_not_backdate_a_later_observed_vintage():
    con=duckdb.connect()
    con.register('requests',pd.DataFrame({'date':['2025-01-02','2025-01-06'],'symbol':['A','A']}))
    con.register('financials',pd.DataFrame({'symbol':['A'],'disclosure_date':['2024-10-01'],
        'bundle_available_date':['2025-01-05'],'roe':[10.]}))
    rows=query_support(con)
    assert rows.disclosure_only.tolist()==[True,True]
    assert rows.observed_vintage.tolist()==[False,True]
    con.close()


def test_missing_and_same_day_observation_are_not_known_before_formation():
    con=duckdb.connect()
    con.register('requests',pd.DataFrame({'date':['2025-01-02']*3,'symbol':['A','B','C']}))
    con.register('financials',pd.DataFrame({'symbol':['A','B','C'],
        'disclosure_date':['2024-10-01','2024-10-01','2020-01-01'],
        'bundle_available_date':[None,'2025-01-02','2020-01-02'],'roe':[10.,10.,10.]}))
    rows=query_support(con)
    assert rows.disclosure_only.tolist()==[True,True,False]
    assert not rows.observed_vintage.any()
    con.close()
