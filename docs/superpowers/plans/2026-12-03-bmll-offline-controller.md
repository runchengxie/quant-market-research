# BMLL offline controller implementation plan

**Goal:** Exercise a bounded one-query lifecycle using injected transport and clock only.

**Architecture:** Standard-library controller with no network/CLI implementation; injected transport streams bytes with deadline and byte allowance. Default admission denies all effects. Synthetic tests drive warehouse/statement states. Existing runner remains unchanged.

**Scope:** No credentials, actual resource identity, private SQL/symbol/date scope or vendor results in public source. Execution approval remains external. No merge or live execution.

- [ ] Write failing lifecycle tests for deny-by-default, one-shot writes, lost responses, inclusive deadlines, byte limits, strict result identity, cancellation terminal confirmation and concurrency-aware stop.
- [ ] Implement `market_research.bounded_query` with immutable request/admission, transport/clock protocols and state receipts; no production adapter.
- [ ] Run offline tests, locked repository fixtures and Ruff; inspect failures and source boundary.
- [ ] Document transport obligations, limits and remaining billing authority in linked English/Chinese docs; commit and open Draft only.

Review focus: malformed metadata cannot authorize mutation; output capture cannot exceed budget; IDs from lost POST cannot be invented; shared concurrency blocks stop; result truncation never becomes data absence.
