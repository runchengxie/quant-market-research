import pytest
from market_research.smallcap_entry_requests import entry_requests


def quote(**changes):
    return dict(open=10.,close=11.,amount=1.,is_suspended=False,up_limit=11.)|changes


def test_failed_slots_never_reallocate_and_fees_fit_budget():
    r=entry_requests({'A':.5,'B':.5},{'A':quote(),'B':quote(open=None)},1000,10)
    assert len(r)==2
    assert r[0]['quantity']*10*(1+.001)==pytest.approx(500)
    assert r[1]['quantity']==0
    assert r[1]['reason']=='missing_open'
    assert r[0]['quantity']!=int(r[0]['quantity'])


def test_observed_quote_gates_and_unknowns():
    for changes,reason in [({'is_suspended':True},'suspended'),({'is_suspended':None},'unknown_suspension'),({'up_limit':None},'unknown_upper_limit'),({'open':11.},'open_at_upper_limit'),({'amount':None},'amount_unavailable')]:
        assert entry_requests({'A':1.},{'A':quote(**changes)},1000,0)[0]['reason']==reason
    assert entry_requests({'A':1.},{},1000,0)[0]['reason']=='missing_quote'
    with pytest.raises(ValueError):
        entry_requests({'A':.7},{},1000,0)
    with pytest.raises(ValueError):
        entry_requests({'A':1.},{},1000,-1)


def test_quote_lookup_rejects_identical_duplicate_rows_and_keeps_absence_unknown():
    import pandas as pd
    from market_research.smallcap_entry_requests import quote_lookup
    frame=pd.DataFrame([{'entry_date':'20200102','symbol':'A','source_symbol':'A',**quote()}])
    with pytest.raises(ValueError,match='duplicate'):
        quote_lookup(pd.concat([frame,frame]))
    absent=pd.DataFrame([{'entry_date':'20200102','symbol':'B','source_symbol':None,**quote(open=None)}])
    result=quote_lookup(pd.concat([frame,absent]))
    assert 'A' in result['20200102'] and 'B' not in result['20200102']


def test_projection_audit_catches_missing_extra_inventory_and_wrong_fees():
    from types import SimpleNamespace
    from market_research.smallcap_entry_requests import verify_projection
    def projection(q,fees):
        return SimpleNamespace(state=SimpleNamespace(quantities=q),fill_fees=fees)
    for quantities in [{},{'A':2.,'B':1.},{'A':1.}]:
        with pytest.raises(ValueError,match='inventory'):
            verify_projection({'A':2.},3.,projection(quantities,3.))
    with pytest.raises(ValueError,match='fees'):
        verify_projection({'A':2.},3.,projection({'A':2.},0.))
    assert verify_projection({'A':2.},3.,projection({'A':2.},3.))=={'quantity_error':0.,'fee_error':0.}
