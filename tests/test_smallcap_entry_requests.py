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
