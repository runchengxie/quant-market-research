# Low turnover has no established extra benefit in the smallest size group

[简体中文](size-turnover-20261130.zh-CN.md)

The new retrospective diagnostic does not establish that low turnover works especially well in the smallest capitalization quintile. After observed formation-date ST/suspension exclusions, the 60-session low-minus-high monthly return spread is 0.2509 percentage points in the smallest quintile and 1.0465 points in the largest. Their paired difference is −0.7956 points, with a 95% circular 12-month block interval of −2.2327 to +0.6184 points. This does not establish an adverse causal interaction either.

## Sample and definitions

The archived membership contains 566,283 formation/security records at 138 dates. Actual formation-date total capitalization defines five groups before signal or status filtering; it replaces the legacy industry-adjusted size score for this separate study. All turnover versions share finite, nonnegative observations over the strictly preceding 60 exchange sessions. Missing sessions are not compressed. Prior-1 and 20-session versions are declared sensitivities, not alternatives selected by performance. Returns use the exact next-session adjusted open and next archived formation adjusted close. The final July 2026 formation is censored. The common comparison has 135 formations, April 2015–June 2026.

The 60-session mean matches the archived raw descriptor exactly for all 521,325 paired finite observations. The archive has 549,897 finite descriptor rows, so agreement on the paired subset does not establish equivalence of missing-data support. The 120-session replay discrepancy remains unresolved.

Both the original archived membership and an observed non-ST/non-suspended formation subset are shown. Size groups are never redefined after status exclusions. Eligibility and price vintages are reconstructed and not revision-safe PIT; the study is conditional on archive membership, not the historical full eligible market or an absolute microcap universe.


The earlier 86-period positive-PE/common-control sample is distinct. These series must not be spliced or differenced as if they shared one universe.

This study uses `turnover_rate`, which the [Tushare daily-basic documentation](https://tushare.pro/document/2?doc_id=32) defines against unrestricted circulating shares. `turnover_rate_f` uses free-float shares and is a separate field. The one-session variant here is strictly lagged, unlike the earlier formation-day archive label.

## Separate legs and interaction

Observed-non-ST sample, 60-session signal. Values are equal-date means of gross conditional endpoint returns in percentage points.

| Size quintile | Low turnover | High turnover | Low minus high | 95% block interval for spread |
| --- | ---: | ---: | ---: | --- |
| 1, smallest | 1.6175 | 1.3666 | 0.2509 | −0.5271 to 0.9895 |
| 2 | 1.2235 | −0.5199 | 1.7435 | 1.1711 to 2.3230 |
| 3 | 0.7158 | −0.8207 | 1.5365 | 0.9120 to 2.1663 |
| 4 | 0.4817 | −1.0162 | 1.4979 | 0.8167 to 2.2281 |
| 5, largest | 0.4313 | −0.6152 | 1.0465 | −0.0209 to 2.0127 |

In the smallest quintile, both legs have positive historical means. The middle quintiles combine positive low-turnover means with negative high-turnover means. These are conditional group descriptions, not proof that exclusions or a tilt generate net investment alpha. Prior-1 and 20-session smallest-minus-largest interactions are −0.7036 and −0.8739 points; both intervals cross zero. The original archive sensitivity has the same qualitative interaction result. Repeated research and multiple subgroup comparisons remain unadjusted selection risks.

## Three-arm diagnostic and missingness

Within the smallest size quintile, the conditional benchmark mean is 1.5813% per month; excluding the highest-turnover fifth gives 1.6339%; selecting the lowest-turnover fifth gives 1.6175%. The differences of roughly 0.0526 and 0.0362 percentage points precede transaction costs. Membership and breadth intentionally differ, so these differences are neither a cost estimate nor a matched-K effect.

Mean observed endpoint weights are 98.62%, 98.63% and 98.75%, respectively; minimum weights are 87.89%, 87.98% and 91.36%. The lowest individual-cell coverage across all admitted-sample variants is 81.54%. Missing outcomes remain members in coverage denominators, while reported means condition on observed endpoints. They do not reconcile a fully invested account, and non-random missingness can change the result. Administrative censoring is excluded from outcome coverage and reported separately.

The study does not admit a raw-share ledger, corporate-action entitlements, dated fees or failed-order inventory. A calibrated net-account comparison, K/weight optimization, new holdout and machine-learning improvement are not established. The earlier admission audit still blocks those account claims.

## Reproduction and review

Run `scripts/run_size_turnover.py --panel <retained-signal-panel> --locators <frozen-admission-locators> --output <new-external-directory>` with `PYTHONPATH=src`. Source revision, dependency locks, before/after input hashes and private extraction are retained in the task records. A retained re-summary script uses the fingerprinted extraction to apply the censoring correction without rereading vendor leaves. Independent SQL reconstructed 20,250 monthly cells across both samples and all windows; counts agree exactly and maximum mean-return error is below 5e-16.

The reviewed public asset is `web/src/data/size-turnover-reviewed.json`, SHA-256 `465edb7e20b059a2ca615192b306a3c3aa30fcbe9279c6f7f3f3f27e26d84273`. It contains only aggregate cells, separate legs, intervals, yearly contrasts, three-arm summaries and descriptor audit totals. No security identifiers, raw quotes or private paths are published. Evidence remains a retrospective conditional-return diagnostic.
