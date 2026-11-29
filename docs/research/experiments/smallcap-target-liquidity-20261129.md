# Target breadth, holding buffers and lagged liquidity

[简体中文](smallcap-target-liquidity-20261129.zh-CN.md)

Holding buffers reduce target changes in the retained small-stock sample; residualizing the signal produces substantially less stable targets. Neither observation establishes better returns or executable capacity. [All 84 specifications](../../../studies/smallcap_investability/target-liquidity-reviewed.json) · [Task register](../../../studies/smallcap_investability/README.md).

The matched sample has 134 monthly formations, June 2015–July 2026, and 133 target transitions per specification. Define the original smallest-market-cap20% cohort before formation-only observed eligibility filtering. Require both archived raw low-turnover and fully controlled residual scores to be finite; both signals use exactly this support. The137-date raw-only study remains a different sample. Data are reconstructed and not revision-safe historical eligibility. No future-price filter is used.

The complete grid is K=10,30,50,100,150,300,400; rank exponent gamma=0,.5,1; exit buffer=K or ceil(1.5K). Ties break by symbol. Retain previous members only if they remain in current common support and inside the exit rank, then fill by current signal rank. Weights use descending ranks within the final selection raised to gamma. K shortfalls remain explicit. All 84 specifications and 11,256 formation rows were retained, without selecting a best cell.

| Signal, equal-weight K | No-buffer mean target half-L1 | 1.5K-buffer mean target half-L1 |
| --- | ---: | ---: |
| Raw,10 | 41.88% | 34.14% |
| Raw,50 | 33.44% | 24.51% |
| Raw,150 | 25.15% | 17.59% |
| Residual,10 | 88.35% | 85.04% |
| Residual,50 | 77.55% | 69.13% |
| Residual,150 | 57.92% | 42.97% |

These are paired target-weight changes, not actual turnover. There is no price drift, cash, failed order, fee or return computation. Buffer effects on signal strength, risk and returns remain unmeasured. Large K may encounter insufficient support (K=400 averages 397.7 names); never interpret a shortfall as a successful fixed-K portfolio. Residualization does not mechanically improve an investable strategy, and the result motivates testing its additional trading demand.

For each formation/security, ADV requires 20 finite nonnegative daily amount observations on the 20 official sessions strictly before formation. A missing observation leaves ADV unknown; zero trading days count as zero only when the source reports zero. Selected names with unknown ADV remain in the denominator. TuShare daily amount is in thousand CNY and is converted to CNY, as documented in the [official daily API](https://tushare.pro/document/2?doc_id=27). No report-time certification is inferred from the source's current history.

At capital C and participation p, the diagnostic takes the maximum known target-position budget ratio C×w/(p×ADV20) on each date. Capital scenarios are 1m/10m/100m CNY and participation assumptions 1/3/5%. A ratio above one means that position exceeds that assumed one-day volume budget; it is not an observed fill duration or a capacity estimate. Unknown ADV can conceal a larger requirement. This is a full-position funding proxy, not incremental rebalance demand, and maximum-known ratios can be dominated by low-volume outliers; the aggregate includes median and 95th percentile alongside the mean.

For equal-weight Top50 without buffering, mean known ADV target-weight coverage is 98.81% for raw and 95.99% for residual. At 10m CNY and 1% participation, mean datewise maximum-known ratios are 18.65 and 1.83 respectively. Higher stability therefore does not imply greater underlying liquidity. These numbers cannot rank net strategies: the signals select different stocks, missing coverage differs, and impact/spread, realized trades, limit/suspension execution and stress liquidity are not modeled.

Implementation revision 54941d1 fixes the grid and lagged query. Source inputs and output hashes are in the retained receipts; reads check input fingerprints before and after. Public assets contain only reviewed aggregate rows. SC-023 advances to partial for this funding-demand preflight, while costs, stress exits and account admission remain open. Agenda totals: 6 done, 15 partial, 9 waiting. Next: retain these targets and unknown observations in a matched share/cash account, then measure drift-aware orders, costs and frozen-cohort stress exits before any capacity claim.

The funding-ratio quantile fields explicitly refer to the 10m CNY / 1% participation scenario. A subsequent validation guard rejects unsupported interior formation dates rather than bridging target histories; the reviewed 134-date sample has no such gap.
