# Research closeout status

[Chinese version](research-closeout-status.zh-CN.md)

## Strategy research queue

Update turnover and small-cap tasks only in the registry below. Reopen other studies under these conditions. Historical protocols preserve the original design.

- For style attribution, compare the four quality components and ROE versus ROA. Report changes in coverage and portfolio exposure.
- For sector and ETF comparisons, align dates before measuring fees and tracking error. Representative pairs cannot establish market-wide performance.

## What still blocks the small-cap study?

The [29 November 2026 checklist](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.md) recorded 30 deliverables. Six were complete within scope, 16 partial and eight waiting for evidence. Follow the checklist for changes.

| Question | Finding | Verification |
| --- | --- | --- |
| Which 120-session result can we cite? | The 7.60%, 4.22% and 6.26% estimates remain unreconciled. Recovering files alone cannot reproduce the run. | [SC-002](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.md#sc-002) compares inputs, code and sample rules. |
| Can we compare net returns across three target lists? | The lists exist. Membership, corporate actions, missing prices and delisting treatment, and the cash ledger still need checks. | [SC-009](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.md#sc-009) tracks the four prerequisites. |
| Has prospective validation started? | The draft still has conflicting 12- and 24-period rules. Historical observations cannot count as prospective. | [SC-027](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.md#sc-027) defines the freeze conditions. |

## Review of 18 September 2026

The status labels have specific meanings: `exploration` means the conclusion may change as checks continue; `incomplete` means important data or verification is still missing; `derived` means a result was calculated from other data and is not automatically independently validated. **Point-in-time (PIT) data** is information available at the date being studied. **ADV** is average trading value over a stated period, used as a rough guide to trading capacity.

| Topic | Status at review | What needed verification |
| --- | --- | --- |
| Low turnover | `exploration` | PIT exposures, fresh months, costs and capacity under volume and price limits |
| Microcaps | `incomplete` | Adjustments, exits, suspensions, membership and corporate actions |
| Styles | `derived` | Financial vintages, quality measures, ROE versus ROA and held-out tests |
| Indices and ETFs | `derived` | Coverage, fees, tracking error and refresh dates |
| Cross-market liquidity | `incomplete` | Local updates in Hong Kong, the US and Japan and a common window |

Use each market's `as_of` or `coverage_end` for coverage. A missing date stays unknown. The snapshot generation time (`generated_at`) cannot date the underlying prices.

## Reproduction and publication

Keep source data and full outputs outside the checkout. For microcaps run

```bash
uv run --locked --extra duckdb python scripts/analyze_microcap_history.py \
  --data-root /path/to/quant-market-data-platform \
  --output /path/to/research-outputs/microcap-history
```

For turnover, freeze inputs, revision, formation lists, weights and metrics first. Only reviewed aggregates are published. Running `npm run build:pages` in `web/` builds approved pages and checks static routes and publication boundaries. It neither refreshes prices nor approves pending data.
