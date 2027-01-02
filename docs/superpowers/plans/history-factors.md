# Style, valuation and cash flow · Implementation history

Check valuation definitions before comparing panels. The cash-flow migration and its reader guide cover different parts of the same workflow.

These are historical proposals. Task marks record the plan at the time. Check the current code and test results before relying on a step. Each filename links to the original revision.

<details>
<summary>2026-09-10 · Featured Style Factor Study</summary>

[2026-09-10-feature-style-factor-study.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-10-feature-style-factor-study.md)

# Featured Style Factor Study Implementation Plan


**Goal:** Make the existing 18-year A-share style-factor study the public research flagship without duplicating its implementation or overstating unverified evidence.

**Architecture:** Keep `quant-market-research` as the research archive and keep the existing Barra-derived snapshots as the data source. Add a presentation-level featured-study card and a stable `#style-factors-18y` route that opens the existing Barra view directly; sharpen the page narrative and explicitly distinguish the canonical four factor families from the historical 19-factor descriptive snapshot.

**Tech Stack:** React 18, TypeScript, Vite, Node test runner, YAML study configuration.

**Spec:** User-requested implementation of the previously discussed Quant Research portfolio recommendations.

## Global Constraints

- Do not copy vendor raw data, credentials, private alpha, or unreviewed research outputs into this repository.
- Do not present IC, OOS, statistical significance, or uncertainty estimates as available until corresponding artifacts exist.
- Preserve the existing archive routes and existing evidence-boundary language.
- Keep reusable factor computation in the existing research projects; this change is presentation and study metadata only.

---

### Task 1: Lock the featured-study and direct-route behavior with tests

**Files:**
- Modify: `web/src/overview.test.mjs`
- Modify: `web/src/editorialUi.test.mjs`
- Modify: `web/src/main.tsx`

**Interfaces:**
- `ResearchOverview` renders a featured study link with stable hash `#style-factors-18y`.
- `App` accepts `#style-factors-18y`, selects the style tab, and selects the Barra scope.

- ☐ **Step 1: Write the failing tests**

Add assertions that the overview contains the featured-study title, the direct hash, a research-question sentence, and that the source includes route handling which maps `style-factors-18y` to the `style` tab and `barra` scope.

- ☐ **Step 2: Run the focused tests to verify they fail**

Run: `cd web && npm test -- overview.test.mjs editorialUi.test.mjs`

Expected: FAIL because the featured card and route mapping do not exist yet.

- ☐ **Step 3: Implement the minimal behavior**

Add the featured study to `ResearchOverview`; add `style-factors-18y` to the route type/valid route handling; set `styleScope` to `barra` when the initial hash or hashchange uses the direct route; preserve `#style` as the archive entry point.

- ☐ **Step 4: Run the focused tests to verify they pass**

Run: `cd web && npm test -- overview.test.mjs editorialUi.test.mjs`

Expected: PASS with zero failures.

- ☐ **Step 5: Commit**

```bash
git add web/src/overview.test.mjs web/src/editorialUi.test.mjs web/src/main.tsx web/src/components/ResearchOverview.tsx
git commit -m "feat: feature the 18-year style factor study"
```

### Task 2: Sharpen the study narrative and metadata

**Files:**
- Modify: `web/src/main.tsx`
- Modify: `studies/style_factors_18y/study.yml`
- Modify: `studies/style_factors_18y/README.md`
- Modify: `web/src/editorialUi.test.mjs`

**Interfaces:**
- The Barra page title, subtitle, and callouts describe an empirical study of style-factor dynamics and regime dependence.
- The page continues to label the output as historical synthetic long-short evidence and keeps current limitations visible.
- `study.yml` exposes `core_factor_families` separately from the 19-factor historical archive.

- ☐ **Step 1: Write the failing tests**

Add source assertions for the research-question copy, the “Barra-like/style-factor” boundary, and the explicit `core_factor_families` metadata.

- ☐ **Step 2: Run the focused tests to verify they fail**

Run: `cd web && npm test -- editorialUi.test.mjs`

Expected: FAIL because the current page uses archive-first copy and the new metadata is absent.

- ☐ **Step 3: Implement the minimal narrative changes**

Change the Barra page heading to “18 年 A 股风格因子动态：收益、稳定性与市场阶段”, add the explicit research question, call the output Barra-like/style-factor attribution rather than a full Barra implementation, and state that IC/OOS/statistical evidence remain future work. Update the study README and YAML to say the historical snapshot contains 19 factors while the canonical replication currently focuses on four core families.

- ☐ **Step 4: Run the focused tests to verify they pass**

Run: `cd web && npm test -- editorialUi.test.mjs`

Expected: PASS with zero failures.

- ☐ **Step 5: Commit**

```bash
git add web/src/main.tsx web/src/editorialUi.test.mjs studies/style_factors_18y/study.yml studies/style_factors_18y/README.md
git commit -m "docs: clarify style factor study scope"
```

### Task 3: Run full verification and inspect the final diff

**Files:**
- No planned new files.

- ☐ **Step 1: Run Python tests**

Run: `uv run --extra duckdb --with pytest pytest -q`

Expected: PASS with zero failures.

- ☐ **Step 2: Run web tests and production build**

Run: `cd web && npm test && npm run build`

Expected: PASS with zero failures and a successful Vite build.

- ☐ **Step 3: Check the diff and repository status**

Run: `git diff --check && git status --short && git diff --stat`

Expected: no whitespace errors; only the planned files are changed.

- ☐ **Step 4: Commit any required test-only correction**

If verification exposes a directly related issue, fix it with a focused test-first change and rerun the affected command before committing. Do not broaden scope to add IC/OOS artifacts.

</details>

<details>
<summary>2026-10-18 · Valuation definitions and current-snapshot illustration</summary>

[2026-10-18-valuation-definitions.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-18-valuation-definitions.md)

# Valuation definitions and current-snapshot illustration

**Goal:** Distinguish earnings and equity denominators, publish a small reproducible illustration, and link the separate ST comparability audit.

**Architecture:** Read sealed owner financial snapshots and one daily market-value partition without changing shared inputs. Publish only reviewed derived multiples and ranks. Keep current observed data separate from reconstructed historical availability.

**Scope:** Six deliberately chosen A-only issuers illustrate definitions, not market-wide cheapness or investment performance. Consolidated goodwill/intangibles deducted from parent equity are explicitly labelled proxies; no allocation to minority shareholders is assumed.

- ☑ Verify financial field definitions, seals, observation times and report versions.
- ☑ Implement a standalone analysis script with finite-value, unit, revision, common-period and missing-data checks.
- ☑ Review arithmetic and publish bilingual definitions, six-name comparisons and limitations.
- ☑ Register public pages and connect existing PB/ROE and microcap material.
- ☐ Complete applicable checks, PR, merge and verify live publication.

</details>

<details>
<summary>2026-10-18 · Valuation panel exploration</summary>

[2026-10-18-valuation-panel.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-18-valuation-panel.md)

# Valuation panel exploration

**Goal:** Extend the six-name definitions illustration to a broad monthly coverage/rank panel and compare reconstructed history with actually retained financial vintages; reject broken archive hash chains.

**Boundaries:** No return backtest or investment screen. Parent-equity and group asset deductions retain their proxy status. Historical quote presence is not a complete tradable universe. Do not impute absent goodwill as zero. No current-instrument survivor filter.

- ☑ Read sealed owner statements and monthly daily-basic partitions without changing shared aliases.
- ☑ Construct independent latest report-period metrics, with equal-report-period common ranks with prior-day disclosure admission, complete matching TTM legs and a declared 550-calendar-day statement-age guard.
- ☑ Quantify metric-specific availability, five-metric common support, reporting-company-type/size/profitability strata (not sector neutralization), rank correlations and lowest-quintile overlap.
- ☑ Compare reconstructed results with retained vintages on 2026-08-31, 2026-09-28 and 2026-10-16; report observation/freshness boundaries.
- ☑ Independently review arithmetic and prepare reviewed aggregates, bilingual methods and source qualifications.
Release gate: integrate the ST provider before publishing its pages, require normal PR checks, verify the deployed pages and aggregate hash, and clean only this task's resources. Record release evidence in the PR and the external task receipt.

</details>

<details>
<summary>2026-10-21 · Grouped Valuation Round Two</summary>

[2026-10-21-grouped-valuation-round2.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-21-grouped-valuation-round2.md)

# Grouped Valuation Round Two Implementation Plan

> **For agentic workers:** Use the scoped task below and the companion design. User explicitly authorizes parallel independent work. Only the coordinator commits; no shared file has concurrent owners.

**Goal:** Explain the frozen valuation portfolio differences with auditable attribution, comparable-support analysis, selected primary-source cases and honestly labelled validation, then integrate one existing topic.

**Architecture:** Read frozen external artifacts. Independent scripts write new external directories; an allowlist projection feeds the existing multilingual topic. A reviewer evaluates methodology and the final diff; the coordinator owns design, reports and Git.

**Tech Stack:** Existing locked Python, pandas, pyarrow, DuckDB and pytest; existing Astro/React/TypeScript/Vitest/Playwright toolchain. No new dependencies.

**Spec:** `docs/research/experiments/grouped-valuation-round2-design-20261021.md` and its adjacent rules JSON.

## Global Constraints

- Resume `726009bc8f6dc9b4771d5a63d1d48caf5da99328` in the existing isolated research worktree.
- No push, merge, deploy, evening-report work, source-data overwrite, credential/security edits, purchases or unbounded collection.
- Preserve all original 40 portfolios and prior outputs; no backtest regeneration.
- `revision_safe=false`, `raw_share_ready=false`; strict unknown values remain null.
- Public projections contain reviewed aggregates, no private lot identities, vendor raw amounts or machine paths.

## Review Focus

1. Lot accounting and yearly carry must reconcile, including no-fill members and old unresolved lots.
2. Entry-date cohort must map one-to-one to formation date; no historical feature uses future observations.
3. Matching excludes no members on outcomes; missing/common support and revised snapshots stay visible.
4. Sensitivities do not create cash or turn unknown strict results into known results.
5. A frozen retrospective rule is not an untouched holdout; future protocol is not a completed test.

### Task 1: Freeze design and inputs — coordinator

- ☐ Save rules, design and this plan before new result calculations.
- ☐ Create external `round2_design01/receipt.json` exclusively with actual UTC time, baseline commit and hashes of rules, design, source receipts and feature panel/members.
- ☐ Record each later rule change as a new version before affected calculation; never overwrite frozen rules.

### Task 2: Auditable attribution — attribution agent

Files: create `scripts/decompose_grouped_valuation.py`, `tests/test_grouped_valuation_attribution.py`.

Consumes `--run`, `--unresolved`, `--members`, `--rules`; produces `round2_attribution01` with lot/symbol/month/member contributions, annual carry, daily cash, selected case list, reconciliation and receipt. `private_member_outcomes.parquet` must identify portfolio/metric/quintile/scenario/symbol/entry_date/formation_date, buy state, verified intended budget, net P&L at 0/.5/1 and strict, and normalized outcome. Missing intended budget must fail or label fallback, never guess.

- ☐ Test fees, no-fill member, duplicate mapping, cross-year holding, unknown strict terminal, all-cash case, cash-year leap/calendar intervals and 0/.5/1 reconciliation.
- ☐ Implement additive decomposition and fixed case selection; run directed tests.
- ☐ Run once against existing artifacts with bounded memory and input hashes before/after; validate identities and output receipt.

### Task 3: Comparable controls and historical stability — controls agent

Files: create `scripts/analyze_grouped_valuation_controls.py`, `tests/test_grouped_valuation_controls.py`.

Consumes frozen rules, panel/members and Task 2 member outcomes; produces `round2_controls01` with primary/all-pair comparisons, full/complete/common/overlap counts, fixed quality/leverage secondary analyses, feature balance, yearly/leave-year-out/block-bootstrap results, limitations and receipt.

- ☐ Test outcome-independent support, no-fill retention, deterministic weighting, no date compression, period/announcement filter, common-sample original quintile retention, insufficient support and unknown strict outcomes.
- ☐ Implement fixed layers and optional predeclared secondary fields; never tune thresholds on outcomes.
- ☐ Run once after member schema is verified, publish aggregate results and exact unavailable fields.

### Task 4: Selected fact checks and protocol — coordinator/case agent

Files: documentation only plus `round2_cases01` evidence artifacts outside repo.

Consumes Task 2 frozen selection. Produces dated source matrix, per-case statement/state/disposal checks, known gaps, bounded research-copy corrections if verified, and forward protocol status `not_started`.

- ☐ Confirm selected identities and retained positive/negative/risk roles before browsing.
- ☐ Query existing evidence, then issuer/exchange primary documents; retain URLs, exact evidence dates and quotes only as needed.
- ☐ Separate event/announcement/observation dates, retrospective facts and historical eligibility; record not-found outcomes.

### Task 5: One topic and acceptance — topic agent

Files: exclusively `web/`; create `valuation-round2` data/lib/content/component/preparation/tests and modify existing overview/registry/styles only as needed.

Consumes reviewed Tasks 2–4 and prior `ledger_unresolved01`, preserving existing topic and cashflow links. Produces `valuation_round2.v1` allowlisted aggregate and one-topic evidence directory with explicit status tags.

- ☐ Implement schema and boundary tests using synthetic fixtures; reject unsupported strict results, identity/raw amount/path leakage and malformed sensitivity fractions.
- ☐ Project actual reviewed results with source/rules receipts; no placeholder numeric conclusions.
- ☐ Run node tests, applicable type check, build:pages, related e2e on exclusive port4591 and desktop/mobile visual review.

### Task 6: Independent review, seal and native report — coordinator/reviewer

- ☐ Review each task for spec and code quality, address important findings, retain unresolved limits.
- ☐ Produce final diff from baseline for a fresh whole-branch reviewer.
- ☐ Run full Python/Ruff/diff checks and use final web acceptance evidence; avoid unnecessary repeated full runs.
- ☐ Commit only the isolated branch, bind final source/tests/artifact hashes, deliver readable Chinese report through official Library upload.

## Dependency and ownership review

| Tasks | Shared interface | Ruling |
| --- | --- | --- |
| 1→2/3/4/5 | Frozen rules/hash | All implementations consume one coordinator-owned immutable version. |
| 2→3 | Member outcomes | Formation date comes from members; no-fill members retained; schema finalized before controls run. |
| 2→4 | Case selection | Primary contrasts and ranking fixed before contributions calculated; no discretionary backfill. |
| 2/3/4→5 | Public aggregate | Web agent owns all web files and waits for reviewed numerical results. |
| 2/3 | Python scripts/tests | Distinct owners and files; no concurrent shared edits. |
| 1/4/6 | Docs/Git | Coordinator alone edits design/report and stages/commits. |

Ruling: use the explicitly requested parallel workflow for independent file owners, despite generic skill serial-implementation guidance. Cost if boundaries are wrong: integration rework; final method review and combined tests remain required.

Ruling: current historical industry is not eligible for primary controls; dated revised financial fields are proxies with revision risk. Cost: a narrower, less causal explanation than a complete historical industry/financial dataset could support.

Ruling: no untouched historical holdout can currently be established. Report fixed retrospective stability plus an unexecuted forward protocol; this forgoes any claim of out-of-sample success.

</details>

<details>
<summary>2026-10-23 · Cash-flow migration and library</summary>

[2026-10-23-cashflow-migration-library.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-23-cashflow-migration-library.md)

# Cash-flow migration and library implementation plan
> Execute inline with executing-plans; request independent whole-branch review.
**Spec:** ../specs/2026-10-23-cashflow-migration-library.md
**Goal:** Own the complete public cash-flow index replication record and present a grouped, scannable research library.
**Architecture:** Versioned public assets with explicit provenance; static bilingual report and grouped Astro directory; precise catalog removal in the observatory.
**Tech stack:** Existing Astro/React/TypeScript, Python content-contract validation, Playwright.
## Review focus
Preserved values and dates; omitted evidence; dangling study links; removed route behavior; mobile/keyboard/dark/locale usability.
## Task 1: Market publisher
- ☑ Add behavioral tests for the grouped directory and migrated report completeness.
- ☑ Copy and fingerprint public records; implement report, charts, source details and navigation.
- ☑ Group the nine-topic directory with short summaries and retained detailed evidence.
- ☑ Run frontend tests, build, static verification, browsers and visual checks.
## Task 2: Observatory removal
- ☑ Test that cash-flow study/assets/associations are absent and old route is missing.
- ☑ Remove only migrated records; update hashes only for reviewed relationship removals, never source baselines.
- ☑ Run Python tests, source/public audits, build and browser suite.
## Task 3: Delivery
- ☑ Independent review, fix findings, commit and open PRs.
- ☐ Publish and verify market provider first, then merge/verify observatory removal.
- ☐ Sync clean primary checkouts and remove only task branches/worktrees.

## Verification
302 frontend tests, production build, static verification and 270 browser tests passed. Migration hashes match the original reviewed study/exploration/navigation records. Desktop/mobile, bilingual and dark-theme visual checks passed; independent review found no blocking issues.
Publisher base 4eeb1eb and observatory base 03c1ab3 were checked together. The market publisher must be deployed and verified before the removal PR is merged.

</details>

<details>
<summary>2026-10-23 · Implementation plan</summary>

[2026-10-23-cashflow-plain.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-23-cashflow-plain.md)

# Implementation plan
1. Preserve all source JSON and add a separate bilingual reading projection.
2. Explain coefficients and research portfolios, add dated coverage and term definitions.
3. Redraw both charts with responsive labeled bars and complete numeric tables.
4. Check every displayed fact against source, inspect both locales and mobile screenshots.
5. Run frontend checks, independent review, PR checks, merge and verify Pages.

</details>

<details>
<summary>2026-10-30 · Market Style Analysis</summary>

[2026-10-30-market-style.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-30-market-style.md)

# Market Style Analysis implementation plan

Approved scope: use 市场风格分析 / Market Style Analysis, with 18 年 A 股市场风格分析 for the long history. Preserve archived evidence, all numerical assets, their hashes, legacy routes, config and import aliases. No research calculations change.

- ☑ Inspect and isolate the fetched source revision.
- ☑ Add canonical Python style_factors module and CLI names while retaining aliases and historical output filenames.
- ☑ Rename current components and current public prose; preserve source citations and historical identifiers.
- ☑ Build /data/style-factors/reader.json directly from committed summary and yearly assets, validate IDs/dates/duplicates, preserve percent period_return and source hashes.
- ☑ Validate Python, web, static output and browser smoke on port 4347; commit and open PR, hold merge for coordinated publication.

Reader schema remains exactly as approved: schemaVersion 1; historical_archive; percent; row-derived coverage; SHA-256 summary/yearly; 19 original factor IDs with ascending annual observations, actual date ranges, positive days, partial flag and period return. Missing years are absent.

Direction caveat: the archived report describes high-score minus low-score portfolios, but original descriptor definitions and scripts were not fully retained. Current factor-descriptors.yml explicitly mixes high_minus_low and low_minus_high by factor. The independently recomputed size diagnostic is small_minus_large. The archive is not proof of a uniform raw-descriptor direction, a standardized commercial model, or account returns.

Root review confirmed compatibility, data integrity and reader contract; revised ambiguous commercial-model wording. Local full Python: 868 passed, 22 optional-provider skips; newly added study alias regression: affected suite 16 passed. Ruff and diff checks passed. Web and browser results are recorded in the PR. Merge is explicitly held for coordinated provider-first publication.

</details>
