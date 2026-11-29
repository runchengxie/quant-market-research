# Raw-price entry-day paper account integration

[简体中文](smallcap-entry-accounts-20261129.zh-CN.md)

The existing Engine now owns cash, quantities, fill fees and closing marks in a bounded three-arm entry-day pilot. All 822 independent supplied-fill accounts reconcile. This advances accounting integration, not continuous or executable strategy performance. [Reviewed aggregate](../../../studies/smallcap_investability/entry-accounts-reviewed.json) · [Task register](../../../studies/smallcap_investability/README.md).

Each of the 137 observed-eligibility formations (March 2015–July 2026) starts a new 10m CNY cash account. The three original smallest-20% target arms use their frozen weights. Earliest hypothetical purchase is the next official session's open. Scenarios assume either 0 or 10bps entry fees, fractional shares and zero financing. They retain blocked slots as cash rather than increasing other weights. Positions are marked at the same session's close and remain held; no sale or next-month carry is performed. The final formation needs no subsequent monthly endpoint for this one-session experiment.

| Arm | Mean target names | Mean hypothetical holdings | Mean cash retained |
| --- | ---: | ---: | ---: |
| Common-support benchmark | 726.6 | 722.7 | 0.5404% |
| Excluding high turnover | 580.9 | 577.8 | 0.5301% |
| Low turnover | 145.7 | 145.1 | 0.4108% |

The cash fractions are practically unchanged by the fee scenario because each original slot budget includes its fee. At 10bps, mean assumed buy fees are approximately 9,936/9,937/9,949 CNY for the respective arms. These are explicitly supplied fee assumptions, not measured commissions or comparative trading costs. No mean return, annualized return, Sharpe, capacity or net alpha is published.

One financial owner: `quant_backtest_core.backtest.paper_account.project_paper_account` from clean Engine revision `be616e6ba4b225222f7c335e37051545c4a63759`, with its SDK, supplies both opening-fill and closing-mark projections. Study code constructs requests and independently checks every held symbol/quantity, supplied fill fees, cash and NAV; it never substitutes its own cash or NAV. The source-bound integration does not certify an installed release. Independent arithmetic checks across all 822 accounts have maximum cash and NAV errors below 0.00000034 CNY. Input/provider files were fingerprinted before and after reads; private fills and locators remain outside Git. Analysis implementation is fixed at `015919f79ee7f32834f63b6d37a30100010367aa`.

**Material limits:** eligibility is reconstructed, not revision safe. Open/suspension/upper-limit observations and full-day traded amount are descriptive gates; full-day amount is ex-post, and no timestamp proves executable information at 09:30. Hypothetical fractional open fills are not a matching model. Board lots, spreads, impact and actual dated fees are absent. All opening inventory is zero, so there are no inherited entitlements; this does not solve corporate-action handling for carried positions. T+1, exits, settlement and terminal recovery remain unimplemented in this pilot.

All 822 close projections have required marks for their hypothetical held inventory, while failed target slots stay cash. This does **not** improve the earlier monthly endpoint-completeness statistic: the sample unit and admitted inventory differ. No target member is silently removed to manufacture a complete account. Future work must use full original target requests, retained cash and unresolved inventory in a properly admitted multi-day ledger.

SC-008 remains partial; SC-020 advances to partial for matched entry-fee accounting only. Agenda totals: 6 done, 16 partial, 8 waiting. Next steps are dated fee/lot inputs, corporate-action entitlements, multi-day raw-share valuation, drift-aware orders and frozen-cohort exits. Only then can the three arms support matched net-return inference and subsequent style attribution.

The final run independently checks per-symbol quantities at entry and close: maximum difference is zero shares. Fill-fee differences are below 0.000000001 CNY. The initial run checked cash/NAV only and remains a retained preliminary record; these extended checks belong to the final rerun, whose aggregate account/fill outputs match the initial run bytewise.
