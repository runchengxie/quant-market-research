# Measured style proxies represent part of the conditional small-stock return

[简体中文](aligned-style-20261130.zh-CN.md) · [Frozen protocol](aligned-style-protocol-20261130.md) · [Reviewed aggregate](../../../web/src/data/aligned-style-reviewed.json)

The measured proxies represent much of the positive low-turnover return relative to the broad archived sample, but they do not establish a complete explanation of small-stock returns. In this fixed common-case diagnostic, the smallest-quintile low-turnover arm has a gross monthly mean 1.1277 percentage points above the broad benchmark. The base model represents 0.9600 points and leaves 0.1677 points unexplained, with a historical block interval crossing zero. The whole smallest-quintile benchmark still has a positive 0.4513-point residual. Missing value/industry information, uncertain control clocks and selective outcome coverage prevent a full historical attribution claim.

The high-turnover arm has particularly incomplete control coverage: over the 133 fitted dates, mean joint coverage is 92.06%, with a minimum of 43.18%. These conditional outcomes cannot repair the original full-member returns. The model is explanatory and fitted to the same outcomes it decomposes; small residuals are not independent evidence of predictive validity or alpha.

## One aligned sample, with explicit exclusions

Join exactly 566,283 formation/security keys from the retained capitalization/strict-turnover extraction and archived descriptor panel. Retain the reviewed 60-session observed-non-ST study's capitalization buckets and eligibility rules, defined before outcomes. The source supports 135 formations, April 2015–June 2026. April and May 2015 have no complete joint control support; both nested models therefore fit the same 133 dates, June 2015–June 2026. July 2026 is administratively censored (5,187 eligible signal-support rows), not a missing outcome. This is a new aligned subset of the 135 study, separate from the earlier 86-period return and 134-date exposure samples.

Actual capitalization is observed at formation. The turnover signal averages the preceding 60 exchange sessions, excluding formation day. Each outcome runs from the exact next-session adjusted open to the next archived formation adjusted close. It is a gross endpoint price change, without share/cash accounting, corporate-action entitlements, fees or failed-order inventory. Reconstructed status, membership and price vintages are not revision-safe PIT.

Base controls are log actual capitalization and archived lower-volatility, traded-value activity, illiquidity, medium-term momentum and short reversal scores. Metadata identifies these columns, but does not recover their exact generating revision, all windows, clipping, lag or observation vintage. The nominal `20d`, `126_21d` and `21d` labels remain identifiers, not independently verified clocks. No current industry labels, value proxy or missing-value zeros are substituted. The additional low-turnover control is negative log(1 + strict preceding-60-session turnover).

Standardize on the broad admitted formation support before selecting complete outcomes; use equal-weight OLS with a cross-sectional intercept and zero ridge. The intercept is not a market factor. Both models use the identical complete-descriptor/observed-outcome securities each date. Rank deficiency or condition number above 1e8 makes a design unsupported; no variables are removed based on results. Existing public Platform APIs estimate slopes and reconcile contributions; this study adds no risk engine or covariance forecast.

| Original group | Member observations across 135 dates | Joint supported observations | Mean joint weight on 133 fit dates | Minimum joint weight on fit dates |
|---|---:|---:|---:|---:|
| Broad benchmark | 504,328 | 492,001 | 97.66% | 85.47% |
| Smallest-quintile benchmark | 93,788 | 91,302 | 97.24% | 82.02% |
| Smallest, excluding high turnover | 75,088 | 73,813 | 98.53% | 86.92% |
| Smallest, low turnover | 18,816 | 18,528 | 98.66% | 87.80% |
| Smallest, high turnover | 18,700 | 17,489 | 92.06% | 43.18% |

Joint support requires every control and the outcome. Missing members remain in these denominators. Reported returns and decomposition are equal weights on each arm's supported subset; they are not renormalized estimates for the original full portfolio. No broad formation has full joint support. Dropping different names from low/high arms can change their comparison; the earlier 135-study smallest low-minus-high mean of 0.2509 points must not be interpreted as the same estimate as the 133-date 0.5463-point mean here.

## Conditional gross returns and decomposition

Values are equal-date means in monthly percentage points. Broad conditional return averages 0.3757%. Each active return is relative to that date's broad complete-case benchmark. Contributions plus residual reconcile the active conditional mean; they are not independent causal components.

| Smallest-quintile arm | Conditional gross mean | Active mean | Base represented contribution | Base residual [95% block interval] | With-turnover residual [95% block interval] |
|---|---:|---:|---:|---:|---:|
| Benchmark | 1.3961% | 1.0205 | 0.5692 | 0.4513 [0.2594, 0.6482] | 0.4417 [0.2555, 0.6291] |
| Excluding high turnover | 1.5068% | 1.1311 | 0.6675 | 0.4636 [0.2939, 0.6235] | 0.3499 [0.2051, 0.4987] |
| Low turnover | 1.5034% | 1.1277 | 0.9600 | 0.1677 [−0.0864, 0.4437] | −0.1398 [−0.3568, 0.0885] |
| High turnover | 0.9571% | 0.5814 | 0.1622 | 0.4192 [−0.0326, 0.9102] | 0.8488 [0.4266, 1.2855] |

For the low-turnover arm relative to the broad sample, base contributions are size +0.3120, low volatility +0.2561, activity +0.1147, illiquidity +0.3108, momentum −0.0573 and reversal +0.0237 points. Adding turnover changes the fitted size contribution to +0.6525 and activity to −0.2300, while turnover contributes +0.4642. Correlated controls redistribute explanatory return; this change does not identify independent mechanisms or incremental investment benefit.

| Fixed within-small contrast | Gross mean [95% block interval] | Base residual [95% block interval] | With-turnover residual [95% block interval] |
|---|---:|---:|---:|
| Low minus high turnover | 0.5463 [−0.0973, 1.1801] | −0.2516 [−0.7829, 0.2491] | −0.9886 [−1.3903, −0.5778] |
| Low turnover minus benchmark | 0.1072 [−0.2231, 0.4527] | −0.2836 [−0.4949, −0.0545] | −0.5815 [−0.7609, −0.3956] |
| Excluding high turnover minus benchmark | 0.1107 [0.0240, 0.1942] | 0.0123 [−0.0641, 0.0852] | −0.0917 [−0.1564, −0.0279] |

For the fixed low-minus-high contrast, the base model represents +0.7978 points against a +0.5463-point observed mean, leaving a negative residual. The extended residual becomes more negative. This is compatible with broad-sample fitted slopes representing more of the within-small spread than is observed; it does not mean trading a negative residual is profitable, that turnover causes returns, or that the model explains every original member.

All 266 fitted designs are full rank (7/8 columns); maximum condition number is 5.9255. Mean cross-sectional R² is 6.48% in the base model and 7.91% with turnover, so most individual-security return variation remains unexplained. Maximum contribution reconciliation error is 1.01e−16 in decimal-return units. Historical intervals use the protocol's fixed 2,000 circular 12-formation blocks; no multiplicity, repeated research, source-vintage or specification uncertainty adjustment is included.

## Reproduction and next acceptance

Input extraction SHA-256: `29698d88464da2c91e347ce4078b844192e1d1aebcd965e57e50f6badbcadade`; control panel: `8dc7c10c3483163703dd1c0bf5cf03b82249d2ce471f676095ca7f2101efa3e5`. Frozen fitting revision: `69229611411ba335020c776667834b08eede1f96`; Platform source: `ec107fffe253d27b0ace3f9442d60c6a48a0e1ba`. Public aggregate SHA-256: `2892019f02b424f1900597ebdf432d01b8a938dbe83fb536424de51c2c6b9bef`.

Run `PYTHONPATH=src:<public-platform-source> python scripts/run_aligned_style.py --extraction <retained-extraction> --controls <retained-controls> --output <new-external-directory>`. The runner verifies both hashes before and after reading. The initial fit was retained once; its first JSON projection failed on an unsupported-date NaN. The corrected projection uses the retained CSVs without refitting; a later alignment-only pass recovered exact censor counts and added fitted-date coverage. Receipts preserve each stage, source snapshots and dependency-lock identity outside Git. Tests cover outcome-independent standardization/groups, unknown controls, exact join identity, finite inputs, deterministic intervals, provider conservation and singular rejection.

The next stronger attribution must recover control generation and availability clocks, admit historical value and industry versions, preserve all target members through reconciled valuation, and compare a fixed model on that admitted return contract. This diagnostic narrows a public association question; it does not complete the full-account attribution gate.
