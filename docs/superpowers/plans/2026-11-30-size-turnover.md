# Size and Turnover Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Recompute an auditable size/turnover interaction diagnostic and publish reviewed aggregates.
**Architecture:** Research provider owns extraction, grouping and inference. Consumer website renders only a reviewed aggregate contract. No second risk engine or execution backtest.
**Tech Stack:** pandas/numpy/pyarrow, pytest; existing Astro/SVG website.
**Spec:** ../specs/2026-11-30-size-turnover.md

## Global constraints
External retained outputs; immutable input hashes around reads; no future-return group selection; no hidden missing-weight normalization in portfolio claims; English/Chinese reports; provider merges before consumer.

## Review focus
Calendar gaps and entry timing; deterministic tied groups; full formation membership before endpoint availability; paired time-series inference; public projection excludes identifiers and labels conditional results accurately.

- [ ] RED/GREEN tests for independent known interaction, future missingness, tie determinism, constant/missing signals, circular blocks and strict past windows.
- [ ] Implement src/market_research/size_turnover.py and scripts/run_size_turnover.py. Freeze per-file inputs and retain private extracted panel.
- [ ] Execute new external run; audit raw descriptor agreement and independent aggregate arithmetic. Record uncertainty, coverage and paired contrasts.
- [ ] Write bilingual findings and reviewed aggregate. Run provider checks and one fresh whole-branch review. Resolve important findings, merge provider PR.
- [ ] Register immutable provider source/hash in a-study-in-small-caps; add bilingual interactive observed-return/coverage chart with exact table. Full website validation, PR, merge and live acceptance.
- [ ] Retain reproducibility/results; retire only own caches, branches and worktrees.
