"""Compare disclosure-only and actually observed-vintage support, not factor alpha."""


def query_support(connection):
    """requests(date,symbol); financials(symbol,disclosure_date,bundle_available_date,roe).

    A 550-calendar-day disclosure window is a declared coverage diagnostic, not
    a validated financial-factor freshness policy. Same-day knowledge is unknown.
    """
    return connection.execute("""
        SELECT r.date,r.symbol,
          COALESCE(bool_or(isfinite(f.roe)),false) AS disclosure_only,
          COALESCE(bool_or(isfinite(f.roe) AND CAST(f.bundle_available_date AS DATE)
                          < CAST(r.date AS DATE)),false) AS observed_vintage
        FROM requests r LEFT JOIN financials f ON f.symbol=r.symbol
          AND CAST(f.disclosure_date AS DATE)<CAST(r.date AS DATE)
          AND CAST(f.disclosure_date AS DATE)>=CAST(r.date AS DATE)-INTERVAL 550 DAY
        GROUP BY r.date,r.symbol ORDER BY r.date,r.symbol
    """).fetchdf()
