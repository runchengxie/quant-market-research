"""Offline lifecycle tests: fake byte transport, never a service client."""

import hashlib
import json
from dataclasses import replace

import pytest

from market_research.bounded_query import Admission, Query, run_check


class Clock:
    def __init__(self):
        self.now = 0.0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


CELLS = tuple((f"2026-01-{day:02}", f"S{symbol}") for day in range(1, 6) for symbol in range(12))
SQL = "SELECT synthetic_reference_grid"
QUERY = Query("synthetic-warehouse", SQL, hashlib.sha256(SQL.encode()).hexdigest(), CELLS)
ALLOW = Admission(True, True, True, True, "review-1")


def warehouse(state="STOPPED", sessions=0):
    return {
        "id": "synthetic-warehouse",
        "state": state,
        "num_active_sessions": sessions,
        "num_clusters": 0 if state == "STOPPED" else 1,
        "cluster_size": "2X-Small",
        "max_num_clusters": 1,
        "auto_stop_mins": 10,
    }


def succeeded():
    columns = [
        {"name": name}
        for name in [
            "reference_date",
            "ticker",
            "reference_rows",
            "instruments",
            "listings",
            "alive_rows",
        ]
    ]
    for column, kind in zip(columns, ["DATE", "STRING", "LONG", "LONG", "LONG", "LONG"]):
        column["type_name"] = kind
    return {
        "statement_id": "s1",
        "status": {"state": "SUCCEEDED"},
        "manifest": {
            "truncated": False,
            "total_row_count": 60,
            "total_chunk_count": 1,
            "schema": {"columns": columns},
        },
        "result": {
            "chunk_index": 0,
            "row_offset": 0,
            "row_count": 60,
            "data_array": [[*cell, "1", "1", "1", "1"] for cell in CELLS],
        },
    }


class Transport:
    def __init__(self, clock, overrides=None):
        self.clock = clock
        self.overrides = overrides or {}
        self.calls = []
        self.responses = {
            "warehouse_get": [warehouse(), warehouse("RUNNING"), warehouse("RUNNING"), warehouse()],
            "warehouse_start": [{}],
            "statement_submit": [succeeded()],
            "warehouse_stop": [{}],
            "statement_cancel": [{}],
            "statement_get": [{"statement_id": "s1", "status": {"state": "CANCELED"}}],
            "statement_recover": [{"matches": ["s1"]}],
        }
        self.responses.update(self.overrides)

    def exchange(self, operation, payload, *, timeout, max_bytes):
        self.calls.append((operation, payload, timeout, max_bytes))
        values = self.responses[operation]
        value = values.pop(0) if len(values) > 1 else values[0]
        if isinstance(value, Exception):
            raise value
        if callable(value):
            value = value()
        if isinstance(value, bytes):
            yield value
        else:
            yield json.dumps(value).encode()


def check(overrides=None, admission=ALLOW, query=QUERY):
    clock = Clock()
    transport = Transport(clock, overrides)
    result = run_check(query, transport, clock, admission=admission)
    return result, transport, clock


@pytest.mark.parametrize("field", ["execute", "charges_accepted", "exclusive", "stop_approved"])
def test_each_missing_admission_denies_before_transport(field):
    result, transport, _ = check(admission=replace(ALLOW, **{field: False}))
    assert result.outcome == "DENIED"
    assert transport.calls == []


def test_default_denies_without_transport():
    clock = Clock()
    transport = Transport(clock)
    assert run_check(QUERY, transport, clock).outcome == "DENIED"
    assert transport.calls == []


def test_valid_single_query_stops_and_accepts_exact_grid():
    result, transport, _ = check()
    assert result.outcome == "SUCCEEDED"
    assert result.statement_id == "s1"
    assert result.warehouse_state == "STOPPED"
    assert len(result.rows) == 60
    names = [x[0] for x in transport.calls]
    assert names.count("warehouse_start") == names.count("statement_submit") == 1
    assert names.count("warehouse_stop") == 1
    submit = next(x[1] for x in transport.calls if x[0] == "statement_submit")
    assert submit["row_limit"] == 500
    assert submit["byte_limit"] == 2_000_000


@pytest.mark.parametrize(
    "query",
    [
        replace(QUERY, sql_sha256="wrong"),
        replace(QUERY, cells=CELLS[:-1]),
        replace(QUERY, cells=tuple([CELLS[0]] * 60)),
    ],
)
def test_invalid_frozen_request_denied_without_writes(query):
    result, transport, _ = check(query=query)
    assert result.outcome == "DENIED"
    assert transport.calls == []


@pytest.mark.parametrize(
    "cell",
    [(), (CELLS[0][0],), (*CELLS[0], "extra"), list(CELLS[0]), None, ("", "S0"), ("date", 1)],
)
def test_malformed_grid_cell_denied_before_transport(cell):
    query = replace(QUERY, cells=(cell, *CELLS[1:]))
    result, transport, _ = check(query=query)
    assert result.outcome == "DENIED"
    assert result.operations == []
    assert transport.calls == []
    assert query.valid() is False


def test_start_lost_response_gets_state_before_any_submit_and_never_reposts():
    result, transport, _ = check({"warehouse_start": [TimeoutError()]})
    assert result.outcome == "UNKNOWN"
    names = [x[0] for x in transport.calls]
    assert names[:3] == ["warehouse_get", "warehouse_start", "warehouse_get"]
    assert names.count("warehouse_start") == 1
    assert "statement_submit" not in names


def test_submit_lost_response_recovers_before_cancel_without_retry():
    result, transport, _ = check({"statement_submit": [TimeoutError()]})
    assert result.outcome == "UNKNOWN"
    names = [x[0] for x in transport.calls]
    assert names.index("statement_recover") < names.index("statement_cancel")
    assert names.count("statement_submit") == 1
    assert result.statement_state == "CANCELED"


def test_unknown_statement_identity_does_not_stop_shared_compute():
    result, transport, _ = check(
        {"statement_submit": [TimeoutError()], "statement_recover": [{"matches": []}]}
    )
    assert result.outcome == "UNKNOWN"
    assert "warehouse_stop" not in [x[0] for x in transport.calls]


def test_post_time_counts_toward_statement_deadline():
    clock = Clock()

    def slow():
        clock.now += 61
        return {"statement_id": "s1", "status": {"state": "RUNNING"}}

    transport = Transport(clock, {"statement_submit": [slow]})
    result = run_check(QUERY, transport, clock, admission=ALLOW)
    assert result.outcome == "UNKNOWN"
    assert result.statement_state == "CANCELED"
    assert "statement_cancel" in [x[0] for x in transport.calls]


def test_output_limit_does_not_disable_bounded_cleanup():
    result, transport, _ = check({"statement_submit": [b"x" * (8 * 1024 * 1024 + 1)]})
    assert result.outcome == "UNKNOWN"
    assert result.captured_bytes <= 8 * 1024 * 1024
    assert "statement_recover" in [x[0] for x in transport.calls]


@pytest.mark.parametrize(
    "mutation", ["truncated", "duplicate", "negative", "missing", "schema", "chunks"]
)
def test_incomplete_or_wrong_grid_is_not_success(mutation):
    response = succeeded()
    if mutation == "truncated":
        response["manifest"]["truncated"] = True
    elif mutation == "duplicate":
        response["result"]["data_array"][1] = response["result"]["data_array"][0]
    elif mutation == "negative":
        response["result"]["data_array"][0][2] = "-1"
    elif mutation == "missing":
        response["result"]["data_array"].pop()
    elif mutation == "schema":
        response["manifest"]["schema"]["columns"][0]["name"] = "other"
    else:
        response["manifest"]["total_chunk_count"] = 2
    result, _, _ = check({"statement_submit": [response]})
    assert result.outcome == "UNKNOWN"
    assert result.rows == ()


def test_cancel_acknowledgement_needs_terminal_confirmation():
    result, transport, clock = check(
        {
            "statement_submit": [{"statement_id": "s1", "status": {"state": "RUNNING"}}],
            "statement_get": [{"statement_id": "s1", "status": {"state": "RUNNING"}}],
        }
    )
    assert result.outcome == "UNKNOWN"
    assert result.statement_state == "RUNNING"
    assert clock.now <= 100
    names = [x[0] for x in transport.calls]
    assert names.count("statement_cancel") == 1
    assert "warehouse_stop" not in names


def test_concurrent_sessions_prevent_stop():
    result, transport, _ = check(
        {"warehouse_get": [warehouse(), warehouse("RUNNING"), warehouse("RUNNING", sessions=1)]}
    )
    assert result.warehouse_state == "RUNNING"
    assert result.outcome == "UNKNOWN"
    assert "warehouse_stop" not in [x[0] for x in transport.calls]


def test_malformed_sessions_prevent_start():
    bad = warehouse()
    bad["num_active_sessions"] = "0"
    result, transport, _ = check({"warehouse_get": [bad]})
    assert result.outcome == "UNKNOWN"
    assert "warehouse_start" not in [x[0] for x in transport.calls]


def test_cancel_lost_response_still_observes_terminal_state():
    result, transport, _ = check(
        {
            "statement_submit": [{"statement_id": "s1", "status": {"state": "RUNNING"}}],
            "statement_get": [{"statement_id": "s1", "status": {"state": "RUNNING"}}] * 11
            + [{"statement_id": "s1", "status": {"state": "CANCELED"}}],
            "statement_cancel": [TimeoutError()],
        }
    )
    names = [x[0] for x in transport.calls]
    cancel_index = names.index("statement_cancel")
    assert names[cancel_index + 1] == "statement_get"
    assert result.statement_state == "CANCELED"
    assert names.count("statement_cancel") == 1


def test_stop_lost_response_still_observes_stopped_without_retry():
    result, transport, _ = check({"warehouse_stop": [TimeoutError()]})
    names = [x[0] for x in transport.calls]
    stop_index = names.index("warehouse_stop")
    assert names[stop_index + 1] == "warehouse_get"
    assert result.warehouse_state == "STOPPED"
    assert names.count("warehouse_stop") == 1


def test_polling_config_change_stops_before_query():
    changed = warehouse("RUNNING")
    changed["max_num_clusters"] = 2
    result, transport, _ = check({"warehouse_get": [warehouse(), changed]})
    assert result.outcome == "UNKNOWN"
    assert "statement_submit" not in [x[0] for x in transport.calls]


@pytest.mark.parametrize("sessions", [True, None, -1])
def test_unknown_concurrency_never_starts(sessions):
    result, transport, _ = check({"warehouse_get": [warehouse(sessions=sessions)]})
    assert result.outcome == "UNKNOWN"
    assert "warehouse_start" not in [x[0] for x in transport.calls]


def test_changed_statement_id_does_not_accept_grid():
    response = succeeded()
    # First POST binds s1; polling s2 must not replace it.
    result, transport, _ = check(
        {
            "statement_submit": [{"statement_id": "s1", "status": {"state": "RUNNING"}}],
            "statement_get": [dict(response, statement_id="s2")],
        }
    )
    assert result.outcome == "UNKNOWN"
    assert result.rows == ()
    assert result.statement_id == "s1"


def test_wrong_count_column_type_rejected():
    response = succeeded()
    response["manifest"]["schema"]["columns"][2]["type_name"] = "DOUBLE"
    result, _, _ = check({"statement_submit": [response]})
    assert result.outcome == "UNKNOWN"


def test_sixty_cells_outside_twelve_by_five_scope_denied():
    cells = tuple(("2026-01-01", f"S{n}") for n in range(60))
    result, transport, _ = check(query=replace(QUERY, cells=cells))
    assert result.outcome == "DENIED"
    assert transport.calls == []


def test_deadline_poll_cannot_rebind_statement_identity():
    clock = Clock()

    def late_wrong_id():
        clock.now += 61
        return {"statement_id": "other", "status": {"state": "RUNNING"}}

    transport = Transport(
        clock,
        {
            "statement_submit": [{"statement_id": "s1", "status": {"state": "RUNNING"}}],
            "statement_get": [late_wrong_id],
        },
    )
    result = run_check(QUERY, transport, clock, admission=ALLOW)
    assert result.statement_id == "s1"


def test_success_without_statement_id_is_unknown_and_recovered_before_cancel():
    response = succeeded()
    del response["statement_id"]
    result, transport, _ = check({"statement_submit": [response]})
    assert result.outcome == "UNKNOWN"
    assert result.rows == ()
    assert result.statement_state == "CANCELED"
    names = [x[0] for x in transport.calls]
    assert names.index("statement_recover") < names.index("statement_cancel")


def test_transport_finishing_after_deadline_does_not_accept_success():
    class LateTransport(Transport):
        def exchange(self, operation, payload, **kwargs):
            yield from super().exchange(operation, payload, **kwargs)
            if operation == "statement_submit":
                self.clock.now += 61

    clock = Clock()
    result = run_check(QUERY, LateTransport(clock), clock, admission=ALLOW)
    assert result.outcome == "UNKNOWN"
    assert result.rows == ()
