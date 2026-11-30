"""Fixed common-calendar size/ADV support counts, never returns or capacity."""

from __future__ import annotations

from datetime import date

from .liquidity_rebuild import _identifier

MARKETS = ("US", "A-share")
CAP_EDGES = (100_000_000, 1_000_000_000)
ADV_EDGES = (1_000_000, 10_000_000)


def _records(cursor):
    names = [item[0] for item in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]


def validate_features(con, source):
    source = _identifier(source)
    schema = {row[0]: row[1] for row in con.execute(f"DESCRIBE {source}").fetchall()}
    required = {
        "market",
        "symbol",
        "date",
        "eligible",
        "exclusion_reason",
        "currency",
        "market_cap_usd",
        "adv20_usd",
        "market_cap_native",
        "adv20_native",
        "median20_native",
        "median20_usd",
        "usd_per_native",
        "fx_date",
        "history_count",
        "session_distance",
        "turnover_count",
        "prior_eligible",
    }
    if required - schema.keys():
        raise ValueError(f"missing feature columns: {sorted(required - schema.keys())}")
    if schema["eligible"] != "BOOLEAN" or schema["prior_eligible"] != "BOOLEAN":
        raise ValueError("eligibility fields must be boolean")
    invalid_keys = con.execute(f"""SELECT count(*) FROM {source} WHERE market IS NULL
        OR symbol IS NULL OR trim(symbol)='' OR date IS NULL OR eligible IS NULL""").fetchone()[0]
    if invalid_keys:
        raise ValueError("null/empty feature key or eligibility")
    duplicates = con.execute(f"""SELECT count(*) FROM (SELECT market,symbol,date
        FROM {source} GROUP BY ALL HAVING count(*)>1)""").fetchone()[0]
    if duplicates:
        raise ValueError("duplicate feature keys")
    markets = {row[0] for row in con.execute(f"SELECT DISTINCT market FROM {source}").fetchall()}
    if markets != set(MARKETS):
        raise ValueError("both markets US/A-share must be present, with no other market")
    contradictory = con.execute(f"""SELECT count(*) FROM {source}
        WHERE eligible <> (exclusion_reason IS NULL)""").fetchone()[0]
    if contradictory:
        raise ValueError("eligible/exclusion reason mismatch")
    predicates = [
        "history_count=20",
        "turnover_count=20",
        "session_distance=20",
        "prior_eligible",
        "isfinite(market_cap_usd) AND market_cap_usd>0",
        "isfinite(market_cap_native) AND market_cap_native>0",
        "isfinite(adv20_usd) AND adv20_usd>=0",
        "isfinite(adv20_native) AND adv20_native>=0",
        "isfinite(median20_usd) AND median20_usd>=0",
        "isfinite(median20_native) AND median20_native>=0",
        "isfinite(usd_per_native) AND usd_per_native>0",
        "fx_date < date AND datediff('day',fx_date,date)<=7",
        "((market='US' AND currency='USD') OR (market='A-share' AND currency='CNY'))",
    ]
    for field in ("market_cap", "adv20", "median20"):
        predicates.append(
            f"abs({field}_usd-{field}_native*usd_per_native)"
            f" <= greatest(1e-8,abs({field}_usd)*1e-10)"
        )
    condition = " AND ".join(f"({value})" for value in predicates)
    invalid = con.execute(f"""SELECT count(*) FROM {source} WHERE eligible
        AND NOT coalesce(({condition}),false)""").fetchone()[0]
    if invalid:
        raise ValueError(f"invalid eligible feature contract: {invalid} rows")
    return {"duplicate_keys": duplicates, "invalid_eligible_rows": invalid}


def build_support_grid(con, source, start=date(2020, 1, 1), end=date(2024, 12, 31)):
    source = _identifier(source)
    if start > end:
        raise ValueError("start must precede end")
    checks = validate_features(con, source)
    con.execute(
        f"""CREATE OR REPLACE TEMP TABLE support_rows AS
        SELECT market,symbol,date,market_cap_usd,adv20_usd,
          CASE WHEN market_cap_usd<1e8 THEN 0 WHEN market_cap_usd<1e9 THEN 1 ELSE 2 END cap_bucket,
          CASE WHEN adv20_usd<1e6 THEN 0 WHEN adv20_usd<1e7 THEN 1 ELSE 2 END adv_bucket
        FROM {source} WHERE eligible AND date BETWEEN ? AND ?""",
        [start, end],
    )
    con.execute("""CREATE OR REPLACE TEMP TABLE common_support_dates AS
        SELECT date FROM support_rows GROUP BY date HAVING count(DISTINCT market)=2""")
    dates = [
        str(row[0])
        for row in con.execute("SELECT date FROM common_support_dates ORDER BY date").fetchall()
    ]
    if not dates:
        raise ValueError("no common eligible dates for both markets")
    available = {
        market: [
            str(row[0])
            for row in con.execute(
                "SELECT DISTINCT date FROM support_rows WHERE market=? ORDER BY date", [market]
            ).fetchall()
        ]
        for market in MARKETS
    }
    con.execute("""CREATE OR REPLACE TEMP TABLE common_support_rows AS SELECT f.*
        FROM support_rows f JOIN common_support_dates USING(date)""")
    con.execute("""CREATE OR REPLACE TEMP TABLE support_daily AS
        WITH counts AS (SELECT market,date,cap_bucket,adv_bucket,count(*) n
          FROM common_support_rows GROUP BY ALL)
        SELECT m.market,d.date,c.range::INTEGER cap_bucket,a.range::INTEGER adv_bucket,
          coalesce(n,0)::BIGINT daily_count
        FROM (VALUES ('US'),('A-share')) m(market)
        CROSS JOIN common_support_dates d CROSS JOIN range(3) c CROSS JOIN range(3) a
        LEFT JOIN counts q ON q.market=m.market AND q.date=d.date
          AND q.cap_bucket=c.range AND q.adv_bucket=a.range""")
    cells = _records(
        con.execute("""WITH daily AS (
          SELECT market,cap_bucket,adv_bucket,min(daily_count) min_daily_count,
          median(daily_count) median_daily_count,
          quantile_cont(daily_count,.25) p25_daily_count,
          quantile_cont(daily_count,.75) p75_daily_count,
          count(*) FILTER(WHERE daily_count=0) empty_days,
          count(*) FILTER(WHERE daily_count>0) present_days
          FROM support_daily GROUP BY ALL), observed AS (
          SELECT market,cap_bucket,adv_bucket,count(*) security_days,
          count(DISTINCT symbol) unique_identifiers,
          count(*) FILTER(WHERE adv20_usd=0) zero_adv_security_days
          FROM common_support_rows GROUP BY ALL)
        SELECT d.*,coalesce(o.security_days,0)::BIGINT security_days,
          coalesce(o.unique_identifiers,0)::BIGINT unique_identifiers,
          coalesce(o.zero_adv_security_days,0)::BIGINT zero_adv_security_days
        FROM daily d LEFT JOIN observed o USING(market,cap_bucket,adv_bucket)
        ORDER BY market,cap_bucket,adv_bucket""")
    )
    support = []
    for cap in range(3):
        for adv in range(3):
            pair = [c for c in cells if c["cap_bucket"] == cap and c["adv_bucket"] == adv]
            support.append(
                {
                    "cap_bucket": cap,
                    "adv_bucket": adv,
                    "both_observed": all(c["security_days"] > 0 for c in pair),
                    "both_persistently_nonempty": all(c["min_daily_count"] >= 1 for c in pair),
                }
            )
    exclusions = {}
    for market in MARKETS:
        exclusions[market] = dict(
            con.execute(
                f"""SELECT
          coalesce(cast(exclusion_reason AS VARCHAR),'included'),count(*) FROM {source}
          WHERE market=? AND date BETWEEN ? AND ? GROUP BY 1""",
                [market, start, end],
            ).fetchall()
        )
    return {
        "schema_version": "liquidity.common_support_grid.v1",
        "start": str(start),
        "end": str(end),
        "markets": list(MARKETS),
        "cap_edges_usd": list(CAP_EDGES),
        "adv_edges_usd": list(ADV_EDGES),
        "common_dates": dates,
        "market_dates_excluded": {
            market: sorted(set(available[market]) - set(dates)) for market in MARKETS
        },
        "feature_checks": checks,
        "exclusions": exclusions,
        "cells": cells,
        "common_support": support,
        "daily_counts": _records(
            con.execute("SELECT * FROM support_daily ORDER BY market,date,cap_bucket,adv_bucket")
        ),
        "semantics": "retrospective observed local-date support; no returns/PIT/execution claim",
    }
