# Commodity studies · Implementation history

Compare the first design with the forward protocol before reading the later extensions. A planned observation is not a recorded return.

These are historical proposals. Task marks record the plan at the time. Check the current code and test results before relying on a step. Each filename links to the original revision.

<details>
<summary>2026-11-07 · Commodity and equity first-round research</summary>

[2026-11-07-commodity-round1.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-07-commodity-round1.md)

# Commodity and equity first-round research implementation plan

**Goal:** Turn the registered protocol into a reproducible coverage audit and the first defensible common-sample comparison.

**Architecture:** Preserve supplier responses and acquisition recipes under the data owner's task directory. Research consumes hashed frozen responses through a study-local reader. Publish only reviewed aggregates and clear unresolved evidence; preserve the existing asset-return release.

**Tech stack:** Python, pandas, pytest, JSON receipts, existing Astro Markdown routes.

**Spec:** `docs/research/asset-returns/china-commodity-equity.md`.

## Constraints and review focus

- Do not read credentials into logs, copy raw data into Git, change shared data aliases, or modify production.
- Missing or denied endpoints must remain explicit; annual chunks must not silently truncate.
- Validate independent trading calendars, internal gaps, month-end endpoints and mixed series identities.
- Total returns, commodity index returns and investable account returns remain separate.
- Portfolio returns use beginning weights and drift between actual rebalance dates; costs are labeled hypothetical.
- Unrecovered episodes remain censored; incomplete months and missing holding windows cannot become complete results.

## Tasks

- ☑ Acquire a bounded endpoint probe using existing private configuration loading. Freeze responses, request parameters, retrieval times and hashes under the data owner. Inspect methodology and publisher cross-check sources.
- ☑ Add failing synthetic tests in `tests/studies/test_commodity_equity.py` covering hash integrity, duplicate/invalid data, missing calendar sessions, monthly endpoint selection, compounding, drift/rebalancing and recovery censoring. Run them to confirm failure, then implement `src/market_research/studies/commodity_equity/{inputs,analysis,run}.py` with a frozen-input CLI and external output requirement.
- ☑ Acquire annual data batches only for usable sources; reuse existing owner equity/calendar receipts by reference when appropriate. Run the audited analysis, retain unresolved semantic/coverage checks and independent reconciliations.
- ☑ Update bilingual topic documents, benchmark identities and conclusion register with reviewed aggregates or explicit blocking evidence. Add reproducible commands and source receipts without raw data or local machine paths.
- ☐ Run relevant Python and web checks, review the whole diff, commit, push, create PR and merge only after remote checks pass against current main. Clean only this task's branch/worktree.

All steps execute inline under the user's request to advance the remaining work. Independently review the completed implementation before publishing.

Validation before PR: 952 Python passed /22 optional-provider skips; 332 web passed; Ruff, Astro build, static boundary and evidence bindings passed. Independent code and evidence review complete; calendar and public return-basis findings resolved. Remote checks and merge remain pending.

</details>

<details>
<summary>2026-11-08 · Investable proxies and prospective commodity observations</summary>

[2026-11-08-commodity-forward.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-08-commodity-forward.md)

# Investable proxies and prospective commodity observations

The owner requested all four proposed follow-ups. Execute inline in this isolated worktree; preserve earlier evidence snapshots.

1. Test and implement a funded stock/product/cash account. Include initial/final trades and monthly rebalancing, fixed 0/10/50 bp per-side traded-notional costs, 80/20 allocation, zero and lagged-rate cash controls. Use adjusted market-price proxies from each actual ETF on exact audited common sessions. NAV premiums are retrospective diagnostics, never trading signals. Existing ETF alternatives have distinct benchmarks and are not NHCI replicas.
2. On the frozen long panel, report fixed start dates and 252/504/756-session estimation sensitivities, separately matching common evaluation dates. Include 2008 stress where sufficient prior history exists. No selecting a winner or pretending warmup estimates exist before observation.
3. Inventory existing context snapshots, aliases and scheduled consumers. Configure a bounded daily collector using an existing stable owner release and its configuration launcher, recording actual captures and operating status. No task-worktree scheduler, shared publication updates or historical backdating.
4. Freeze a prospective paper-observation protocol before its first eligible trade. Separate observable paper marks from simulated costs, fixed initial capital and weights, no real orders. Store private registry/receipts outside Git and expose only reviewed aggregate readiness. Zero completed forward windows initially.
5. Add bilingual fourth-round reports, source/code/result bindings and website presentation. Run relevant regressions, full required gates and independent review. Commit, PR, required checks, merge, verify deployment and clean this task only.

Implementation choices follow current repository interfaces. Sources with missing own-calendar sessions or unverified factors are excluded rather than filled. A collection job's enabled state and actual successful sealed runs are separate evidence. Production policy/configuration stays outside Git; source repositories contain only reusable methods and reports.

</details>

<details>
<summary>2026-11-08 · Commodity follow-up exploration plan</summary>

[2026-11-08-commodity-four-line-exploration.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-08-commodity-four-line-exploration.md)

# Commodity follow-up exploration plan

**Goal:** Explore allocation robustness, implementation, source evidence and macro environments without extending first-round claims beyond their evidence.

**Architecture:** Reuse the hash-frozen first-round owner bundle. Keep new supplier responses and original publisher documents in a new data-owner task; preserve complete runs outside Git. Add focused study modules and reviewed bilingual findings to the existing topic.

**Spec:** The four next steps approved in conversation, and `docs/research/asset-returns/china-commodity-equity.md`.

**Execution:** Inline implementation, synthetic regression tests first, then independent final code/evidence review. Existing task authorization covers implementation, PR and merge subject to repository checks.

## Fixed research choices

- Primary 2006-12-29–2025-12-31 equity-total-return/commodity-index panel remains frozen. Report annual and monthly rebalancing, commodity weights 10/20/30/40%, all complete rolling 60/120-month windows, annual-entry cohorts and contiguous subperiods. Do not optimize weights or splice removed crises into fake continuous histories.
- Count windows improving CAGR, maximum drawdown, both and neither against identical stock-only windows. Report failures and exact sample counts; overlapping windows are descriptive.
- Compute the extra annual wealth drag that exhausts the 80/20 gross advantage. Distinguish total-portfolio drag from a fee on traded notional. Rebalance-cost and collateral-rate scenarios are hypothetical, not executable fills or guaranteed cash returns.
- Inspect 159980/159981/159985 commodity ETFs, with issuer benchmark identities, NAV, distributions, market adjustments and actual common coverage. Their sector exposures cannot represent NHCI tracking. CTA availability is audited; no survivorship-biased handpicked NAV history is substituted for a complete CTA universe.
- Requery precise source gaps and inspect additional original Nanhua reports/methodology versions. New observations do not overwrite old responses or silently fill frozen runs.
- Macro regime thresholds are fixed at manufacturing PMI 50 and PPI YoY 0. Separate revised-snapshot lag diagnostics, release-event reconstructions and truly timestamped historical observations. A date label alone cannot establish historical vintage. Use actual decision sessions and strictly prior availability; no same-month publication lookahead or causal/predictive claim.

## Tasks and files

- ☑ Freeze bounded macro, cash-rate, ETF and evidence probes with parameter/hash receipts under a new owner task.
- ☑ Add failing tests in `tests/studies/test_commodity_followup.py` for window resets, missing months, joint improvement counts, cost breakeven, cash double counting, macro availability and benchmark identity. Implement focused `robustness.py`, `implementation.py`, `regimes.py` and a frozen-input follow-up runner under `src/market_research/studies/commodity_equity/`.
- ☑ Run each research line, independently reconcile selected results, preserve failures and produce one reviewed aggregate plus bilingual findings/validation records. Add a source-backed visualization using existing site facilities if useful.
- ☐ Complete Python/web checks, independent review, commit/push/PR, remote required checks and merge; clean only this task's resources.

## Review focus

Window-specific starting weights, daily versus monthly drawdown scope, complete endpoint calendars, equal fee conventions on comparators, cash included once, actual fund distribution timing, denominator/sample selection, future economic releases and unverifiable historical revisions, supplier row caps and mixed benchmarks, raw-data/privacy boundaries.

Ruling: Release-event values retrieved now remain unverified vintages even with publication dates; strict historical admission is empty. This permits descriptive reconstruction but no timing claim. Cash/ETF comparisons remain proxy scenarios, not full contract execution.

Local Python verification: 962 passed, 22 optional-provider skips; targeted10 passed; Ruff passed. Independent review timestamp issue resolved and12 selected window paths reconciled against first-round daily engine. 332 web tests, Astro build, static boundary, source/figure hashes and final independent evidence review passed. Remote checks and merge remain pending.

</details>

<details>
<summary>2026-11-08 · Commodity research continuation</summary>

[2026-11-08-commodity-next.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-08-commodity-next.md)

# Commodity research continuation

The owner requested exploration of all four previously proposed lines. Continue inline in an isolated task worktree and preserve frozen earlier evidence.

## Design and boundaries

Use the existing Astro website and bilingual catalogs. Add a source-bound interactive reader for reviewed aggregates, rather than transmitting supplier prices to the browser. Add an equal-exposure cash control and lagged volatility matching on the existing audited daily panel. Matching realized drawdown is descriptive only and is not an implementable rule. Test one predeclared soymeal futures roll using real individual contracts, integer lots and explicit cost/margin scenarios; settlement-price accounting does not establish executable fills. Reuse the data owner's immutable context capture facility for the first prospective PMI/PPI/schedule snapshots, without publishing shared aliases or installing a task-worktree scheduler.

## Tasks

- ☑ Test and implement equal-risk diagnostics with only past observations for decisions; compare identical dates and zero cash yield, and disclose warmup.
- ☑ Fetch and hash contract-level soymeal inputs under the data owner; test integer-lot settlement accounting, roll fees and margin insufficiency. Record missing/ambiguous inputs explicitly.
- ☑ Capture prospective macro raw snapshots with actual retrieval timestamps using existing owner code; record coverage and a stable repeat command.
- ☑ Add bilingual interactive selectors for horizon, commodity weight and rebalancing, plus cost, ETF and new evidence tables. Bind public values to reviewed results; verify changes in browser.
- ☑ Run Python and website gates, obtain independent review, commit and PR, wait for required checks, merge and clean only task resources.

## Review focus

Lookahead in volatility estimates or roll selection; fixed cash accounting and comparable dates; integer rounding/fees/initial and final trades; revised macro values never backdated; locale/base-path and control-to-source parity.

Implementation complete. Local checks and independent review are recorded in the study validation; required remote checks and merge are tracked in the PR.

</details>
