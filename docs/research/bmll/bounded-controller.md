# Offline bounded query controller

[简体中文](bounded-controller.zh-CN.md)

`market_research.bounded_query.run_check` is a lifecycle controller tested with synthetic byte streams and a virtual clock. It ships **no network adapter, Databricks client, CLI, credential reader or execution command**. The existing `scripts/run_bmll_query.py` is unchanged and does not inherit these safeguards.

Callers inject a `Query`, `Transport.exchange`, `Clock` and `Admission`. Missing execution, accepted-charge, exclusive-use or stop authorization denies all transport calls. An evidence string is required, but these values do not themselves prove permission, a monetary ceiling or an exclusive lease. A future real adapter and authority checks require separate review. Passing offline tests never grants paid execution permission.

The request binds SQL to its approved SHA256 and exactly 60 distinct expected date/symbol keys. No private query, resource identity or real data is embedded. The initial warehouse profile is deliberately restricted to an approved stopped 2X-Small, one-cluster, ten-minute-idle profile; metadata changes or unknown concurrency fail closed. This profile bounds configuration, not charges or bytes scanned.

The controller makes each start, submission, cancellation and stop at most once. Startup is limited to 120 seconds, statement time to 60 seconds including the initial POST, cancellation confirmation to 30 seconds and stop confirmation to 60 seconds. Calls receive at most 15 seconds and the remaining deadline. The virtual clock proves controller ordering; a synchronous Python caller cannot forcibly interrupt a misbehaving injected transport. The adapter must enforce deadlines, stream response bytes within the supplied allowance, and never retry writes internally.

Ordinary response capture has a cumulative 8 MiB ceiling; a separate cumulative 64 KiB budget permits cleanup observations after that ceiling. The controller never stores bytes beyond either budget. API result limits are 500 rows and 2,000,000 internal result bytes, distinct from wire capture and compute/spend. Response content and arbitrary exception messages are not put in receipts; only operation names, bounded counters, IDs, states, valid rows and error classes are retained. Never print injected private SQL/admission evidence.

Only `SUCCEEDED` with one complete untruncated chunk, the exact six-column schema, all 60 unique expected keys, and nonnegative integer counts is accepted. Failed or incomplete output remains `UNKNOWN`, not zero data coverage. If shutdown cannot be confirmed, the overall outcome is unknown even after a valid statement result.

On lost start response, inspect state without resubmitting or running SQL. On lost submission response, request exact identity recovery once before cancellation; ambiguous identity withholds warehouse stop. Cancel acknowledgement must be followed by terminal-state reads. Lost cancel/stop responses are followed by reads, never another POST. Nonterminal statements and concurrent or unknown sessions withhold stop. Initial exclusivity must be externally coordinated and remain valid; a zero-session snapshot is not a lease.

Logical transport operations are `warehouse_get/start/stop`, `statement_submit/get/cancel/recover`. They are not wire endpoints. A future adapter must map official APIs and implement exact recovery scoped by request, actor and attempt time, rather than accepting an unrelated history match. It also needs safe result logging, permission and billing review, preserved authority evidence and shared-warehouse coordination. No such adapter is included.

Run the synthetic tests with the repository's locked dev environment:

```bash
python -B -m pytest tests/test_bounded_query.py -q -p no:cacheprovider
```

This module provides neither a hard monetary cap nor free-credit certification. Warehouse startup, idle running and failed-query time may incur charges; cancellation and client timeout do not prove compute stopped. Real execution, query recovery and resource stop remain separately authorized operations.
