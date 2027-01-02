# Small-cap attribution and execution inputs · Implementation history

Use the account pilot and readiness review to identify what the target and liquidity tests require. The offline controller has its own data boundary.

These are historical proposals. Task marks record the plan at the time. Check the current code and test results before relying on a step. Each filename links to the original revision.

<details>
<summary>2026-11-28 · Small-cap attribution exploration</summary>

[2026-11-28-smallcap-attribution.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-28-smallcap-attribution.md)

# Small-cap attribution exploration

User-authorized scope: explore public style attribution, archived low-turnover evidence, execution costs, stress liquidity, candidate factors and holdings breadth. Publish methods and reviewed aggregate findings in the existing research publication; do not expose private model/strategy data.

- ☑ Identify the 19-factor historical snapshot, current descriptor dictionary and provider risk APIs. Distinguish portfolio sorts from cross-sectional factor returns and ex-ante risk forecasts.
- ☑ Audit archived low-turnover versions without mixing 136- and 86-period estimates or rerunning unidentified historical inputs.
- ☑ Implement an external-output-only exposure diagnostic over archived formation panels. Test rank orientation, equal weights, shortfalls, unknown descriptors, industries and duplicate keys.
- ☑ Run the complete retained panel, independently check consequential aggregates, record hashes and limitations.
- ☑ Review existing execution-cost and stress evidence and identify matched-data requirements. Do not fit impact from unmatched outcome differences.
- ☑ Publish reciprocal English/Chinese findings and a staged model contract. Reuse quant-platform estimation/covariance/attribution APIs; no duplicate risk engine here.
- ☐ Validate and merge this provider before referencing its immutable revision from A Study in Small Caps.

The existing publication format is retained. No claim of commercial Barra equivalence, new strategy alpha, optimal K, calibrated market impact or untouched out-of-sample validation is authorized by these diagnostics. The data task uses pre-existing dependencies and no download cache. New Python bytecode/pytest scratch stays in a task-owned temporary cache; remove only that scratch at closure. Retain source, lock identity, logs, CSV diagnostics and REPRODUCE.md outside disposable cache.

</details>

<details>
<summary>2026-11-28 · Small-cap research roadmap and target-support exploration</summary>

[2026-11-28-smallcap-roadmap.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-28-smallcap-roadmap.md)

# Small-cap research roadmap and target-support exploration

**Goal:** Turn the agreed P0–P3 research directions into a complete dependency-aware checklist and advance matched low-turnover target construction with an external, reproducible diagnostic.

**Architecture:** quant-market-research owns the task registry, diagnostic code and reviewed aggregate results. A Study in Small Caps publishes a source-pinned copy with bilingual task details and links to the evidence. The page reports deliverable status, never a percentage of scientific certainty.

**Execution:** Native implementation in this session, as requested by the user. Existing reports and frozen observations remain unchanged.

## Work

- ☐ Add a bilingual registry with stable task IDs, priority, status, dependencies, acceptance, next action, evidence and repository ownership. Validate unique IDs, DAG structure, status/evidence integrity and that ready/done tasks have satisfied prerequisites.
- ☐ Add regression tests, then a three-arm target-support diagnostic over archived formation panels. Form the smallest fifth before any future-return filter; preserve signal missingness. Compare common-support benchmark, high-turnover exclusion and low-turnover selection. Report support, count, exposures, target changes and missing industry; do not calculate execution or net returns.
- ☐ Run the retained panel outside Git, fingerprint inputs/outputs and independently reconcile weights and consequential summaries. Inspect named historical window-replay records where available; distinguish identified files from recovered generating inputs.
- ☐ Populate the checklist with evidence earned by completed work and explicit remaining gates; publish reciprocal English/Chinese records.
- ☐ Validate/merge the provider, then publish a source-pinned bilingual task/evidence map in the small-cap site with priority/status filters, deep links and a readable no-JavaScript view.
- ☐ Validate both final versions, merge and verify deployment; retire only this task's worktrees/branches. Retain results, lock identities and REPRODUCE.md.

## Review focus

Missing scores must not turn into zero; common support must be defined without future outcomes; changing target weights is not realized turnover; uncertainty/missing factors must survive aggregation; a waiting task must not become ready solely because a description exists. Tests pin these boundaries.

No new environment installation, downloads or production jobs. Existing dependencies are reused. New bytecode/pytest/Ruff scratch belongs only to this task worktree and is disposable at verified worktree retirement; generated site/cache output is routed to task data directories. Logs, source identities and diagnostic outputs are retained, not disposable caches. No existing caches, environments or data are adopted for deletion.

</details>

<details>
<summary>2026-11-29 · Matched raw-price entry-day paper accounts</summary>

[2026-11-29-smallcap-account-pilot.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-29-smallcap-account-pilot.md)

# Matched raw-price entry-day paper accounts

Continue SC-008 using the existing Engine paper_account financial owner without changing provider source. Scope: original reconstructed targets, smallest20pct three arms,137formations; independent initial-cash accounts at next official open, then that session's close mark. Two explicit assumed proportional fees0/10bps. No history compounding, sells, lot rules, corporate-action carry, financing or real execution claim.

1. RED tests on study entry requests: no replacing failed targets, missing/unknown status/limit/price leaves its budget unused, fractional-share assumption explicit, fees inside original budget, duplicate/invalid weights fail. GREEN request adapter only, no second cash/NAV ledger.
2. Source-bind Engine core+SDK at exact clean revision; read-only current source, not installed release admission. Fingerprint all consumed market inputs/provider Python files before/after. Provider owns cash/quantities/fees/marks; original weights determine fixed per-slot budgets. Supply hypothetical fractional fills at raw open only when quote observations pass declared gates. Source daily traded amount is ex-post support, so cannot certify09:30eligibility. Same-session close marks require every held name, unknown stays unresolved; no manufactured terminal NAV.
3. Run411group ×2fee independent paper accounts; retain all failed order reasons, cash and quantities outside Git. Independent reconstruction checks cash/holdings/fees/NAV from supplied fills, not real fill validity. Report account/interface support and fee-scenario arithmetic, not annualized/net strategy performance. Opening inventory is zero, so no inherited corporate-action entitlement is assumed. Closing holdings remain unsettled for future work.
4. Publish bilingual evidence, source-pinned aggregate and update SC008next action. Full tests/Ruff, one final branch review with consumer chart growth; CI and provider-before-consumer merge. Retain REPRODUCE/logs; no authoritative data or runtime pointer mutations.

Ruling: independent entry-day accounts are a bounded accounting integration before multi-day admission. Cost: this pilot cannot establish turnover, exit cost or long-run alpha, and must be extended rather than compounded as if it were a strategy backtest.

</details>

<details>
<summary>2026-11-29 · Small-cap input admission and research continuation</summary>

[2026-11-29-smallcap-readiness.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-29-smallcap-readiness.md)

# Small-cap input admission and research continuation

User scope: advance the existing thirty-task agenda, with actual retained-input work rather than restating tasks. Native execution in this session; no production trading or recurring job.

## Plan

1. Freeze the existing target artifact and resolve the current published data release to explicit paths/hashes. Preserve regular-file fingerprints before/after reads. Use only task-owned external output and DuckDB scratch; never rewrite authoritative inputs or current/latest pointers.
2. Build a tested target-admission diagnostic. Retain every frozen target; use official calendar adjacency, formation and entry/exit marks, status/availability, listing/delisting and price-limit observations. Final formation without a next frozen endpoint remains censored. Do not replace missing names, bridge calendars by security quotes, or equate observed prices with executable fills.
3. Run all target groups, independently reconstruct key counts/weights and inspect input capabilities for financial, industry and corporate-action evidence. Record exact availability versus certification limitations; report adjusted-price label coverage only as a price diagnostic, never account or net-alpha performance.
4. Quantify per-arm complete-group rates and missing/flagged weights. Use the results to decide what the shared-account and factor experiments can admit. Update affected tasks to partial only where new evidence exists; preserve blocked downstream gates.
5. Publish an exact, hash-bound reviewed aggregate record and reciprocal research notes; update the canonical agenda and the small-cap site source-pinned copy, with browser coverage of new progress. No source security rows, private locators or credentials are published.
6. Run required validation, fresh whole-branch review as required by executing-plans, resolve consequential findings, merge provider before consumer, verify the live page and clean only this task's worktrees/branches.

## Acceptance and pitfalls

- Missing/duplicate target or source keys fail closed; unsupported/censored endpoints stay distinct from zero returns.
- Observed status/price availability does not certify historical knowledge or settlement.
- All task updates name earned evidence; no completed net-account, calibrated impact, historical financial model or forward registration is inferred.
- Full source/manifest identities and reproduction records remain outside disposable scratch. Existing .venv and node_modules are reused, not adopted for deletion.

Task storage: DATA_ROOT/quant/quant-market-research/tasks/smallcap-readiness-20261129. Only its new duckdb-scratch directory is disposable after connections close and outputs/receipts are retained; no outputs/checkpoints/environments enter it. Python/pytest/Ruff caches in this task worktree are disposable at verified retirement. No source snapshots or old data are enrolled for deletion.

</details>

<details>
<summary>2026-11-29 · Matched target breadth and lagged-liquidity diagnostics</summary>

[2026-11-29-smallcap-target-liquidity.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-29-smallcap-target-liquidity.md)

# Matched target breadth and lagged-liquidity diagnostics

Authorized continuation of the thirty-task agenda. Provider research first, consumer publication second. No change to shared data or trading.

1. Add tested target comparisons on original smallest-20% cohorts, formation-only observed eligibility and common raw/residual finite-score support. Grid K=10,30,50,100,150,300,400; gamma=0,.5,1; entry/exit buffer=K/1.5K. Deterministic symbol ties, retain ranks within exit threshold, then fill. Shortfalls explicit. Compute normalized targets, effective holdings, max weight and half-L1 changes; no price drift or realized turnover claim. RED tests cover ties, normalization, common support, buffer and first transition.
2. Add a tested DuckDB lagged-ADV query using exactly20 official sessions strictly before formation. Missing/invalid amounts remain unknown; duplicate security/date quotes fail. Document source thousand-CNY amount conversion. At capital1m/10m/100m CNY and participation1/3/5%, summarize target-position/one-day budget ratios with coverage. This is a gross position funding proxy, not trade requests, exit simulation, impact calibration or capacity. Fingerprint input files before/after; public aggregate only.
3. Run retained source data, compare matched raw/residual, K/gamma/buffer cases without picking a winner. Publish bilingual report, exact aggregate, registry evidence and limitations. Full tests, Ruff, independent branch review and CI before merging.
4. Website: exact source-pinned evidence and a shared progressive enhancement for chart entrance/hover, requested during execution. Inspect current code first; keep static figures and reduced-motion behavior. Test replay on viewport entry, pointer/keyboard data access and no-JS behavior. Validate and merge provider before consumer; verify deployed hashes and clean only task resources.

Acceptance: reproducible observed-data diagnostics, not historical membership certification or executable performance. Net-account tasks retain their gates. Full raw and residual signals use the SAME formation support; buffering cannot import names outside current formation eligibility. Missing ADV never becomes zero capacity or a tradable observation. No interpolation of unknown source amounts. Record tried grid and paired differences, no optimization claim.

</details>

<details>
<summary>2026-11-30 · Size and Turnover</summary>

[2026-11-30-size-turnover.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-30-size-turnover.md)

# Size and Turnover Implementation Plan


**Goal:** Recompute an auditable size/turnover interaction diagnostic and publish reviewed aggregates.
**Architecture:** Research provider owns extraction, grouping and inference. Consumer website renders only a reviewed aggregate contract. No second risk engine or execution backtest.
**Tech Stack:** pandas/numpy/pyarrow, pytest; existing Astro/SVG website.
**Spec:** ../specs/2026-11-30-size-turnover.md

## Global constraints
External retained outputs; immutable input hashes around reads; no future-return group selection; no hidden missing-weight normalization in portfolio claims; English/Chinese reports; provider merges before consumer.

## Review focus
Calendar gaps and entry timing; deterministic tied groups; full formation membership before endpoint availability; paired time-series inference; public projection excludes identifiers and labels conditional results accurately.

- ☑ RED/GREEN tests for independent known interaction, future missingness, tie determinism, constant/missing signals, circular blocks and strict past windows.
- ☑ Implement src/market_research/size_turnover.py and scripts/run_size_turnover.py. Freeze per-file inputs and retain private extracted panel.
- ☑ Execute new external run; audit raw descriptor agreement and independent aggregate arithmetic. Record uncertainty, coverage and paired contrasts.
- ☐ Write bilingual findings and reviewed aggregate. Run provider checks and one fresh whole-branch review. Resolve important findings, merge provider PR.
- ☐ Register immutable provider source/hash in a-study-in-small-caps; add bilingual interactive observed-return/coverage chart with exact table. Full website validation, PR, merge and live acceptance.
- ☐ Retain reproducibility/results; retire only own caches, branches and worktrees.

</details>

<details>
<summary>2026-12-03 · BMLL offline controller</summary>

[2026-12-03-bmll-offline-controller.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-12-03-bmll-offline-controller.md)

# BMLL offline controller implementation plan

**Goal:** Exercise a bounded one-query lifecycle using injected transport and clock only.

**Architecture:** Standard-library controller with no network/CLI implementation; injected transport streams bytes with deadline and byte allowance. Default admission denies all effects. Synthetic tests drive warehouse/statement states. Existing runner remains unchanged.

**Scope:** No credentials, actual resource identity, private SQL/symbol/date scope or vendor results in public source. Execution approval remains external. No merge or live execution.

- ☐ Write failing lifecycle tests for deny-by-default, one-shot writes, lost responses, inclusive deadlines, byte limits, strict result identity, cancellation terminal confirmation and concurrency-aware stop.
- ☐ Implement `market_research.bounded_query` with immutable request/admission, transport/clock protocols and state receipts; no production adapter.
- ☐ Run offline tests, locked repository fixtures and Ruff; inspect failures and source boundary.
- ☐ Document transport obligations, limits and remaining billing authority in linked English/Chinese docs; commit and open Draft only.

Review focus: malformed metadata cannot authorize mutation; output capture cannot exceed budget; IDs from lost POST cannot be invented; shared concurrency blocks stop; result truncation never becomes data absence.

</details>
