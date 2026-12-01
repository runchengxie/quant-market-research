import hashlib
import importlib
import json

import pytest


def runner():
    try:
        return importlib.import_module('scripts.build_liquidity_activity')
    except ModuleNotFoundError:
        pytest.fail('activity runner missing')


def test_calendar_hash_and_duplicate_order_are_checked(tmp_path):
    p = tmp_path / 'calendar.json'
    p.write_text(json.dumps(['2020-01-02', '2020-01-03']))
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    assert len(runner().read_calendar(p, h)) == 2
    with pytest.raises(ValueError, match='hash'):
        runner().read_calendar(p, '0' * 64)
    p.write_text(json.dumps(['2020-01-03', '2020-01-02']))
    with pytest.raises(ValueError, match='calendar'):
        runner().read_calendar(p, hashlib.sha256(p.read_bytes()).hexdigest())


def test_unapproved_protocol_cannot_run(tmp_path):
    p = tmp_path / 'protocol.md'
    p.write_text('changed protocol')
    with pytest.raises(ValueError, match='protocol'):
        runner().verify_protocol(p)
