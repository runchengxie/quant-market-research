# Quant Market Research

[Chinese version](index.zh-CN.md)

This site explains what public factor research has found so far, how the numbers were produced, and what is still uncertain. Start with a topic's plain-language takeaway, then use the tables and method notes to check the details.

English and Chinese pages have separate stable URLs. Use the language link at the top of a page to switch versions, or share that page's URL directly.

## Research index

What changes when the comparison group changes? The two turnover studies below use different samples and benchmarks. The second row cannot tell you how much of the first spread survives trading costs.

| Question and source | Sample and finding | What remains open |
| --- | --- | --- |
| [Did low turnover predict higher returns?](research/factors/low-turnover.md) | Across 86 monthly selections from May 2019 to June 2026, the low group beat the high group by 1.38 percentage points per month. Regrouping after controls left about 1.20 points. | Positive earnings and available controls restrict the sample. A common after-cost test is still missing. |
| [How much did style explain?](research/factors/smallcap-style-attribution.md) | Across 133 matched dates from June 2015 to June 2026, small low-turnover stocks beat the broad archive by 1.1277 points per month before costs. The fitted model left 0.1677 points unexplained. | The interval includes zero. The fit uses the same outcomes and lacks complete industry and value data. |
| [Did adding ROE help?](research/factors/pb-roe.md) | In the historical comparison through August 2026, ranking the same candidates by PB alone produced higher returns than adding static ROE. | Does the result hold outside this candidate set? |
| [How long did losses last?](research/factors/microcap.md) | Reconstructed portfolios of 50 to 800 small stocks sometimes took years to recover. Source coverage ends on 17 September 2026. | Some early prices and delisting exits still need review. |
| [Could the orders fill?](research/experiments/microcap-execution-diagnostic-20260928.md) | A separate short simulation capped participation at 5% of daily traded value and charged 5 basis points per trade. Unfilled purchases left cash. | The simulation uses adjusted closing prices. It cannot establish realized trading costs. |

On 26 December 2026 we checked these summaries against the linked records. To check the public projections locally after setup, run `uv run --locked --extra dev --extra duckdb pytest -q tests/test_low_turnover_reader_projection.py tests/test_aligned_style.py tests/test_microcap_execution.py`. The tests use fixtures and public evidence. Rebuilding the histories requires the source assets described in each study.

## Factor research

- [Microcap ST comparability audit](research/experiments/microcap-st-comparability-audit-20261018.md): eligibility, delisting, weights and costs differ across study versions.
- [Valuation denominators](research/experiments/valuation-denominators-20261018.md): definitions and a six-name observed-snapshot illustration; no historical return claim.
- [Research closeout status](research-closeout-status.md): what has been checked, what remains open, and what each status means.
- [Small-cap turnover history](research/factors/smallcap-turnover-history.md): how much the smallest stocks traded in an earlier data period.
- [Market style factor dictionary](research/factors/barra-factor-dictionary.md): plain definitions of the public style-factor measures and their source limits.
- [Market style source inventory](research/factors/barra-source-inventory.md): which supporting materials can be used in public research.

Historical research results are evidence for further investigation. They are not trading recommendations or claims of future returns.

## Where factor research is published

Use this site for independent market research projects and their reproducible methods, sample definitions, results, and limitations. The [Quant Factor Observatory](https://runchengxie.github.io/quant-factor-observatory/) owns factor catalog organization, standardized factor studies, publication status, and reviewed projections under its publication contract. When a topic appears on both sites, follow the source identity in its study page or publication manifest; link to the authoritative material rather than copying it. Private strategy research remains in `quant-research`; publication there requires a separate review and redacted projection.

- [Historical valuation coverage and ranks](research/experiments/valuation-panel-20261018.md): 130 formations, missingness and common-sample ranks.
- [Microcaps with and without ST](research/experiments/microcap-st-paired-short-window-20261018.md): paired short-window exploration and coverage selection.
- [Overseas forward archive](research/experiments/overseas-forward-v1.md): the first scheduled archive retained one eligible observation on October 19; effectiveness awaits at least 60 eligible days.

- [ST paired exit evidence](research/experiments/microcap-st-exit-evidence-20261019.md): 107 events, suspension identity matches and unresolved terminal values.
- [Financial template coverage diagnosis](research/experiments/financial-template-coverage-20261019.md): 87 financial-template issuers and quarantined ambiguous statements.

## Cross-asset research

- [China commodity futures and equities](research/asset-returns/china-commodity-equity.md): Four-line exploration on a December 2006–December 2025 baseline: rolling risk, costs, sector ETFs and unverified macro vintages. Actual execution remains unresolved.

- [Small-cap style attribution](research/factors/smallcap-style-attribution.md): low-turnover, breadth, execution and the limits of a public risk model.
- [Aligned small-stock style diagnostic](https://github.com/runchengxie/quant-market-research/blob/main/docs/research/experiments/aligned-style-20261130.md): 133-date conditional proxy decomposition, missing-member coverage and model-dependent residuals.

- [Small-cap research checklist](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.md)
