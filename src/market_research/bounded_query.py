"""Offline-testable bounded query lifecycle. No service adapter or executable entry point."""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Protocol


class Clock(Protocol):
    def monotonic(self) -> float: ...
    def sleep(self, seconds: float) -> None: ...


class Transport(Protocol):
    def exchange(
        self, operation: str, payload: dict, *, timeout: float, max_bytes: int
    ) -> Iterable[bytes]:
        """One attempt; enforce timeout while streaming, no implicit retries.

        Logical operations are NOT API routes. A future reviewed adapter must map
        them, bind statement_recover to this exact request/owner/time, and provide
        a genuine exclusive-use lease. This module has no such adapter.
        """
        ...


@dataclass(frozen=True)
class Admission:
    execute: bool = False
    charges_accepted: bool = False
    exclusive: bool = False
    stop_approved: bool = False
    evidence: str = ""

    def approved(self) -> bool:
        return all(
            value is True
            for value in (self.execute, self.charges_accepted, self.exclusive, self.stop_approved)
        ) and bool(isinstance(self.evidence, str) and self.evidence.strip())


@dataclass(frozen=True)
class Query:
    warehouse_id: str
    sql: str
    sql_sha256: str
    cells: tuple[tuple[str, str], ...]

    def valid(self) -> bool:
        return (
            bool(self.warehouse_id)
            and isinstance(self.sql, str)
            and self.sql.lstrip().upper().startswith(("SELECT ", "WITH "))
            and hashlib.sha256(self.sql.encode()).hexdigest() == self.sql_sha256
            and len(self.cells) == 60
            and all(
                isinstance(c, tuple) and len(c) == 2 and all(isinstance(v, str) and v for v in c)
                for c in self.cells
            )
            and len(set(self.cells)) == 60
            and len({c[0] for c in self.cells}) == 5
            and len({c[1] for c in self.cells}) == 12
        )


@dataclass
class Receipt:
    outcome: str = "UNKNOWN"
    reason: str = ""
    statement_id: str | None = None
    statement_state: str | None = None
    warehouse_state: str | None = None
    captured_bytes: int = 0
    cleanup_bytes: int = 0
    rows: tuple[tuple, ...] = ()
    operations: list[str] = field(default_factory=list)


class BoundaryError(Exception):
    """An incomplete, unsafe, or over-budget observation."""


TERMINAL = {"SUCCEEDED", "FAILED", "CANCELED", "CLOSED"}
COLUMNS = ["reference_date", "ticker", "reference_rows", "instruments", "listings", "alive_rows"]


def _grid(response: dict, query: Query) -> tuple[tuple, ...]:
    manifest, result = response["manifest"], response["result"]
    if (
        manifest.get("truncated") is not False
        or manifest.get("total_row_count") != 60
        or manifest.get("total_chunk_count") != 1
        or [c["name"] for c in manifest["schema"]["columns"]] != COLUMNS
        or [c.get("type_name") for c in manifest["schema"]["columns"]]
        != ["DATE", "STRING", "LONG", "LONG", "LONG", "LONG"]
        or result.get("chunk_index") != 0
        or result.get("row_offset") != 0
        or result.get("row_count") != 60
        or result.get("next_chunk_index") is not None
        or result.get("next_chunk_internal_link") is not None
    ):
        raise BoundaryError("incomplete result manifest")
    rows = result["data_array"]
    if not isinstance(rows, list) or len(rows) != 60:
        raise BoundaryError("incomplete grid")
    keys = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 6:
            raise BoundaryError("invalid row")
        keys.append(tuple(row[:2]))
        for count in row[2:]:
            if isinstance(count, bool) or not (
                (isinstance(count, int) and count >= 0)
                or (isinstance(count, str) and count.isascii() and count.isdecimal())
            ):
                raise BoundaryError("invalid count")
    if len(set(keys)) != 60 or set(keys) != set(query.cells):
        raise BoundaryError("wrong grid identity")
    return tuple(tuple(row) for row in rows)


class _Controller:
    def __init__(self, query: Query, transport: Transport, clock: Clock):
        self.query, self.transport, self.clock = query, transport, clock
        self.receipt = Receipt()
        self.start_attempted = False
        self.submit_attempted = False
        self.identity_unresolved = False

    def call(self, operation: str, payload: dict, deadline: float, *, cleanup=False) -> dict:
        remaining = deadline - self.clock.monotonic()
        attr, limit = ("cleanup_bytes", 65536) if cleanup else ("captured_bytes", 8 * 1024 * 1024)
        available = limit - getattr(self.receipt, attr)
        if remaining <= 0 or available <= 0:
            raise BoundaryError("deadline or output budget exhausted")
        self.receipt.operations.append(operation)
        body = bytearray()
        for chunk in self.transport.exchange(
            operation, payload, timeout=min(15, remaining), max_bytes=available
        ):
            if not isinstance(chunk, bytes):
                raise BoundaryError("transport did not stream bytes")
            if len(chunk) > limit - getattr(self.receipt, attr):
                raise BoundaryError("output budget exhausted")
            setattr(self.receipt, attr, getattr(self.receipt, attr) + len(chunk))
            body.extend(chunk)
            if self.clock.monotonic() > deadline:
                # Preserve a returned statement ID even when the POST used the deadline.
                if operation == "statement_submit":
                    self.observe_id(body)
                raise BoundaryError("transport exceeded deadline")
        if operation == "statement_submit":
            self.observe_id(body)
        if self.clock.monotonic() > deadline:
            raise BoundaryError("transport exceeded deadline")
        response = json.loads(body)
        if not isinstance(response, dict):
            raise BoundaryError("non-object response")
        return response

    def observe_id(self, body: bytes) -> None:
        try:
            value = json.loads(body).get("statement_id")
            if isinstance(value, str) and value and len(value) <= 128:
                self.receipt.statement_id = value
                self.identity_unresolved = False
        except (ValueError, AttributeError):
            pass

    def pause(self, seconds: int, deadline: float) -> None:
        remaining = deadline - self.clock.monotonic()
        if remaining <= 0:
            raise BoundaryError("deadline exhausted")
        self.clock.sleep(min(seconds, remaining))

    def warehouse(self, deadline: float, *, cleanup=False) -> dict:
        response = self.call(
            "warehouse_get", {"warehouse_id": self.query.warehouse_id}, deadline, cleanup=cleanup
        )
        if response.get("id") != self.query.warehouse_id:
            raise BoundaryError("warehouse identity changed")
        self.receipt.warehouse_state = response.get("state")
        if (
            response.get("cluster_size") != "2X-Small"
            or type(response.get("max_num_clusters")) is not int
            or response["max_num_clusters"] != 1
            or type(response.get("auto_stop_mins")) is not int
            or response["auto_stop_mins"] != 10
        ):
            raise BoundaryError("warehouse configuration changed")
        for key in ("num_active_sessions", "num_clusters"):
            if type(response.get(key)) is not int or response[key] < 0:
                raise BoundaryError("unknown warehouse concurrency")
        return response

    def prepare(self) -> None:
        deadline = self.clock.monotonic() + 120
        initial = self.warehouse(deadline)
        if (
            initial["state"] != "STOPPED"
            or initial["num_active_sessions"] != 0
            or initial["num_clusters"] != 0
            or initial.get("cluster_size") != "2X-Small"
            or type(initial.get("max_num_clusters")) is not int
            or initial["max_num_clusters"] != 1
            or initial.get("auto_stop_mins") != 10
        ):
            raise BoundaryError("unreviewed warehouse configuration or use")
        self.start_attempted = True
        try:
            self.call("warehouse_start", {"warehouse_id": self.query.warehouse_id}, deadline)
        except Exception:
            # A start may have succeeded. Observe state; never reissue it or submit SQL.
            self.warehouse(self.clock.monotonic() + 15, cleanup=True)
            raise
        for index in range(12):
            current = self.warehouse(deadline)
            if current["num_active_sessions"] != 0:
                raise BoundaryError("concurrent user")
            if current["state"] == "RUNNING":
                return
            if current["state"] not in {"STARTING", "STOPPED"}:
                raise BoundaryError("warehouse failed to start")
            if index < 11:
                self.pause(10, deadline)
        raise BoundaryError("warehouse not ready")

    def status(self, response: dict) -> str:
        if (
            self.identity_unresolved
            or not self.receipt.statement_id
            or response.get("statement_id") != self.receipt.statement_id
        ):
            raise BoundaryError("statement identity unresolved or changed")
        state = response["status"]["state"]
        if state not in TERMINAL | {"PENDING", "RUNNING"}:
            raise BoundaryError("unknown statement state")
        self.receipt.statement_state = state
        return state

    def execute(self) -> None:
        deadline = self.clock.monotonic() + 60
        self.submit_attempted = self.identity_unresolved = True
        response = self.call(
            "statement_submit",
            {
                "warehouse_id": self.query.warehouse_id,
                "statement": self.query.sql,
                "wait_timeout": "10s",
                "on_wait_timeout": "CONTINUE",
                "row_limit": 500,
                "byte_limit": 2_000_000,
                "format": "JSON_ARRAY",
                "disposition": "INLINE",
            },
            deadline,
        )
        for index in range(13):
            state = self.status(response)
            if state in TERMINAL:
                if state != "SUCCEEDED":
                    raise BoundaryError("statement not successful")
                self.receipt.rows = _grid(response, self.query)
                return
            if index == 12:
                break
            self.pause(5, deadline)
            response = self.call(
                "statement_get", {"statement_id": self.receipt.statement_id}, deadline
            )
        raise BoundaryError("statement deadline exhausted")

    def cancel(self) -> None:
        deadline = self.clock.monotonic() + 30
        if self.identity_unresolved:
            recovered = self.call(
                "statement_recover",
                {
                    "warehouse_id": self.query.warehouse_id,
                    "sql_sha256": self.query.sql_sha256,
                },
                deadline,
                cleanup=True,
            )
            matches = recovered.get("matches")
            if not isinstance(matches, list) or len(matches) != 1:
                raise BoundaryError("statement identity unresolved")
            value = matches[0]
            if not isinstance(value, str) or not value or len(value) > 128:
                raise BoundaryError("invalid recovered statement identity")
            self.receipt.statement_id, self.identity_unresolved = value, False
            self.receipt.statement_state = None
        if self.receipt.statement_id and self.receipt.statement_state not in TERMINAL:
            payload = {"statement_id": self.receipt.statement_id}
            try:
                self.call("statement_cancel", payload, deadline, cleanup=True)
            except Exception:
                pass  # Ambiguous write: observe status, never repeat cancellation.
            for index in range(6):
                state = self.status(self.call("statement_get", payload, deadline, cleanup=True))
                if state in TERMINAL:
                    return
                if index < 5:
                    self.pause(5, deadline)
            raise BoundaryError("cancellation not terminal")

    def stop(self) -> None:
        if not self.start_attempted or self.identity_unresolved:
            return
        if self.submit_attempted and self.receipt.statement_state not in TERMINAL:
            raise BoundaryError("statement unresolved; warehouse stop withheld")
        deadline = self.clock.monotonic() + 60
        current = self.warehouse(deadline, cleanup=True)
        if current["state"] == "STOPPED":
            return
        if current["num_active_sessions"] != 0:
            raise BoundaryError("concurrent sessions; warehouse stop withheld")
        try:
            self.call(
                "warehouse_stop", {"warehouse_id": self.query.warehouse_id}, deadline, cleanup=True
            )
        except Exception:
            pass  # A stop may have succeeded; inspect before any further decision.
        for index in range(6):
            current = self.warehouse(deadline, cleanup=True)
            if current["state"] == "STOPPED":
                return
            if index < 5:
                self.pause(10, deadline)
        raise BoundaryError("warehouse stop unconfirmed")


def run_check(
    query: Query, transport: Transport, clock: Clock, *, admission: Admission = Admission()
) -> Receipt:
    """Run with explicitly injected dependencies; booleans are not actual spend/lease proof.

    No network adapter is shipped. Transport must enforce deadlines, byte bounds,
    single attempts, and externally coordinated exclusivity. Untrusted adapters
    cannot be made safe by a synchronous controller.
    """
    controller = _Controller(query, transport, clock)
    receipt = controller.receipt
    try:
        permitted = admission.approved() and query.valid()
    except (TypeError, ValueError, AttributeError):
        permitted = False
    if not permitted or not math.isfinite(clock.monotonic()):
        receipt.outcome, receipt.reason = "DENIED", "missing admission or invalid frozen request"
        return receipt
    try:
        controller.prepare()
        controller.execute()
        receipt.outcome = "SUCCEEDED"
    except Exception as exc:
        receipt.reason = type(exc).__name__  # Never persist arbitrary secret-bearing error text.
        receipt.rows = ()
    finally:
        try:
            if controller.submit_attempted:
                controller.cancel()
        except Exception as exc:
            receipt.outcome, receipt.reason = "UNKNOWN", "cancel: " + type(exc).__name__
        try:
            controller.stop()
        except Exception as exc:
            receipt.outcome, receipt.reason = "UNKNOWN", "stop: " + type(exc).__name__
    if receipt.outcome != "SUCCEEDED":
        receipt.rows = ()
    return receipt
