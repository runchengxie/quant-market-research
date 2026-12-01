# Common-market activity comparison

This method describes average traded value divided by total capitalization, in basis points per source session. It is not share turnover rate, a strategy return, an investable benchmark, or a capital-capacity estimate. US average traded value is a closing-price-times-volume proxy; A-share average traded value is reported.

`market_research.liquidity_activity.build_activity` consumes the already-reviewed source-feature eligibility and frozen common local-date calendar. It retains the USD100m–1bn size band and the two admitted USD average-traded-value bands. It never rebuilds the published support grid or reads raw prices. Local date labels do not represent simultaneous global information.

Daily cell medians are compared with the same market's broad source-eligible median. Period quantiles weight dates equally. Low/middle/high activity states use the strictly preceding126 common dates, with tie midranks and fixed20%/80% boundaries; incomplete history remains unknown. Conditional summaries retain state denominators and unknown rows. Benchmark composition and states differ across markets and are retrospective, not point-in-time investment universes.

The runner `scripts/build_liquidity_activity.py` requires the admitted protocol/calendar hashes, feature preflight and matching dependency receipt. It fails closed on changed inputs, duplicate keys, invalid values, wrong source import, dirty source or calendar mismatch. Outputs are private aggregates under a caller-supplied data root; scratch is external and task-owned. Source/runtime/lock identities and before/after hashes accompany the outputs. No public numeric result or website update is included in this change.
