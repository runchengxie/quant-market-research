# Small-cap input admission: status, endpoints and financial vintages

[简体中文](smallcap-input-admission-20261129.zh-CN.md)

The next useful step is an audited account sample, not a new net-return claim. Three diagnostics now cover the frozen raw-score targets: observed formation eligibility, required entry/exit endpoints, and retained financial vintages. [Reviewed aggregate](../../../studies/smallcap_investability/input-readiness-reviewed.json) · [Task registry](../../../studies/smallcap_investability/README.md).

The sample contains 137 monthly formations (March 2015–July 2026), two size scopes and three arms: benchmark, excluding high turnover, and low turnover. There are 822 formation groups, 816 interval groups and six censored final groups. Formation-weight means use 137 dates per arm/scope; endpoint-weight means use 136. These are distinct from the earlier 86/134/136-period return studies.

| Smallest-20% arm | Original observed ST weight | Original missing exit weight | Reconstructed missing exit weight |
| --- | ---: | ---: | ---: |
| Benchmark | 8.54% | 1.49% | 1.27% |
| Excluding high turnover | 9.88% | 1.47% | 1.24% |
| Low turnover | 16.58% | 1.58% | 1.16% |

Observed ST membership is particularly material in the low-turnover arm. This is a composition diagnostic, not evidence that ST explains its returns. The source is reconstructed PIT with revision safety explicitly false; it cannot certify historical membership or information availability.

A counterfactual rejects only observed formation-date problems (missing formation quote/status/list date/instrument, ST, prelisting or observed delisting), retaining the original size cohorts and ranking eligible finite signals. It never filters on future prices. All reconstructed arms have zero observed ST weight by construction. Smallest-20% low-turnover mean names fall from 160.3 to 145.7; target half-L1 change rises from 25.84% to 26.66%. This is target movement, not realized turnover, execution cost or an isolated causal effect.

Only 69 original and 115 reconstructed groups have every required raw and adjusted endpoint, out of 816 interval groups. Missing members remain in the audit; no gaps are bridged and no missing returns become zero. An endpoint is not a full mark-to-market history. Suspension, upper-limit open observations, corporate actions, entitlement completeness, fees and failed orders require separate account rules. No share ledger is admitted here.

For financial support, disclosure-date-only matching to finite ROE within 550 calendar days covers 98.59% of original smallest-20% low-turnover target weight on average. This is a declared coverage upper bound, not a quality-factor result. All retained finite-ROE bundle observations are dated 14 August 2026, after the final formation. Requiring the local version to have been observed strictly before formation gives zero coverage. This does not mean historical financial statements did not exist; these retained versions do not prove their historical values were known. Industry history has effective dates but no observed/announcement timestamp, so effective dates alone do not establish PIT industry attribution.

Implementation at `66b92d834f2b5eb090e6380d32b654cb58b17bb5`: `run_smallcap_admission.py`, `build_reconstructed_smallcap_targets.py`, `audit_reconstructed_smallcap_targets.py`, and `probe_smallcap_financial_support.py`. The source-quote audit and financial leaves were fingerprinted before and after reads. The initial counterfactual and target-file financial receipts used post-read hashes only; their before/after input guard was added following review. The published numbers retain that initial-run provenance limitation. Private member flags and source locators remain outside Git; the public projection contains only aggregate rows and hashes. An independent SQL join checked all 822 original formation groups (ST-weight maximum error below 4e-16) and confirmed that reconstructed targets retain future price gaps.

Proceed in this order:

1. Recover revision-safe status and financial/industry observation histories, with explicit unknowns.
2. Select a bounded account sample using input availability rules fixed before assessing returns; retain failed orders and cash.
3. Build raw-share valuation and corporate-action entitlements, then dated fees and execution scenarios.
4. Re-run low-turnover deconfounding and Barra-style exposures on the same admitted sample. Separate size, liquidity, reversal, volatility and industry effects; residual returns are model-dependent, not automatically alpha.
5. Run K × weighting and signal-vs-portfolio blending controls, then capacity/liquidity stress and untouched holdout validation. Select robust regions rather than a historical winner.

SC-003, SC-005 and SC-024 move from waiting to partial. The agenda now contains six done, fourteen partial and ten waiting tasks; this diagnostic does not certify their investment hypotheses.
