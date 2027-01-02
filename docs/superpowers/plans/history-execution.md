# Execution and liquidity · Implementation history

The plans distinguish factor availability, delisting valuations and execution guards. Capacity estimates need a separate check of participation assumptions.

These are historical proposals. Task marks record the plan at the time. Check the current code and test results before relying on a step. Each filename links to the original revision.

<details>
<summary>2026-09-18 · Implement microcap missing-price repair audit</summary>

[2026-09-18-microcap-repair-full.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-18-microcap-repair-full.md)

# Implement microcap missing-price repair audit

## Goal

Deliver an evidence-backed microcap missing-price audit, labeled return sensitivities, freshness metadata, and web/documentation updates while keeping the strict NAV as the primary result.

## Architecture

- Reuse the existing pandas/DuckDB reconstruction outputs for strict, partial, and carry-return diagnostics.
- Add a small pure classification module that joins missing holdings to next observed quote, instruments, ST events, and optional suspend_d events.
- Add a report microcap-repair CLI command that writes reproducible CSV/JSON artifacts outside the Git repository by default.
- Publish only a reviewed, explicitly exploratory JSON summary to the web; do not replace the strict microcap NAV with a repaired curve.

## Tech stack

Python, pandas, DuckDB, pytest, Ruff, existing React/Vite web data manifest.

## Spec

See docs/superpowers/specs/2026-09-18-microcap-repair-full-design.md.

## Tasks

1. Implement pure missing-row evidence classification and unit tests.
2. Add the repair-audit CLI, report files, and integration tests.
3. Fetch/use the available TuShare suspend_d asset and run the full 2008–latest audit; preserve unresolved gaps.
4. Update microcap research docs and web freshness/quality metadata with the reviewed summary.
5. Run the full test/lint suite and targeted real-data smoke test.
6. Commit, create/merge the GitHub PR, and remove the feature branch/worktree after verification.

## Verification

- pytest -q
- ruff check src tests
- CLI report on the configured latest A-share data root.
- Assert strict primary output is unchanged and web JSON labels all repair outputs as exploratory.

</details>

<details>
<summary>2026-10-13 · Execution research</summary>

[2026-10-13-execution-research-upgrade.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-13-execution-research-upgrade.md)

# Execution research implementation plan

**Goal:** Make current execution evidence easier to read and run reproducible, funded minute execution scenarios on available historical data.

**Architecture:** Data ingestion and source fitness remain in quant-market-data-platform. A strategy-neutral opt-in minute execution mechanism lives in quant-platform. This repository owns public small-cap diagnostic targets, scenario comparisons and reviewed aggregate publication.

**Authorization:** The owner requested implementation of the preceding page, data and backtest recommendations. Retain existing private strategy and production boundaries. No real orders are placed.

## Constraints

- Separate task worktrees; merge providers before consumers; never publish a dependency on an unmerged branch.
- Inputs, detailed orders and generated results remain under configured external data roots. Public outputs contain reviewed aggregate fields only.
- Preserve static cost coverage and conditional-sample caveats. Neither historical bar execution nor reconstructed PIT establishes live capacity or causal impact.
- Decision data precede entry; minute OHLCV is an ex-post fill proxy, never an input to an earlier release schedule.
- Use raw execution prices, share volume and CNY amount; corporate cash/share rights and missing-event gates remain explicit.
- Current minute partitions cover complete 2024/2025 calendars, but only 185 sessions in 2023. Audit before claiming full coverage.

## Tasks

- ☑ Inspect repository instructions, assets and baseline research tests (33 passed).
- ☑ Consolidate the current web presentation; remove stale three-day display, preserve historical sources; validate both locales and mobile layout.
- ☑ Audit source coverage and reuse historical constraints; download only missing eligible source slices into a new task directory.
- ☑ Add opt-in generic minute execution with fixed release schedule, latency, per-bar volume cap, cash, fees, lots, T+1, limit rules, pending order lifecycle and corporate rights. Test temporal and accounting invariants.
- ☑ Add research input preparation with dated eligibility, raw marks, corporate-event validation, buffer and rebalance variants, minute coverage and explicit source hashes.
- ☑ Run 2024 H2/2025 public small-cap scenarios with capital, frequency, buffer and execution-window comparisons. Keep any incomplete run visibly incomplete.
- ☑ Validate private ledgers; publish reviewed aggregates and methodology on the existing execution topic.
- ☐ Run required checks, review combined changes, commit/PR/merge providers first, verify deployment and clean only task resources.

## Review focus

Future records must not change prior fills; incomplete dividends must not vanish; volume cannot be reused by sibling orders; zero/partial fills cannot disappear; fees must alter funded orders; unknown eligibility and missing source days cannot be treated as normal trading.

## Reviewed outcome

18 scenarios completed across 125-session 2024 H2 and 243-session 2025, independently audited with zero ledger errors. Full 2024 remains blocked by 21 unresolved factor events after re-observation; 2023 minute coverage remains partial. See [methodology](../../execution-minute-study.md). Data provider PR #91 merged at `52179bab37e73012e43bcde92d0cf439cc86bbc8`. Public presentation removes stale three-day panels while retaining archival sources.

Execution provider PR #153 merged at `fc718cb23b622ebb96d20da1e20e9311e5c4e4f2`. Formal locked install passes 356 research tests; provider passes 1727 tests (13 skips), data owner 1174 (1 skip). Website passes 135 unit tests, static verification and 16 affected browser checks, including 8 execution-topic checks. Final remote publication verification remains pending.

</details>

<details>
<summary>2026-10-13 · Factor evidence and full-2024 execution exploration</summary>

[2026-10-13-factor-resolution.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-13-factor-resolution.md)

# Factor evidence and full-2024 execution exploration

> **For agentic workers:** Execute with superpowers:executing-plans; obtain a whole-branch review before integration.

**Goal:** Resolve factor alarms with inspectable source evidence and attempt funded full-2024 execution pilots before expanding the matrix.

**Architecture:** Vendor inputs remain under the data owner's external research directory. Research-side validation checks actual reobservations and independent price/action evidence; it never modifies raw factors or invents cash/share rights. The minute engine stays pinned to its merged provider revision.

**Tech Stack:** Python, pandas, DuckDB, existing minute execution provider.

**Spec:** User-approved sequence: classify anomalies; distinguish factor alarms from incomplete economic accounting; run CNY 1m/10m pilots, then nine scenarios only if checks pass.

## Constraints and review focus

- Preserve production data, current/latest pointers and published results.
- A rounding-compatible pattern is not proof of supplier internals.
- Cross-vendor factor baselines cannot be spliced; check adjacent changes and economic events.
- Any source correction must recheck the full study window, including boundary transitions and newly introduced alarms.
- Only verified source-bound evidence may account for an otherwise unexplained factor change. Unknown corporate entitlements and missing held marks still block.
- Partial scenario runs cannot become complete/public matrices.
- Keep original code/input/output hashes and fresh outputs in separate task directories.

## Tasks

- ☑ Inspect clean repository and create isolated task worktree; baseline 16 relevant tests pass.
- ☑ Complete full-window alarm inventory and per-key cross-source evidence, including remaining ten original keys.
- ☑ Add tested source-bound factor evidence validation in `studies/ashare_execution_costs/factor_evidence.py`; keep default gate unchanged.
- ☑ Add optional evidence and selective pilot CLI in `scripts/run_execution_cost_minute.py`; hash the validator and retain complete-matrix rules.
- ☑ Prepare a new full-2024 input directory; validate every selected symbol, trading day, action and suspension mark.
- ☑ Run fees_1m and fees_10m pilots; both fail missing held-position valuation. Do not extend to nine while accounting is incomplete. Independent ledger review is retained separately.
- ☐ Record results and remaining uncertainty in bilingual methodology; test/PR/merge reviewed code, preserve external raw records and clean only this task's resources.

## Rulings

The user explicitly authorized the proposed execution sequence; no repeated plan approval is required. Publication of new annual numerical results is conditional on complete provenance and independent review, not on finishing a run.

Ruling: keep canonical factors and explain original keys individually; a four-day fresh splice creates new June24 alarms. The scope is raw-account event screening, not source formula correction. Whole-branch gate review caught alarm-disappearance bypass; applicable original-key binding and finite-positive checks now precede screening, with red/green regressions. Baseline16; final locked research suite372 passes before preparation.

Full-year inputs prepared: 242 sessions, 109 selected securities, 6,216,836 observed minute bars, 25 modeled corporate events and zero unverified events. 143 nontradable suspension marks, maximum50 calendar days; complete active terminal-book coverage. Both fee pilots started; all new numerical results remain private pending ledger review.

Both pilots are incomplete: three legally retained delisted holdings lack verified marks or cash disposition; 127 sessions lack complete NAV. Primary notices and all 242 daily/minute partitions were checked. No new impairment assumption or post-hoc NAV repair is introduced.

</details>

<details>
<summary>2026-10-14 · Explicit nontrading valuation events</summary>

[2026-10-14-execution-delist-valuation.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-14-execution-delist-valuation.md)

# Explicit nontrading valuation events

**Goal:** Separate declared nontrading valuations from executable bars without changing cash, legal holdings or default missing-mark rejection.

**Architecture:** A timezone-aware valuation event establishes a nontrading state and a per-share mark at its effective time. Later valuation events may change that mark but never make the instrument tradable. Apply events before sizing and at their own timeline instants. Retain event provenance, source time and a valuation ledger. Research assembles declared impairment/observed-price policies outside the provider and reruns funded pilots in fresh external directories.

**Authorization:** The user requested implementation exploration after the four-step recommendation: independent valuation events; CNY 1m/10m full impairment pilots; separately qualified quote scenario; disposal only after separate rules. No actual disposal is in this scope.

**Constraints:** No vendor records in provider; preserve defaults, corporate entitlements, quantity, cash and old studies. Reject duplicate/invalid events and conflicting executable bars. Mark source times remain inspectable; no future price backfill. Zero marks cannot cause division by zero for positive targets. Event-based nontrading eligibility cancels affected orders and blocks new trading. A recognized persistent event mark is explicitly an assumption, not an observed daily quote.

- ☑ Add synthetic red tests for zero/nonzero valuation, causal event timing, persistent explicit marks, unaffected missing marks, no cash/share mutations, no affected fills, positive target guard, receivables, duplicate/invalid/conflicting inputs.
- ☑ Implement event contract, lifecycle, valuation ledger and provenance; keep no-event behavior unchanged.
- ☑ Validate full provider suite and lint; independently review, PR and merge provider before pinning consumer.
- ☑ Add source-bound research policy assembly, receipt/fingerprint/CLI support and regression tests; default unchanged and scenarios labeled.
- ☑ Freshly rerun two capital pilots under explicit full impairment; independently reconstruct all ledgers. Observe-price scenario remains qualified by single-source evidence and gap rules.
- ☐ Record reviewed outcomes/limitations, validate and merge consumer; keep incomplete matrices nonpublic and preserve original 18 results.

Decision: exact legal-date availability remains unknown for one stock, so strict modes reject. Added explicitly declared first-session-after-confirmed-termination modes, retaining this limitation. Source facts and native quotes are hash-bound; quote availability is next-calendar-day09:00 and recognition moves to the actual session calendar. Two alternatives x two capitals complete and independently reconstruct 242 sessions each with zero accounting errors; no event creates cash or removes legal inventory. Each policy remains two of nine, unpublished. Provider PR154 merged63abaf53; installed merged source hashes equal frozen run hashes.

</details>

<details>
<summary>2026-10-14 · Causal risk guards and executable exits</summary>

[2026-10-14-execution-risk-guards.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-14-execution-risk-guards.md)

# Causal risk guards and executable exits

**Goal:** Compare the preserved small-cap baseline with an explicit risk-guard variant, including trapped holdings and executable exits.

**Authorization:** User approved the proposed sequence: preserve baseline, add dated risk guards, enforce real execution constraints, and independently cross-check successor-board quotes.

**Architecture:** Research-side target generation adds a prior-close minimum price hypothesis, availability-aware ST validation and hash-bound confirmed termination decisions. The existing minute provider already handles sell attempts, T+1, limits, participation and cash conservation. Do not fabricate a successful exit or remove inventory. Use the same full-impairment and optional single-source-quote valuation assumptions for matched comparisons.

**Scope:** Daily rebalancing, CNY 1m and CNY 10m first. A CNY1 prior-close threshold is an explicit experimental parameter, not a universal statutory face value. Signals use prior-session information; announcement guards are known by decision time. No ex-post three-name exclusion or later-date membership filtering.

- ☑ Inspect baseline: ST/name/suspension eligibility exists. Two names entered below CNY1; the third entered before ST information and later lacked an executable sale.
- ☑ Add tested research risk-target API without changing default targets; availability, future invariance, threshold boundary, buffering and reason audit.
- ☑ Bind full-universe inputs and inspect any additional selected securities; complete source/action/suspension coverage before running. Save and hash the full panel, require exact original selected rows, disclose missing historical full-universe archive.
- ☑ Run matched risk-guard capital pilots and compare with source-identical preserved baselines, including failed exits, retained shares, fees and NAV. Both arms use four declarations; the added unheld Jielong event creates zero-quantity blocked order records only.
- ☑ Independently reconstruct accounts and causal signal/exit timing; distinguish emitted orders from fills. Four complete account reconstructions pass; retain the first strict-artifact diagnostic and explain generated IDs/annotations and target ordering separately.
- ☑ Bounded successor-board price cross-check; preserve unresolved observations and field-unit limitations. No independently established historical closing trades; chart corroboration and lot/tick rules remain insufficient.
- ☐ Bilingual explanation, relevant checks, reviewed PR/merge/publication and cleanup of this task only.

</details>

<details>
<summary>2026-10-16 · Unified Capacity Research</summary>

[2026-10-16-capacity-unified.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-16-capacity-unified.md)

# Unified Capacity Research Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans inline; the owner authorized execution of the recommended design. Steps use checkbox syntax.

**Goal:** Present liquidity, costs, and capacity coherently and repair theme and metric errors.

**Architecture:** A canonical liquidity entry composes existing execution evidence with a shared interactive liquidity explorer. Pure data checks quarantine inconsistent market snapshots without changing historical numbers.

**Tech Stack:** Astro, React, TypeScript, ECharts, Node test runner, Playwright.

**Spec:** `docs/superpowers/specs/2026-10-16-capacity-unified-design.md`

## Global Constraints

- Missing metrics remain missing; no guessed correction of historical aggregates.
- Default English with explicit Chinese selection, using locale catalogs.
- No raw vendor data or private paths enter published assets.
- Preserve existing study anchors and reviewed aggregates.

## Review Focus

- Missing P90 must not become a different metric.
- Pending period must not fall back to latest data.
- Conflicting counts must remove a market from comparisons.
- Dark-mode accented cards, badges, and period panels must remain readable.
- Older URLs, locale changes, and mobile layouts must remain usable.

### Task 1: Shared-surface themes

Files: `web/src/styles.css`, `web/tests/e2e/capacity-research.spec.ts`.

- ☑ Reproduce dark-mode surface defects with computed-color assertions.
- ☑ Replace affected backgrounds and borders with semantic variables, including accented statistics.
- ☑ Check both themes and viewport sizes in the browser.

### Task 2: Liquidity data checks and explorer

Files: `web/src/lib/liquidity-quality.ts`, `web/src/liquidity-quality.test.mjs`, `web/src/content/liquidity-research-copy.ts`, `web/src/components/react/liquidity-page.tsx`.

Interfaces: `auditLiquidityMarket(market)` returns stable issue codes; `liquidityComparison(markets, bucket, metric)` returns rows with null for unavailable values; `mechanicalOrderBudget(turnover, participation, days)` returns the arithmetic budget.

- ☑ Test missing P90, conflicting totals, pending periods, aligned bucket selections, and calculator bounds.
- ☑ Implement checks and linked controls; show stock counts separately from observations.
- ☑ Publish the quality matrix, exclusion reasons, dates and inherited-lineage limitations.

### Task 3: Unified reading and research notes

Files: liquidity/cross-market/execution Astro routes, `CapacityResearch.astro`, shared locale/registry entries, bilingual research audit notes.

- ☑ Compose one canonical entry with existing execution evidence and topic anchors.
- ☑ Keep existing routes usable and link to the unified entry.
- ☑ Add evidence-stage notes and a bilingual audit record with reproducible checks and outstanding data work.
- ☑ Update navigation labels without discarding detail pages.

### Task 4: Validate and deliver

- ☑ Run web tests, build and static verification, focused browser coverage, and diff checks.
- ☑ Inspect changes for private paths, unintended data changes, and parallel-task conflicts.
- ☑ Commit, push, open PR, validate against latest main, merge and clean up only this task's worktree.

## Execution ledger

- Owner approved the audit recommendation and execution; no additional design or integration approval requested because workspace instructions authorize the PR workflow.
- Ruling: quarantine inconsistent inherited A-share values instead of choosing a conflicting total; neither source total is proven correct.
- Ruling: historical raw inputs and real-order calibration are evidence gaps, not fabricated additions. Audit scope and follow-up gates are visible in bilingual notes.
- Baseline: 38/39 Node file tests passed in sandbox; the failure was child-process EPERM. Re-running with process permission passed all actual unit tests.
- Independent review found a remaining embedded microcap liquidity view and calculator overflow; both fixed with regression coverage.
- Browser testing exposed locale loss on new links, exact control-label ambiguity and an English-loading/Chinese hydration mismatch. Links preserve explicit locale, controls have explicit accessible names, and the data-less server island now uses a localized fallback with client-only rendering.
- Updated against `origin/main` fe08e6e, preserving the separately merged microcap hub; its market link now targets the canonical entry.
- Combined-main validation exposed an obsolete source-text assertion for the renamed microcap hub. Updated that assertion to the current reader-facing label; numerical and behavioral expectations remain intact.

- Final local validation: 140 Node unit tests, 99 related browser tests, Astro build with zero diagnostics, static-site verification and diff whitespace check passed. Dark preview inspected visually. Independent review has no remaining Critical/Important findings.
- PR CI ran all 135 browser tests and found one additional old-title assertion in the direct-route smoke test (134 passed). Updated the expected unified title; rerunning the entire browser suite rather than skipping that check.
- Final full browser rerun: all 135 tests passed, including direct-route refresh with the unified title.
- Ruling: isolate workflow concurrency by PR number or branch ref. The fixed `pages` group cancelled this PR when the independent legacy-study task pushed. Same-PR obsolete runs still cancel; main push/dispatch still share one main-ref group. Permissions, required checks and deployment conditions are unchanged. This one-line CI correction is necessary to finish both authorized tasks without cancelling another task's run.

</details>

<details>
<summary>2026-10-16 · Liquidity Evidence Rebuild</summary>

[2026-10-16-liquidity-rebuild.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-16-liquidity-rebuild.md)

# Liquidity Evidence Rebuild Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans inline. The owner authorized progression of the previously identified evidence gaps.

**Goal:** Replace unverifiable historical comparisons with reproducible, audited descriptive evidence from available local inputs.

**Architecture:** DuckDB normalizes read-only market inputs into task-specific research intermediates. Tested liquidity feature/aggregation functions and a reviewed exporter produce small public summaries; the existing interactive explorer displays provenance, grain and coverage.

**Tech Stack:** Python, DuckDB, pandas, Parquet, Jupyter, Astro/React/TypeScript, Playwright.

**Spec:** `docs/superpowers/specs/2026-10-16-liquidity-rebuild-design.md`

## Global Constraints

- Inputs remain read-only; task outputs use the owning project's external data directory.
- No raw vendor rows, security identifiers or private paths in published summaries.
- Prior 20 contiguous observed market sessions; no current-session turnover.
- FX date strictly earlier than observation date; no guessed correction of old totals.
- Retrospective/exploratory evidence is not calibrated executable capacity or historical PIT proof.

## Review Focus

- Duplicate security/date keys and one-to-many valuation joins must fail explicitly.
- Missing sessions cannot silently become zero turnover or extend the rolling window.
- Pooled unique stock counts can overlap buckets; security-day observations must reconcile.
- JP share coverage and historical eligibility limitations must remain visible.
- Pending/absent markets cannot be substituted with a different date or source.

### Task 1: Source receipts and feature contract

Files: `src/market_research/liquidity_rebuild.py`, `tests/test_liquidity_rebuild.py`, `scripts/rebuild_liquidity_evidence.py`.

- ☑ Test lagged native mean/median turnover, calendar continuity, prior cap, duplicate keys and strict-prior FX conversion.
- ☑ Normalize bounded local input columns and expose source profiles, exclusion counts and immutable receipts.
- ☑ Generate four-market feature intermediates with no changes to source assets.

### Task 2: Aggregate, independently review and publish

- ☑ Test latest/common-date snapshots, pooled security-day grain, empty groups and publication boundaries.
- ☑ Generate source-hashed external results and a companion review notebook.
- ☑ Independently recompute published counts/quantiles and archive the inherited release.
- ☑ Publish reviewed aggregates and method/coverage metadata only.

### Task 3: Website and research evidence

Files: liquidity types/quality checks/explorer/catalog, bilingual audit notes and existing execution source receipts.

- ☑ Display rebuilt metrics, actual common dates, historical windows and market-specific data/FX/coverage limitations.
- ☑ Keep inherited conflicts accessible as history rather than current conclusions.
- ☑ Investigate saved missing-minute evidence and record supported results without changing execution measurements.

### Task 4: Delivery

- ☑ Run Python, lint, web, build/static and browser validation.
- ☑ Independent read-only review and repair findings.
- ☐ Validate against current main, commit/push/PR/CI/merge, verify live page and clean only this task.

## Evidence collected

- Reviewed proposal SHA-256: `59eb7b76315cd0dddc90d557c377a662c5bb71aa70e0e3eef1daf33d94199b91`.
- Independent aggregate review: 760 cells; overlapping publication views explicitly disclosed.
- Source-window review: 48 stocks, 960 preceding rows, 336 numerical cells.
- Executed 13-cell notebook; inspected exported figures and corrected misleading bucket math typography and exclusion colors.
- Sparse source dates discovered in initial proposal; initial proposal never published; corrected calendar run and regression test reviewed.
- Code reviewer found no blocking defects; source-format hash mismatch resolved with verified AST/hash mapping and bilingual disclosure.
- Initial validation: 527 Python tests passed, 1 optional dependency skip; Ruff passed; 150 web unit tests; 141 browser tests; Astro 0 errors/warnings and static verification passed.
- Target main advanced during the task; combine and validate before merge.

- Combined validation at target `79fde7f`: 152 web unit tests and 142 browser tests passed; Astro 0 errors/warnings and static boundary validation passed. Python implementation unchanged by target integration. Desktop/phone Chinese dark-mode screenshots inspected without page overflow.

</details>
