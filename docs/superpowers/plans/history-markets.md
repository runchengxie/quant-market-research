# Cross-market evidence and asset returns · Implementation history

For overseas lead and lag tests, check source timing first. The later asset studies cover return definitions, robustness and decision risk.

These are historical proposals. Task marks record the plan at the time. Check the current code and test results before relying on a step. Each filename links to the original revision.

<details>
<summary>2026-10-18 · Overseas lead-lag robustness and publication plan</summary>

[2026-10-18-overseas-leadlag-robustness.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-18-overseas-leadlag-robustness.md)

# Overseas lead-lag robustness and publication plan

**Goal:** Extend the exploratory index forecast into a documented, reproducible chronological comparison and publish reviewed aggregate findings.

**Architecture:** General research methods live in this public repository. Provider inputs, retrieval receipts, joined timing rows, daily forecasts and simulation results stay in external task directories. The website consumes an explicit aggregate allowlist.

**Scope authorized by the user:** Historical signal availability, FX/common-market controls, multiple time splits, ETF or futures proxies, cost sensitivity, and publication. Execute within the current session.

## Constraints and decisions

- Historical retrieval vintages are unavailable. Preserve this limitation; calendar-derived availability is an assumption, never proof of historical API availability.
- Freeze 08:45 Shanghai decisions. Convert overseas session closes with local time zones and DST; defer GMT-labelled FX bars until their day has ended plus one hour. Also delay all external inputs by one A-share session as a sensitivity.
- Compare domestic-plus-FX, plus-SPX, and plus-Asian-market models on identical rows. Use expanding annual fits with training-only normalization and purge labels unavailable at the test cutoff. Historical periods already inspected are retrospective, not fresh holdouts.
- Use 510300 and 512480 with adjustment factors. The semiconductor ETF tracks a different benchmark from the SW industry index. Ordinary domestic equity ETFs require T+1: evaluate next-open exits, not same-day round trips.
- Costs apply to changes in position, including terminal liquidation. Show round-trip 0/5/10/20/40 bp and budget/minimum-commission/slippage sensitivities with prior ADV admission and conservative limit-price guards. This is a daily-bar proxy, not a certified fill replay.
- Publish methods and aggregate fold/cost results in English and Chinese with source links and a public research topic. Keep raw histories, local paths, daily predictions and credentials out of public projections.

## Tasks

- ☑ Implement availability joins, annual model comparisons and T+1 ETF sensitivity accounting; cover DST, FX date boundaries, label purging, adjustment and turnover with regression tests.
- ☑ Run against authorized provider pulls; independently check key arithmetic, temporal bounds and source joins. Save external run receipts and hashes.
- ☑ Write reviewed research notes, add a bilingual topic and aggregate-only snapshot, and validate links, locale rendering and public data boundaries.
- ☐ Run affected Python and web checks, create a PR, satisfy required checks, merge and verify the deployed Pages route before cleanup.

</details>

<details>
<summary>2026-10-19 · Overseas cost sensitivity</summary>

[2026-10-19-overseas-interactive.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-19-overseas-interactive.md)

# Overseas cost sensitivity implementation plan

**Goal:** Explore reviewed cost scenarios by ETF and input delay with exact values.
**Architecture:** A dedicated React island renders existing flat-bp aggregates with ECharts and an accessible table. The existing SVG remains a fallback and download.
**Tech Stack:** Astro, React, ECharts, existing reviewed JSON.
**Spec:** Authorized parent task: preserve research values, conclusions, sample differences and partial-2026 limits; English default with Chinese switch.

- ☑ Add locale copy and cost-row adapter; verify filtering and missing values.
- ☑ Build chart with ETF/delay controls, legend, exact hover and responsive theme support; integrate with overseas page.
- ☑ Run relevant and complete web tests, build:pages, browser interaction checks on port 4488; commit and open PR without merging.

Review focus: missing values stay missing; each lag/ETF filters only real observations; legend operates without changing source data; language and theme changes redraw; no-JS readers retain SVG and numeric evidence.

Validation: 249 web tests passed; build:pages passed with zero Astro diagnostics and static verification; two Chromium tests passed on dedicated port 4488, covering real locale switching, dark mobile layout, exact reviewed tooltip/table values, ETF/delay controls and no-JavaScript fallback. Reviewed JSON and SVG are unchanged.

Follow-up review: merged current main including ST evidence PR #218. Browser coverage now clicks the actual canvas legend, verifies omitted-rule tooltip behavior, uses the real theme button with persisted dark preference, and asserts dark body RGB after mobile resize. ETF and lag selections persist across the real language navigation. Rebuilt and repeated all 249 unit tests plus both Chromium cases successfully.

Numeric-axis review: the 80 flat-bp scenarios use [cost, value] coordinates on a 0–40 bp value axis, with null outcomes retained. Browser assertions pin the proportional 10/20/40 bp positions and hover at the actual 10 bp coordinate. Dedicated light-desktop and dark-mobile chart screenshots are retained outside the repository; tooltip text contrast and numeric-grid theme colors are explicit.

Final integration: normally merged main through financial-template coverage PR #219, reran all 249 web tests and build:pages. Updated the pre-existing overseas smoke test to check the interactive canvas and retained SVG download, replacing its obsolete visible-image assertion.

</details>

<details>
<summary>2026-10-29 · Overseas source results documentation plan</summary>

[2026-10-29-overseas-source-results.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-29-overseas-source-results.md)

# Overseas source results documentation plan

**Goal:** Preserve the completed exploratory source audit and experiments in bilingual research notes.

**Design:** Add English and Chinese experiment notes, linking from the earlier missing-input inventory while preserving its historical content. Summaries are transcribed from external diagnostics; raw histories, manifests, predictions, acquisition scripts and detailed receipts remain external. No exporter, business logic, website selection or shared pointer changes.

- ☑ Verify source acquisition QA, generating revision, manifest hashes and exact experiment sample bounds.
- ☑ Document all comparisons, annual variability and comparative ETF cost/delay outcomes with limitations.
- ☑ Link the chronological update and document reproduction and provider boundaries.
- ☑ Validate reported numbers against external receipts; check local links, whitespace and private-path/raw-price exclusion; commit docs only.

**Review focus:** Percent versus decimal units; delayed forecast count versus simulation rows; price-index versus adjusted ETF semantics; historical availability assumptions versus observed retrieval; account-specific Alpaca feeds remain untested.

Validation: all 36 bilingual comparison rows, 24 cost rows and six manifest hashes match external diagnostics; local links and private-path exclusion pass; `git diff --check` passes; scoped overseas regression tests: 26 passed. No code changes, new tests or web build are needed for these research Markdown notes.

</details>

<details>
<summary>2026-10-29 · Implementation plan</summary>

[2026-10-29-overseas-theme-evidence.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-29-overseas-theme-evidence.md)

# Implementation plan

1. Add failing tests for fold-local semiconductor beta residuals, label purging and evidence validation.
2. Implement a separate theme module reusing existing timing, OLS, paired uncertainty and ETF replay primitives.
3. Add a manifest-driven CLI with SHA256 provenance and a validated JSON exporter.
4. Inventory existing external histories without changing shared pointers; execute only with vetted theme inputs.
5. Document English/Chinese usage, exact publication schema and missing inputs. Run scoped and full Python checks and commit; root coordinates remote integration.

</details>

<details>
<summary>2026-10-31 · Asset evidence closure</summary>

[2026-10-31-asset-evidence-closure.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-31-asset-evidence-closure.md)

# Asset evidence closure implementation plan

> **For agentic workers:** Execute inline with superpowers:executing-plans; independent whole-branch review before merge.

**Goal:** Investigate ETF/missing-member anomalies, add update gates and prospective protocol registration, and verify the reader-facing release.
**Architecture:** Reuse frozen studies and existing registration receipts. Add study-specific evidence and validation modules; no automatic production or publication mutation.
**Tech Stack:** Python/pandas/pytest, existing Astro and Playwright.
**Spec:** ../specs/2026-10-31-asset-evidence-closure-design.md

## Global constraints

Raw records and complete runs outside source. No old snapshot replacement. No invented missing profits, future formations or causal alpha. English default, Chinese catalog text, explicit cost semantics.

## Review focus

Corporate identity versus ticker; delisting versus economic recovery; adjusted NAV versus independent issuer returns; unchanged overlap versus revised history; external timestamp proof versus local/Git-author time; observable calendar endpoints versus future/outcome data.

## Tasks

- ☑ Verify isolated baseline and retain read-only live-site status.
- ☑ Acquire bounded missing-member master/name/income records and primary issuer reports; preserve raw provenance.
- ☑ Add failing tests, implement yearly ETF attribution and identity audit; run and report actual evidence and unresolved cases.
- ☑ Add failing tests, implement monthly update/release gates and extend the existing registration study; freeze prospective protocol and exercise pending/rejection paths.
- ☑ Publish reviewed closure aggregates, bilingual findings and cost-basis explanation; verify both locales, mobile and downloads.
- ☐ Run full checks and independent review, reconcile current main, PR merge, retain external time/CI/closeout evidence and clean this task only.

</details>

<details>
<summary>2026-10-31 · Asset Return Research</summary>

[2026-10-31-asset-return-framework.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-31-asset-return-framework.md)

# Asset Return Research Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans to implement task by task.

**Goal:** Deliver reproducible long-horizon asset-return diagnostics and evidence-backed data acquisition findings.
**Architecture:** Existing topics remain authoritative. A study-specific monthly input contract separates observations, arithmetic attribution and prospective scenarios. Data acquisition remains owned by the data platform.
**Tech Stack:** Python 3.11+, pandas, pytest, existing Astro site.
**Spec:** ../specs/2026-10-31-asset-return-framework-design.md

## Global Constraints

Raw data and run outputs outside repositories; no production alias changes. No fabricated history, silent missing-return filling or independent-fundamentals claims from inferred EPS. English default and Chinese locale copy for public additions.

## Review Focus

- Dividend accounting: ex-date entitlement versus payment date; no duplicated dividends.
- Missing observations: reject duplicate, nonfinite and discontinuous monthly input.
- Recovery: retain censored entries and include starting capital in drawdowns.
- Relative wealth: geometric ratios rather than subtracting CAGRs.
- API evidence: permission failures do not establish absent data; successful probes do not prove complete history.

## Task 1: Supplier and existing-data evidence

- ☑ Inspect documented TuShare/AKShare routes and configured provider contracts.
- ☑ Run bounded read-only probes, retain raw and sanitized receipts outside source.
- ☑ Record actual access, historical sample coverage, semantic limits and next acquisition actions.

## Task 2: Study calculations

Files: `src/market_research/studies/asset_returns/`, `tests/test_asset_returns.py`.

- ☑ Write tests for monthly return validation, exact geometric dividend attribution, CPI/FX normalization, horizon downside, censored recovery and down-market comparisons.
- ☑ Run tests and verify missing implementation failure.
- ☑ Implement study-specific functions with explicit input and output contracts.
- ☑ Add tested fixed-unit cash distribution and withdrawal scenarios; retain ex/payment timing and cash/wealth separately.
- ☑ Run focused tests, then full Python suite and Ruff.

## Task 3: Reproduction and reader evidence

- ☑ Add explicit frozen-input study runner, exclusive output directory and provenance hashes.
- ☑ Run available actual observations; do not publish unsupported estimates.
- ☑ Add bilingual protocol/results in existing topic paths with auditable completion status.
- ☑ Run web tests, build/static checks where touched; inspect all outgoing changes.
- ☐ Complete PR integration after current-main checks; report merge revision and cleanup in the external closeout record.

</details>

<details>
<summary>2026-10-31 · Asset robustness follow-up</summary>

[2026-10-31-asset-robustness.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-31-asset-robustness.md)

# Asset robustness follow-up implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline; one independent whole-branch review at completion.

**Goal:** Advance all five follow-up questions with tested calculations, actual evidence and explicit unresolved prerequisites.
**Architecture:** Study-specific modules reuse the verified first-round monthly inputs. Frozen data-owner exports support ETF and constituent audits. Existing cash-flow topic hosts a reviewed aggregate projection.
**Tech Stack:** Python/pandas, pytest, existing Astro bilingual components.
**Spec:** ../specs/2026-10-31-asset-robustness-design.md

## Global constraints

No raw data or credentials in Git; no shared alias writes. No optimized portfolio parameters. No causal earnings or actual execution claims from descriptive data.

## Review focus

Chronological cost application; initial capital in drawdowns; censored recovery; ex-date versus pay-date and split basis; complete calendar endpoints; weights summing to one; actual returned API coverage; no fabricated missing returns.

## Tasks

- ☑ Record design and source baseline; run baseline tests in isolated worktree.
- ☑ Acquire bounded ETF and annual constituent snapshots through configured API; retain receipts and probe failures.
- ☑ Write failing tests for sensitivity and relative waiting; implement and run actual frozen histories.
- ☑ Write failing tests for fixed-rule allocation accounting; implement finite predeclared study scenarios and validate self-financing and costs.
- ☑ Write failing tests for ETF three-layer reconciliation and constituent retention; implement, audit actual data, retain unsupported results as blocked.
- ☑ Publish reviewed bilingual aggregates and findings through the existing topic; verify projection and privacy.
- ☐ Finish PR integration after current-main validation; retain external merge/CI closeout and clean only this task.

</details>

<details>
<summary>2026-11-01 · Asset Decision Risk</summary>

[2026-11-01-asset-decision-risk.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-11-01-asset-decision-risk.md)

# Asset Decision Risk Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans inline, with a final independent whole-branch review.

**Goal:** Complete the five authorized research extensions on frozen data and publish reviewed evidence with explicit limitations.
**Architecture:** Study-only Python modules for resampling, spending, stress and investability; frozen result/projection and conclusion register; existing Astro topic.
**Tech Stack:** Python, NumPy, pandas, pytest, Astro, Playwright.
**Spec:** ../specs/2026-11-01-asset-decision-risk-design.md

## Global Constraints

No source raw data or generated full runs. No future or executable-return claims. Fixed parameters and seed; no optimized selection. Existing prospective protocol and evidence retained. All fractional frequencies describe overlapping historical windows or conditional resampling only.

## Review Focus

- Resampling preserves cross-asset pairing and recomputes policy paths; no IID window inference.
- Cash is funded, inflation applies to demands, failed demand stays in denominators, boundary equality is not failure.
- Stress masks are contemporaneous and noncausal; small correlations stay unavailable and recoveries are censored.
- Publication and product availability dates do not certify original total-return vintages or executable closes.
- Public register/projection and source/code hashes match reviewed full results, with both locales readable.

### Task 1: Paired uncertainty and fixed-era sensitivities
**Files:** uncertainty.py; tests/studies/test_asset_decision_risk.py.
**Interfaces:** consumes frozen monthly levels; produces deterministic JSON-native uncertainty summaries.
- ☐ Write paired deterministic/small-sample regression tests; run RED (missing module).
- ☐ Implement block resampling and fixed-policy paired differences; run GREEN.
- ☐ Commit and ledger test command/output.
Expected: paired identical series have zero relative CAGR uncertainty; no future-probability labels.

### Task 2: Spending and stress accounting
**Files:** spending.py, stress.py; same test file.
**Interfaces:** consumes validated levels; produces real-demand accounting and descriptive stress/recovery summaries.
- ☐ Write RED conservation, CPI, shortfall, sequence, conditional-count and censoring tests.
- ☐ Implement finite accounting and contemporaneous masks; run GREEN.
- ☐ Commit and ledger test command/output.
Expected: cash funded once, exact exhaustion satisfies demand, future gaps not filled, short samples reported unavailable.

### Task 3: Investability and conclusion contracts
**Files:** investability.py, conclusion-register.json; tests.
**Interfaces:** consumes publication/source records and frozen ETF levels; produces scoped comparisons and stable claim records.
- ☐ Write RED launch-month, fee identity and invalid evidence-stage tests.
- ☐ Verify official sources; implement and run GREEN.
- ☐ Commit and ledger test command/output.
Expected: partial launch month excluded; fees apply once on notional; no prospective upgrade.

### Task 4: Frozen run, reviewed projection and bilingual reader integration
**Files:** runner/projector scripts, findings/protocol/validation docs, Astro/copy/e2e files, release gate.
**Interfaces:** consumes Tasks 1–3; produces full external results and whitelisted reviewed aggregate projection.
- ☐ Verify frozen old hashes, run all fixed scenarios, inspect actual results, record provenance.
- ☐ Test public schema/release lock; integrate bilingual tables and claim register summary.
- ☐ Run Python/Ruff/web/build/static/browser checks; independent whole-branch review; fix material findings.
- ☐ Verify current target, publish PR, pass final CI, merge, retain closeout and clean task only.
Expected: all five workstreams have actual results or explicitly blocked evidence, with no silent stale publication or invented future observation.

</details>
