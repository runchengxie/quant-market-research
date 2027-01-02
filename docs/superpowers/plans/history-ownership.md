# Repository boundaries and migrations · Implementation history

Start here for project ownership, the Barra move and checks on dependencies shared across repositories.

These are historical proposals. Task marks record the plan at the time. Check the current code and test results before relying on a step. Each filename links to the original revision.

<details>
<summary>2026-09-07 · market-research Foundation</summary>

[2026-09-07-market-research-foundation.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-07-market-research-foundation.md)

# market-research Foundation Implementation Plan


**Goal:** Build the first working `market-research` foundation that normalizes A-share, HK, US, and JP daily data, computes lagged liquidity/capacity diagnostics, and connects the A-share microcap reconstruction without copying raw data.

**Architecture:** Create a new Python package with explicit contracts, source adapters, liquidity features, capacity calculations, index reconstruction, and report snapshots. Keep `index-research`, `market-liquidity-profiles`, and `nira` unchanged; migrate behavior through tested implementations and read-only configured data roots.

**Tech Stack:** Python 3.11+, pandas, pyarrow, DuckDB for large CSV/Parquet scans, pytest, CSV/Parquet/JSON outputs, optional Markdown report generation.

**Spec:** `docs/superpowers/specs/2026-09-07-market-research-design.md`

## Global Constraints

- Do not copy raw market data into the Git repository.
- Do not modify or delete `index-research`, `market-liquidity-profiles`, or `nira` during the foundation migration.
- Every panel row uses `(market, symbol, date)` grain.
- ADV/MedADV features are lagged by one trading day and never use same-day turnover.
- Missing observations are not silently converted to zero turnover.
- Reports must record source, as-of date, coverage, universe filter, currency, FX method, feature lag, and quality status.
- Mechanical capacity is not strategy capacity and must be labeled accordingly.
- Use `apply_patch` for source edits and keep each task independently testable.

## Planned File Structure

```text
market-research/
├── pyproject.toml
├── .gitignore
├── README.md
├── configs/
│   └── local.example.toml
├── src/market_research/
│   ├── __init__.py
│   ├── contracts.py
│   ├── provenance.py
│   ├── quality.py
│   ├── markets/
│   │   ├── __init__.py
│   │   ├── a_share.py
│   │   ├── hk.py
│   │   ├── us.py
│   │   └── jp.py
│   ├── liquidity.py
│   ├── capacity.py
│   ├── indexes.py
│   ├── reports.py
│   └── cli.py
├── tests/
│   ├── test_contracts.py
│   ├── test_quality.py
│   ├── markets/
│   │   ├── test_a_share.py
│   │   ├── test_hk.py
│   │   ├── test_us.py
│   │   └── test_jp.py
│   ├── test_liquidity.py
│   ├── test_capacity.py
│   ├── test_indexes.py
│   └── test_reports.py
└── outputs/
```

### Task 1: Bootstrap the package and configuration contract

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `README.md`
- Create: `configs/local.example.toml`
- Create: `src/market_research/__init__.py`
- Create: `src/market_research/cli.py`
- Create: `tests/test_cli.py`

**Interfaces:**
- Produces an installable package named `market-research`.
- Produces CLI entry point `market-research` with `--help` and `config inspect`.
- Configuration fields: `a_share_root`, `hk_daily_root`, `hk_valuation_root`, `hk_instruments_path`, `us_shareprices_path`, `jp_root`, `output_root`, `as_of`.

- ☐ **Step 1: Write the failing CLI test**

```python
def test_cli_help_and_config_inspect(tmp_path):
    from market_research.cli import main

    assert main(["--help"]) == 0
    assert main(["config", "inspect", "--output-root", str(tmp_path)]) == 0
```

- ☐ **Step 2: Run the focused test**

Run: `pytest tests/test_cli.py -q`

Expected: FAIL because the package and CLI do not exist.

- ☐ **Step 3: Add minimal package metadata and CLI**

Define a console script named `market-research`, use `src/` layout, and make `config inspect` print JSON containing resolved paths without requiring any source data to exist.

- ☐ **Step 4: Run the focused test**

Run: `pytest tests/test_cli.py -q`

Expected: PASS.

- ☐ **Step 5: Document local data roots**

Document the known roots: `<shared-data-root>/assets/tushare/a_share`, `<external-data-root>/hk-liquidity`, `<external-data-root>/simfin`, and `<external-data-root>/nira/current/guan-japanese-nira/data`. State that the example config contains no credentials. Add `.gitignore` rules for `configs/local.toml`, `outputs/`, `.venv/`, caches, and raw market-data extensions.

- ☐ **Step 6: Commit**

```bash
git add pyproject.toml README.md configs src tests
git commit -m "feat: bootstrap market research package"
```

### Task 2: Define the canonical panel and provenance metadata

**Files:**
- Create: `src/market_research/contracts.py`
- Create: `src/market_research/provenance.py`
- Create: `src/market_research/quality.py`
- Create: `tests/test_contracts.py`
- Create: `tests/test_quality.py`

**Interfaces:**
- `PanelMetadata` dataclass with `source`, `as_of`, `currency`, `universe_filter`, `fx_method`, `feature_lag`, `coverage_start`, `coverage_end`, `calendar_mode`, `quality_status`.
- `CANONICAL_COLUMNS` tuple containing `market`, `symbol`, `date`, `close`, `volume`, `turnover`, `market_cap`, `currency`, `is_tradable`, `is_suspended`, `source`.
- `normalize_panel(frame: pd.DataFrame, metadata: PanelMetadata) -> tuple[pd.DataFrame, PanelMetadata]`.
- `validate_panel(frame: pd.DataFrame) -> list[str]` returning deterministic issue codes.
- `write_provenance(path: Path, metadata: PanelMetadata, command: str) -> None`.

- ☐ **Step 1: Write contract and validation tests**

Cover canonical column ordering, date coercion, duplicate `(market, symbol, date)` rejection, invalid currency rejection, non-finite numeric rejection, and preservation of missing observations.

- ☐ **Step 2: Run tests to verify failure**

Run: `pytest tests/test_contracts.py tests/test_quality.py -q`

Expected: FAIL because contract types and validators do not exist.

- ☐ **Step 3: Implement contract normalization**

Normalize dates to timezone-naive dates, preserve source units in `currency`, reject duplicate keys, and require metadata fields before returning a panel.

- ☐ **Step 4: Implement provenance serialization**

Serialize metadata, input paths, command, package version, and schema version to stable sorted JSON.

- ☐ **Step 5: Run tests**

Run: `pytest tests/test_contracts.py tests/test_quality.py -q`

Expected: PASS.

- ☐ **Step 6: Commit**

```bash
git add src/market_research/contracts.py src/market_research/provenance.py src/market_research/quality.py tests/test_contracts.py tests/test_quality.py
git commit -m "feat: add canonical market panel contract"
```

### Task 3: Implement A-share, HK, and US adapters

**Files:**
- Create: `src/market_research/markets/__init__.py`
- Create: `src/market_research/markets/a_share.py`
- Create: `src/market_research/markets/hk.py`
- Create: `src/market_research/markets/us.py`
- Create: `tests/markets/test_a_share.py`
- Create: `tests/markets/test_hk.py`
- Create: `tests/markets/test_us.py`

**Interfaces:**
- `build_a_share_panel(data_root: Path, as_of: str | None = None, fx_rate: float | None = None) -> tuple[pd.DataFrame, PanelMetadata]`.
- `build_hk_panel(daily_root: Path, valuation_root: Path, instruments_path: Path, as_of: str | None = None, fx_rate: float | None = None) -> tuple[pd.DataFrame, PanelMetadata]`.
- `build_us_panel(source_path: Path, as_of: str | None = None) -> tuple[pd.DataFrame, PanelMetadata]`.

- ☐ **Step 1: Create fixture inputs**

Use tiny in-memory or temporary Parquet/CSV fixtures that include unit-bearing fields and one excluded ST/suspended/zero-volume row per market.

- ☐ **Step 2: Write failing adapter tests**

Assert A-share `amount * 1000`, `total_mv * 10000`, HK turnover and valuation conversion, US `Close * Volume`, positive market caps, and explicit metadata filters.

- ☐ **Step 3: Run focused tests**

Run: `pytest tests/markets/test_a_share.py tests/markets/test_hk.py tests/markets/test_us.py -q`

Expected: FAIL because adapters do not exist.

- ☐ **Step 4: Migrate adapter behavior**

Port the tested behavior from `market-liquidity-profiles/capacity/adapters.py` while routing every result through `normalize_panel`. Keep large SimFin reads on DuckDB when file size exceeds the existing threshold.

- ☐ **Step 5: Add source coverage diagnostics**

Record total rows, accepted rows, excluded rows, missing required columns, and date coverage in metadata or a quality result without turning missing rows into zeros.

- ☐ **Step 6: Run focused tests**

Run: `pytest tests/markets/test_a_share.py tests/markets/test_hk.py tests/markets/test_us.py -q`

Expected: PASS.

- ☐ **Step 7: Commit**

```bash
git add src/market_research/markets tests/markets
git commit -m "feat: add A-share HK and US panel adapters"
```

### Task 4: Add the JPX/J-Quants adapter from nira

**Files:**
- Create: `src/market_research/markets/jp.py`
- Create: `tests/markets/test_jp.py`
- Modify: `configs/local.example.toml`
- Modify: `README.md`

**Interfaces:**
- `build_jp_panel(data_root: Path, as_of: str | None = None, fx_rate: float | None = None) -> tuple[pd.DataFrame, PanelMetadata]`.
- `discover_jp_daily_files(data_root: Path) -> list[Path]`.

- ☐ **Step 1: Inspect representative JPX schemas**

Use DuckDB or PyArrow against one `data/daily/*/equities_bars_daily_*.parquet` and one `data/master/*/equities_master_*.csv` file. Record the exact field names used for code, date, close, volume, turnover, market cap or shares, and listing status in the adapter test fixture.

- ☐ **Step 2: Write failing JP adapter tests**

Cover JPY currency, code normalization, daily turnover mapping, master status filtering, as-of cutoff, and a missing-turnover case that remains missing rather than becoming zero.

- ☐ **Step 3: Run focused tests**

Run: `pytest tests/markets/test_jp.py -q`

Expected: FAIL because the JP adapter does not exist.

- ☐ **Step 4: Implement schema-tolerant JP adapter**

Read only the needed daily and master columns, join by stable code/date semantics, emit native JPY values, and mark unavailable market cap or turnover as missing with a quality warning. Do not use minute or trade data in this adapter.

- ☐ **Step 5: Add live local smoke test command**

Add a documented command that discovers the nira data root and prints row counts/date bounds without writing outputs.

- ☐ **Step 6: Run tests and smoke check**

Run: `pytest tests/markets/test_jp.py -q`

Expected: PASS. Then run the documented smoke command against `<external-data-root>/nira/current/guan-japanese-nira/data` and confirm it reports non-empty daily data.

- ☐ **Step 7: Commit**

```bash
git add src/market_research/markets/jp.py tests/markets/test_jp.py configs/local.example.toml README.md
git commit -m "feat: add JPX daily panel adapter"
```

### Task 5: Build lagged liquidity features and capacity surfaces

**Files:**
- Create: `src/market_research/liquidity.py`
- Create: `src/market_research/capacity.py`
- Create: `tests/test_liquidity.py`
- Create: `tests/test_capacity.py`

**Interfaces:**
- `add_lagged_liquidity(panel: pd.DataFrame, windows: tuple[int, ...] = (20, 60)) -> pd.DataFrame`.
- `build_capacity_surface(panel: pd.DataFrame, participation_rates: tuple[float, ...], horizons: tuple[int, ...]) -> pd.DataFrame`.
- `build_instrument_capacity(panel: pd.DataFrame, participation_rates: tuple[float, ...], horizons: tuple[int, ...]) -> pd.DataFrame`.

- ☐ **Step 1: Write failing liquidity tests**

Use a three-symbol, six-date fixture and assert that the first complete window is missing, date `t` uses turnover through `t-1`, and market boundaries do not mix.

- ☐ **Step 2: Run focused tests**

Run: `pytest tests/test_liquidity.py -q`

Expected: FAIL.

- ☐ **Step 3: Implement lagged ADV/MedADV**

Group by `(market, symbol)`, sort by date, shift one observation before rolling, and use `min_periods=window`. Preserve `is_tradable` and missing rows.

- ☐ **Step 4: Write failing capacity tests**

Assert `daily_capacity = participation_rate * lagged_liquidity`, `horizon_capacity = daily_capacity * horizon`, zero capacity for non-tradable rows, and explicit quality values for missing/zero liquidity.

- ☐ **Step 5: Implement capacity surfaces**

Port the mechanical formulas and lower-tail diagnostics from `market-liquidity-profiles/capacity`, retaining market/date/bucket counts, tradable coverage, quantiles, top-10 share, and HHI. Name the result `mechanical_capacity` in documentation and output metadata.

- ☐ **Step 6: Run focused tests**

Run: `pytest tests/test_liquidity.py tests/test_capacity.py -q`

Expected: PASS.

- ☐ **Step 7: Commit**

```bash
git add src/market_research/liquidity.py src/market_research/capacity.py tests/test_liquidity.py tests/test_capacity.py
git commit -m "feat: add lagged liquidity and capacity surfaces"
```

### Task 6: Migrate the A-share microcap reconstruction

**Files:**
- Create: `src/market_research/indexes.py`
- Create: `tests/test_indexes.py`
- Modify: `README.md`

**Interfaces:**
- `reconstruct_smallest_cap_index(panel: pd.DataFrame, constituent_count: int = 400) -> pd.DataFrame`.
- `summarize_nav(nav: pd.DataFrame) -> dict[str, object]`.
- `build_underwater_periods(nav: pd.DataFrame) -> pd.DataFrame`.

- ☐ **Step 1: Write regression fixtures from index-research**

Create a small deterministic panel with market caps, adjusted closes, ST/suspension flags, and next-day dates. Encode the expected selected count, daily return, NAV, and underwater episode.

- ☐ **Step 2: Run focused tests**

Run: `pytest tests/test_indexes.py -q`

Expected: FAIL.

- ☐ **Step 3: Port the microcap rule**

Use the existing rule: Shanghai/Shenzhen equities, exclude ST/suspended, rank by total market cap on date `t`, select the smallest 400, equal weight, and calculate next-trading-day adjusted-close returns only when the next stock date equals the next market date.

- ☐ **Step 4: Add liquidity-aware output columns**

Join lagged `medadv20`, `is_tradable`, and capacity fields by `(market, symbol, date)` without changing the return calculation. Report selected count, priced count, excluded count, and missing-liquidity count.

- ☐ **Step 5: Run regression tests**

Run: `pytest tests/test_indexes.py -q`

Expected: PASS and equal results for the fixture-based reconstruction.

- ☐ **Step 6: Commit**

```bash
git add src/market_research/indexes.py tests/test_indexes.py README.md
git commit -m "feat: connect microcap reconstruction to canonical panel"
```

### Task 7: Create cross-market report outputs

**Files:**
- Create: `src/market_research/reports.py`
- Create: `tests/test_reports.py`
- Modify: `src/market_research/cli.py`

**Interfaces:**
- `build_liquidity_report(panels: dict[str, pd.DataFrame], metadata: dict[str, PanelMetadata]) -> dict[str, object]`.
- `write_report_bundle(report: dict[str, object], output_root: Path) -> None`.
- CLI command: `market-research report liquidity --config configs/local.toml`.

- ☐ **Step 1: Write failing report tests**

Assert stable market ordering, market-cap buckets, median/mean/P90 turnover, lower-tail counts, metadata status, and JSON/CSV output paths.

- ☐ **Step 2: Run focused tests**

Run: `pytest tests/test_reports.py -q`

Expected: FAIL.

- ☐ **Step 3: Implement report aggregation**

Generate `liquidity_summary.csv`, `liquidity_report.json`, `capacity_surface.csv`, `coverage_diagnostics.csv`, and `provenance.json`. Keep native-currency and USD-normalized values separate.

- ☐ **Step 4: Implement partial-market behavior**

If a source is unavailable, emit a structured `incomplete` market result and continue other markets. Fail only when no market produces a valid panel or when a required schema is invalid.

- ☐ **Step 5: Run tests**

Run: `pytest tests/test_reports.py -q`

Expected: PASS.

- ☐ **Step 6: Commit**

```bash
git add src/market_research/reports.py src/market_research/cli.py tests/test_reports.py
git commit -m "feat: generate cross-market liquidity reports"
```

### Task 8: Wire the end-to-end command and local smoke run

**Files:**
- Modify: `src/market_research/cli.py`
- Modify: `configs/local.example.toml`
- Modify: `README.md`
- Create: `tests/test_end_to_end.py`

**Interfaces:**
- CLI command: `market-research report liquidity --config <path>`.
- CLI command: `market-research report microcap --config <path>`.
- CLI command: `market-research validate --config <path>`.

- ☐ **Step 1: Write failing end-to-end test**

Use fixture roots for all four markets, run the liquidity command, and assert the report bundle plus provenance files exist and can be parsed.

- ☐ **Step 2: Run focused test**

Run: `pytest tests/test_end_to_end.py -q`

Expected: FAIL.

- ☐ **Step 3: Create the local runtime config**

Create `configs/local.toml` from the example with the discovered local paths. Keep it ignored by Git because paths are machine-specific. The committed `configs/local.example.toml` remains the portable template.

- ☐ **Step 4: Implement command orchestration**

Load config, discover available source roots, build panels, run quality checks, add lagged features, build capacity surfaces, and write the report bundle. Preserve command and source metadata.

- ☐ **Step 5: Add microcap command**

Build the A-share panel, run the smallest-400 reconstruction, and write `microcap_nav.csv`, `microcap_summary.json`, and `microcap_underwater_periods.csv` with the research-reconstruction caveat.

- ☐ **Step 6: Run fixture end-to-end test**

Run: `pytest tests/test_end_to_end.py -q`

Expected: PASS.

- ☐ **Step 7: Run local read-only smoke tests**

Run against the known paths:

```bash
uv run --project <repository-root> market-research validate --config configs/local.toml
uv run --project <repository-root> market-research report liquidity --config configs/local.toml
```

Expected: no raw files are created or modified; outputs are written only under the configured output root, and missing sources are reported explicitly.

- ☐ **Step 8: Commit**

```bash
git add src tests configs README.md
git commit -m "feat: add end-to-end market research commands"
```

### Task 9: Full verification and handoff documentation

**Files:**
- Modify: `README.md`
- Create: `docs/data-contract.md`
- Create: `docs/runbook-local.md`
- Create: `docs/compatibility.md`

- ☐ **Step 1: Run all tests**

Run: `pytest -q`

Expected: PASS with no changes to the legacy repositories.

- ☐ **Step 2: Compare A-share regression outputs**

Run the new microcap command and the existing `index-research/build_microcap_reconstruction.py` against the same local daily-clean snapshot. Compare coverage, selected count, daily returns, NAV, and maximum drawdown; document any intentional difference from metadata or feature joins.

- ☐ **Step 3: Run source quality checks**

Verify duplicate keys, date bounds, missingness, units, FX metadata, lagged feature behavior, and output provenance for all available markets.

- ☐ **Step 4: Document compatibility**

State that old projects remain the source of historical behavior until migration parity is confirmed, and provide commands for reproducing both old and new outputs.

- ☐ **Step 5: Commit**

```bash
git add README.md docs
git commit -m "docs: add market research runbooks and compatibility notes"
```

## Final Verification Checklist

- ☐ `pytest -q` passes in `market-research`.
- ☐ Four market adapters either produce valid panels or explicit `incomplete` results.
- ☐ No raw market data is tracked by Git.
- ☐ All rolling liquidity metrics are one trading day lagged.
- ☐ Missing observations are not silently treated as zero.
- ☐ A-share microcap regression is reproducible against `index-research`.
- ☐ Capacity output is explicitly labeled mechanical rather than investible strategy capacity.
- ☐ JPX data is read from the nira backup without modifying nira.
- ☐ Existing repositories remain clean and runnable.

</details>

<details>
<summary>2026-09-08 · Complete Project Migration</summary>

[2026-09-08-complete-project-migration.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-08-complete-project-migration.md)

# Complete Project Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (recommended) or superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move all reusable research behavior and public outputs from `index-research` and `market-liquidity-profiles` into `market-research`, while retaining the old repositories as unchanged legacy archives.

**Architecture:** Keep `market-research` as the sole canonical Python package and web entry point. Add focused modules for index snapshots, ETF/index pairing, cash-flow index analysis, legacy liquidity analyses, and compatibility regression; route all filesystem access through the existing configuration and canonical panel contracts. Preserve the old repositories and compare their deterministic functions and fixture outputs against the new implementations.

**Tech Stack:** Python 3.11+, pandas, pyarrow, DuckDB, pytest, TOML configuration, TypeScript/Vite web build, CSV/Parquet/JSON derived artifacts.

**Spec:** `docs/superpowers/specs/2026-09-07-market-research-design.md`

## Global Constraints

- Do not delete or modify source files in `index-research`, `market-liquidity-profiles`, or `nira`.
- Do not copy raw market data or credentials into Git.
- Preserve native-currency values and record FX assumptions separately.
- Preserve the one-trading-day lag for liquidity features.
- Treat missing observations as missing/quality issues, never as zero turnover.
- Label capacity as a mechanical upper-bound diagnostic, not investible strategy capacity.
- Every new behavior starts with a failing focused test and is implemented with the smallest change that passes it.
- Use `apply_patch` for source and test edits.

### Task 1: Migrate reusable microcap snapshot analytics

**Files:**
- Create: `src/market_research/microcap.py`
- Create: `tests/test_microcap.py`
- Modify: `src/market_research/cli.py`

**Interfaces:**
- `calculate_annual_returns(nav: pd.DataFrame) -> pd.DataFrame`
- `calculate_rolling_cagr(nav: pd.DataFrame, windows: tuple[int, ...] = (1, 3, 5, 10, 15)) -> pd.DataFrame`
- `calculate_rolling_drawdown(nav: pd.DataFrame, windows: tuple[int, ...] = (1, 3, 5, 10, 15)) -> pd.DataFrame`
- `write_microcap_snapshot(nav: pd.DataFrame, output_root: Path, source_label: str) -> None`

- ☐ Write failing tests using the same NAV rows and expected annual/CAGR/drawdown values as `index-research/build_microcap_snapshot.py`.
- ☐ Run `uv run pytest tests/test_microcap.py -q` and confirm failure because the module is absent.
- ☐ Implement the functions with stable date ordering, explicit empty-window behavior, and the legacy output column names.
- ☐ Add `report microcap` output for `nav.csv`, `annual_returns.csv`, `rolling_cagr.csv`, `rolling_drawdown.csv`, `summary.json`, and underwater periods through the new writer.
- ☐ Run the focused tests and the existing index tests.
- ☐ Commit with `feat: migrate microcap snapshot analytics`.

### Task 2: Migrate index, ETF pairing, and cash-flow research APIs

**Files:**
- Create: `src/market_research/index_research.py`
- Create: `tests/test_index_research.py`
- Modify: `src/market_research/cli.py`
- Modify: `configs/local.example.toml`

**Interfaces:**
- `build_index_price_snapshot(index_daily: pd.DataFrame, as_of: str | None = None) -> pd.DataFrame`
- `match_index_name(benchmark: str, index_names: list[str]) -> str | None`
- `build_etf_index_pairing(etf_basic: pd.DataFrame, index_catalog: pd.DataFrame) -> pd.DataFrame`
- `build_cashflow_snapshot(raw: pd.DataFrame, indexes: tuple[dict[str, str], ...]) -> dict[str, pd.DataFrame]`

- ☐ Write failing tests for price-return endpoint selection, longest benchmark-name matching, cash-flow windows, and explicit price-vs-total-return status.
- ☐ Run `uv run pytest tests/test_index_research.py -q` and confirm the expected missing-API failure.
- ☐ Port the pure transformations from `analyze.py`, `pair_and_rank.py`, and `analyze_cashflow.py`; keep network fetching out of the core functions.
- ☐ Add config-driven commands `report indices` and `report cashflow` that write the legacy-compatible CSV snapshot names under the configured output root.
- ☐ Run focused tests and verify deterministic output under shuffled input rows.
- ☐ Commit with `feat: migrate index and cashflow research`.

### Task 3: Migrate legacy liquidity analyses and capacity compatibility

**Files:**
- Create: `src/market_research/liquidity_profiles.py`
- Create: `tests/test_liquidity_profiles.py`
- Modify: `src/market_research/reports.py`
- Modify: `src/market_research/cli.py`

**Interfaces:**
- `build_bucket_summary(panel: pd.DataFrame, currency: str = "native") -> pd.DataFrame`
- `build_cross_market_summary(panels: dict[str, pd.DataFrame], fx_rates: dict[str, float]) -> pd.DataFrame`
- `build_instrument_diagnostics(panel: pd.DataFrame) -> pd.DataFrame`

- ☐ Write failing tests for market-cap buckets, native/USD turnover separation, lower-tail counts, and the Aili-style rank diagnostic.
- ☐ Run `uv run pytest tests/test_liquidity_profiles.py -q` and confirm failure.
- ☐ Implement the old three-market formulas on canonical panels, reusing `add_lagged_liquidity` and the existing mechanical capacity model.
- ☐ Add the outputs to `report liquidity`, including explicit `quality_status`, `currency`, `fx_method`, and mechanical-capacity labels.
- ☐ Run focused tests and all existing liquidity/capacity tests.
- ☐ Commit with `feat: migrate liquidity profile analyses`.

### Task 4: Add complete configured orchestration and public snapshot builds

**Files:**
- Modify: `src/market_research/cli.py`
- Modify: `src/market_research/reports.py`
- Create: `tests/test_migration_commands.py`
- Modify: `web/scripts/build-public-snapshot.mjs`
- Modify: `web/src/main.tsx`
- Modify: `web/src/data.test.mjs`

**Interfaces:**
- CLI commands: `report indices`, `report cashflow`, `report liquidity`, `report microcap`, `validate`.
- Public snapshot namespaces: `index/`, `liquidity/`, and `provenance/`.

- ☐ Write failing command tests that exercise all report subcommands with temporary fixtures and assert every migrated artifact exists.
- ☐ Run the focused command tests and confirm failure for the new subcommands/artifacts.
- ☐ Implement orchestration with partial-source `incomplete` results, deterministic output ordering, and no writes outside the configured output/public snapshot roots.
- ☐ Add or update web tests so each migrated research tab consumes the canonical snapshot and displays its data-quality caveat.
- ☐ Run Python tests plus `cd web && npm ci && npm test && npm run build`.
- ☐ Commit with `feat: expose complete migrated research reports`.

### Task 5: Cross-project regression, documentation, and legacy handoff

**Files:**
- Create: `tests/test_legacy_regression.py`
- Modify: `README.md`
- Modify: `docs/compatibility.md`
- Modify: `docs/data-contract.md`
- Modify: `docs/runbook-local.md`
- Modify: `index-research/README.md` is forbidden; verify it remains unchanged.
- Modify: `market-liquidity-profiles/README.md` is forbidden; verify it remains unchanged.

- ☐ Write regression tests for all deterministic old-project transformations and compare canonical columns and values, allowing only documented metadata/format differences.
- ☐ Run both old-project test suites and the new full suite; install dependencies in each repo if required without changing tracked files.
- ☐ Run configured read-only smoke tests for every available local market source.
- ☐ Document the migrated command matrix, output mapping, known intentional differences, and canonical/superseding status.
- ☐ Verify `git status --short` is clean in both legacy repositories and no raw data is tracked in the new repository.
- ☐ Run `uv run pytest -q` and `cd web && npm test && npm run build` one final time.
- ☐ Commit with `docs: finalize legacy migration handoff`.

## Final Verification Checklist

- ☐ All reusable runnable behavior from both old projects has a `market-research` API or command.
- ☐ All old public output families have canonical generated equivalents.
- ☐ Cross-project regression tests pass or document a concrete intentional difference.
- ☐ Four markets produce valid or explicitly `incomplete` results.
- ☐ Existing legacy repositories are unchanged and runnable.
- ☐ `market-research` README and compatibility docs state canonical/superseding status.
- ☐ Python and web tests/builds pass.

</details>

<details>
<summary>2026-09-08 · Historical Research Archive</summary>

[2026-09-08-historical-research-archive.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-08-historical-research-archive.md)

# Historical Research Archive Implementation Plan


**Goal:** 将网页从“未来策略探索”叙事整理为以历史研究档案、描述性证据和研究状态为核心的入口，并修正市值分位诊断的分箱偏差。

**Architecture:** 保留现有四个研究域，但新增研究生命周期标签：历史研究、研究中、待补数据。历史研究页面读取已发布的派生快照；研究边界和统计限制放在底部 fine print。Barra 分位计算使用等频排名，避免最大市值组退化为单只股票。

**Tech Stack:** Python, pandas, React, TypeScript, Vite, Node test runner, GitHub Pages.

**Spec:** `docs/superpowers/specs/2026-09-08-research-ia-cross-market-smallcap-ui-design.md`

## Global Constraints

- 原始行情和外部研究资产不复制进仓库。
- 历史结果、当前重算结果和未来研究不得混称为统计显著结论。
- 日频横截面观测不自动视为独立样本；页面使用“描述性证据”措辞。
- 所有发布快照必须保留来源、覆盖区间和研究边界。

### Task 1: 修正市值分位诊断

**Files:**
- Modify: `src/market_research/barra.py`
- Test: `tests/test_barra.py`

- ☐ Add a regression test asserting equal-size buckets for a ten-stock cross-section.
- ☐ Replace floor-based bucket assignment with capped ceiling of percentile rank times quantiles.
- ☐ Run `uv run pytest tests/test_barra.py -q`.

### Task 2: Regenerate and publish the corrected Barra snapshot

**Files:**
- Create: `web/public/data/barra/barra_summary.json`
- Create: `web/public/data/barra/barra_size_quantiles.csv`
- Create: `web/public/data/barra/barra_source_manifest.json`

- ☐ Run the Barra report against the current A-share daily-clean path and external historical result bundle.
- ☐ Verify Q10 contains a normal cross-section count rather than one observation per date.
- ☐ Publish only derived JSON/CSV outputs.

### Task 3: Reframe the web information architecture

**Files:**
- Modify: `web/src/main.tsx`
- Modify: `web/src/styles.css`
- Modify: `web/src/editorialUi.test.mjs`

- ☐ Rename the masthead to a historical research archive framing.
- ☐ Add lifecycle/status labels for historical, descriptive, in-progress, and pending-data studies.
- ☐ Keep research notes in the reading flow, but move boundary warnings into low-emphasis fine print.
- ☐ Update Barra copy to distinguish historical result-package evidence from the current reproducible window.
- ☐ Add tests for the archive labels and non-significance wording.

### Task 4: Document the archive taxonomy and verify

**Files:**
- Modify: `README.md`
- Modify: `docs/research-information-architecture.md`
- Modify: `docs/barra-migration.md`

- ☐ Document the historical/ongoing/future research taxonomy and the difference between descriptive evidence and strategy validation.
- ☐ Run `uv run pytest -q`, `npm test`, `npm run build`, and `git diff --check`.
- ☐ Commit, push, merge to `main`, and remove the worktree and branch.

</details>

<details>
<summary>2026-09-08 · Barra Factor Research Migration</summary>

[2026-09-08-migrate-barra-factor-research.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-08-migrate-barra-factor-research.md)

# Barra Factor Research Migration Implementation Plan


**Goal:** 将 quant 中现有的 A 股 Barra/风格因子研究结果接入 market-research 的统一研究入口，并提供可复用的市值因子分位与尾部单调性诊断。

**Architecture:** 新增一个轻量的 `barra` 模块，负责读取已落盘的风格因子结果、标准化元数据并生成摘要；同一模块对 canonical A-share panel 执行按日期截面分位、未来收益和单调性统计。CLI 只编排输入输出，原始行情仍留在 quant 数据资产目录。

**Tech Stack:** Python 3.11+, pandas, DuckDB optional, pytest, TOML.

**Spec:** `docs/superpowers/specs/2026-09-07-market-research-design.md`

## Global Constraints

- 不将 quant 的原始行情、机器绝对路径或凭证复制进 market-research。
- 市值排序只使用形成日可见的 `market_cap`，收益使用下一交易日及后续形成日价格。
- 排除 ST、停牌、非正市值和无有效未来价格的样本，并在输出中记录覆盖与排除口径。
- 保留 quant 历史研究产物作为来源引用，不宣称它们已经完成纯市值十分位单调性检验。
- 新 CLI 和报告输出必须有测试覆盖；先写失败测试再实现。

### Task 1: Add Barra result contract and summary reader

**Files:**
- Create: `src/market_research/barra.py`
- Create: `tests/test_barra.py`

**Interfaces:**
- Produces `load_barra_summary(path: Path) -> dict[str, object]` for a quant style report directory.
- Produces `summarize_barra_factor_file(path: Path) -> dict[str, object]` for one `factor_*_daily.csv` file.

- ☐ Write failing tests for loading the report metadata, recognizing the size factor, and rejecting missing files.
- ☐ Run `pytest tests/test_barra.py -q` and observe the expected missing-function failure.
- ☐ Implement the minimal readers with explicit source path, report date, factor names, and size-factor summary.
- ☐ Run the focused tests and then the full Python test suite.
- ☐ Commit with `feat: add barra research result contract`.

### Task 2: Add pure size-factor quantile and tail monotonicity analysis

**Files:**
- Modify: `src/market_research/barra.py`
- Modify: `tests/test_barra.py`

**Interfaces:**
- Produces `analyze_size_monotonicity(panel: pd.DataFrame, quantiles: int = 10, holding_period: int = 1) -> tuple[pd.DataFrame, dict[str, object]]`.
- The returned table contains `formation_date`, `bucket`, `bucket_label`, `mean_forward_return`, `median_forward_return`, `count`; the summary contains `monotonicity_score`, `tail_spread`, `coverage_start`, and `coverage_end`.

- ☐ Add a fixture with deliberately monotone small-to-large returns and a fixture with invalid/ST/suspended rows.
- ☐ Run the focused tests and verify they fail because the analyzer is absent.
- ☐ Implement date-aligned forward returns, ascending market-cap buckets, adjacent-sign score, and tail spreads.
- ☐ Run focused tests, including one-day and multi-day holding periods.
- ☐ Commit with `feat: add size factor tail monotonicity diagnostics`.

### Task 3: Add CLI, configuration, and report outputs

**Files:**
- Modify: `src/market_research/cli.py`
- Modify: `configs/local.example.toml`
- Modify: `tests/test_cli.py`
- Modify: `README.md`
- Modify: `docs/runbook-local.md`

**Interfaces:**
- Add `market-research report barra --config PATH`.
- The command writes `barra_summary.json`, `barra_size_quantiles.csv`, and `barra_source_manifest.json` under `output_root`.
- Config keys are `[barra] result_root`, `size_quantiles`, and `holding_period`.

- ☐ Add a CLI test asserting the new parser command and output contract.
- ☐ Run the CLI test and verify it fails before implementation.
- ☐ Implement config loading, optional result-root summary, and A-share panel analysis.
- ☐ Document the command, result-root boundary, and caveats about the legacy quant report.
- ☐ Run all Python tests and a sample CLI invocation on a small fixture.
- ☐ Commit with `feat: expose barra research report command`.

### Task 4: Verify migration provenance and finish branch

**Files:**
- Create: `docs/barra-migration.md`
- Modify: `docs/compatibility.md`

- ☐ Record the quant source directory, migrated factor list, preserved artifacts, and known gap that historical pure-size quantile curves were not previously persisted.
- ☐ Run Python tests, web tests, and build.
- ☐ Inspect git diff and verify no raw data or machine-local result files entered the repository.
- ☐ Commit documentation with `docs: record barra research migration`.
- ☐ Use `finishing-a-development-branch` to present the branch for merge, then merge main and remove the branch/worktree as previously requested.

</details>

<details>
<summary>2026-09-08 · Research Boundary Migration</summary>

[2026-09-08-research-boundary-migration.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-08-research-boundary-migration.md)

# Research Boundary Migration Implementation Plan


**Goal:** 将 18 年风格因子研究的市场证据层和 `global_six_market` ETF proxy 配置研究迁入 `market-research`，同时在 `quant-research` 与 `quant-platform` 中明确保留边界、来源和 deprecated/redirect 关系。

**Architecture:** `market-research` 成为 market evidence 的 canonical research entry point；研究输入通过统一 panel/config/artifact contract 接入，原始数据和私有缓存留在外部资产目录；`quant-research` 保留 alpha/strategy 层；`quant-platform` 提供无观点的通用计算能力。实现按仓库和责任分成可审查的 PR，不跨仓库直接复制不明来源代码。

**Tech Stack:** Python 3.11+, pandas, PyYAML/TOML（以各仓库现有依赖为准）, pytest, existing web test/build toolchain, GitHub CLI/PR workflow.

**Spec:** `docs/superpowers/specs/2026-09-08-research-boundary-migration-design.md`

## Global Constraints

- ☐ 所有实现必须在独立 worktree 中完成；不在 `main` 上直接开发。
- ☐ 避开当前 `quant-research` 和 `research-workspace/quant-research` 的未提交用户改动，不 reset、checkout 或删除它们。
- ☐ 不提交原始数据、机器绝对路径、凭证、IBKR 下载缓存或大体量结果。
- ☐ 不复制许可证/来源未确认的 `portfolio_backtester` style-factor implementation；需要时做 clean reimplementation，并在 provenance 中记录依据。
- ☐ 不改变 `global_six_market` 当前 `exploration` 和 `production_eligible=false` 门禁。
- ☐ 先写失败测试再写实现；每个阶段都运行聚焦测试，再运行完整测试。
- ☐ 迁移完成后通过 PR 合并各仓库 main，再删除 branch 和 worktree；删除前保留 PR、commit 和 compatibility notice 作为历史记录。

## Task 1: Freeze the source inventory and ownership map

**Files:**
- Create: `market-research/docs/research-boundary-migration.md`
- Create: `market-research/docs/source-inventory-2026-09.md`
- Modify: `quant-research/README.md` and relevant `research/experiments/style_factors/README` or directory notice
- Modify: `quant-platform/README.md` and relevant research artifact documentation

**Interfaces / decisions:**
- A source-to-target table listing every candidate family, source path, target path, disposition (`migrate`, `retain`, `reimplement`, `archive`), and license/provenance status.
- Explicit distinction between “18-year inclusive window” and a study about calendar year 2018.
- Explicit statement that `global_six_market` is a six-ETF proxy allocation study, not a complete six-country equity universe or vendor-validation project.

- ☐ Audit source files in `quant-research` and `research-workspace/quant-research` without touching uncommitted files.
- ☐ Classify style-factor files into market evidence, alpha/strategy, generic computation, and unrelated experiments.
- ☐ Record the six-market source files (`README.md`, `experiment.yml`, `loader.py`, `portfolio.py`, `run.py`) and external data boundary.
- ☐ Record license uncertainty and prohibit direct copying where provenance is not confirmed.
- ☐ Add redirect/ownership notices; do not delete legacy source files.
- ☐ Review the inventory for accidental raw paths or user-specific identifiers.
- ☐ Commit docs in separate branches/PRs per affected repository.

## Task 2: Create the market-research study contracts and public layout

**Files:**
- Create: `market-research/studies/style_factors_18y/README.md`
- Create: `market-research/studies/style_factors_18y/study.yml`
- Create: `market-research/studies/style_factors_18y/methodology.md`
- Create: `market-research/studies/global_six_market/README.md`
- Create: `market-research/studies/global_six_market/study.yml`
- Modify: `market-research/README.md`, `configs/local.example.toml`, and compatibility docs

**Interfaces:**
- Style study config must define `study_id`, `window_years: 18`, universe, factor families, quantiles, holding period, rebalance calendar, lag policy, and evidence status.
- Global study config must preserve markets, proxy tickers, target weights, base currency, cost assumptions, data root indirection, paper-shadow flags, and lifecycle gates.
- Both study READMEs must define input contract, output contract, limitations, reproducibility command, and canonical/legacy source locations.

- ☐ Write config schemas and reject unknown or unsafe path forms where practical.
- ☐ Remove the current global study’s Windows-only data-root assumption from the public config; use an environment/local config path while preserving the external-data boundary.
- ☐ Document ETF proxy semantics, FX attribution, local calendar timing, dividend status, cost status, 37-month diagnostic limitation, and fixed-weight rationale as an explicit open research assumption.
- ☐ Add a compatibility table mapping old commands/files to new study entry points.
- ☐ Test config parsing with fixture configs and no real data.

## Task 3: Migrate/reimplement reusable style-market evidence

**Files:**
- Create: `market-research/src/market_research/style_portfolios/definitions.py`
- Create: `market-research/src/market_research/style_portfolios/cross_section.py`
- Create: `market-research/src/market_research/style_portfolios/diagnostics.py`
- Create: `market-research/src/market_research/style_portfolios/provenance.py`
- Create/modify: `market-research/tests/test_style_portfolios.py`, `tests/test_style_factor_study.py`

**Interfaces:**
- `build_quantile_returns(panel, factor_column, quantiles, holding_period, rebalance_frequency, universe_filter) -> DataFrame`
- `summarize_market_factor_evidence(quantile_returns, factor_name, metadata) -> dict`
- `analyze_tail_monotonicity(quantile_returns, direction, tail_quantiles) -> dict`
- `load_style_factor_artifact(root) -> StyleFactorArtifact`

The panel contract must require formation date, security identifier, factor value, forward return inputs, tradability/quality flags, and provenance. Outputs must include formation date, bucket, bucket label, return statistics, count, coverage, and exclusion counts. No alpha score, strategy recommendation, IC or decay result belongs in this module.

- ☐ Add fixtures with deliberately monotone small-to-large returns, reversed factor direction, missing values, ST/suspended rows, insufficient forward prices, and ties.
- ☐ Write failing tests for date alignment, no look-ahead, quantile ordering, tail spread, adjacent-sign monotonicity, and empty/insufficient samples.
- ☐ Implement the smallest clean-room reusable computation needed by the study; do not import `quant_research` or the unclear-license backtester.
- ☐ Add provenance fields for source artifact ID/hash, code version, as-of date, factor definition, lag, universe filter, calendar, and quality status.
- ☐ Reconcile the output against existing historical Barra artifacts only as a diagnostic; do not call historical five-quantile long-short output a newly computed ten-/twenty-quantile size monotonicity result.
- ☐ Run focused tests, full Python tests, and inspect generated output for paths/credentials.

## Task 4: Migrate the global six-market study

**Files:**
- Create: `market-research/src/market_research/studies/global_six_market/__init__.py`
- Create: `config.py`, `loader.py`, `portfolio.py`, `reporting.py`, `run.py`
- Create/modify: `market-research/tests/studies/test_global_six_market.py`
- Create: `market-research/studies/global_six_market/reports/README.md`

**Interfaces:**
- `load_daily_asset(path, market) -> DataFrame`
- `load_fx_series(path, currency) -> DataFrame`
- `load_distributions(path, market, currency) -> DataFrame`
- `validate_common_history(assets, fx, minimum_months=24) -> ValidationResult`
- `compute_usd_returns(asset, fx, calendar) -> DataFrame`
- `run_experiment(config_path, output_dir) -> RunSummary`

Behavior to preserve:

- US/HK/UK/AU/CA/SG weights 35/20/15/10/10/10;
- local month-end observation and next available trading-session execution;
- non-USD conversion using daily FX;
- missing/invalid proxy, missing FX, insufficient common history, missing dividends/costs, and incomplete paper-shadow ledger remain explicit gates;
- paper-shadow only; no order submission or IBKR execution adapter changes.

- ☐ First port tests from the existing global study to synthetic fixtures, preserving validation semantics rather than file layout.
- ☐ Add tests for duplicate dates, invalid prices/volume, missing FX, gaps over the allowed threshold, calendar mismatches, and common-history minimum.
- ☐ Add tests for local-return/FX-return decomposition and USD compounding.
- ☐ Add tests proving missing distributions cannot be silently labeled total return.
- ☐ Add tests proving the run writes no order or broker side effect.
- ☐ Implement config-relative path resolution and output manifests that contain hashes/IDs but no machine-local raw paths.
- ☐ Add a differential diagnostic against the known 2026-09-04 price-return run only when external artifacts are available; otherwise use synthetic expected values and report the comparison as unavailable.
- ☐ Keep lifecycle `exploration` until dividends, cost calibration, shadow review, and longer history gates are satisfied.

## Task 5: Add CLI and report integration

**Files:**
- Modify: `market-research/src/market_research/cli.py`
- Modify: `market-research/tests/test_cli.py`
- Modify: `market-research/README.md`, `docs/runbook-local.md`, `docs/data-contract.md`

**Interfaces:**
- `market-research report style-factors --study studies/style_factors_18y/study.yml`
- `market-research report global-six-market --study studies/global_six_market/study.yml`

Expected derived outputs:

- style study: `factor_summary.json`, quantile returns, tail monotonicity summary, exclusion/coverage table, source manifest;
- global study: `total_return_summary.json`, `dividend_attribution.csv`, `competition_metrics.csv`, `rebalance_ledger.csv`, `paper_shadow_ledger.csv`, decision/status manifest.

- ☐ Add parser and command failure tests before implementation.
- ☐ Implement commands as orchestration only; calculations stay in study/library modules.
- ☐ Ensure output metadata distinguishes `verified`, `derived`, `incomplete`, `not_comparable`, and `exploration`.
- ☐ Document that historical results can be read from external artifact roots and that raw data remains outside Git.
- ☐ Run focused CLI tests and full Python suite.

## Task 6: Decide and implement the web/public presentation layer

**Files:**
- Inspect and modify only after Tasks 2–5 are stable: `market-research/web/*`, snapshot data files, page tests, and build config.

**Design:** adopt the useful principles of `a-share-zoo-garden`—clear research cards, compact status badges, strong hierarchy, readable evidence tables, and visible caveats—without copying its project-specific content or assets. The page should expose study status and derived summaries, not raw data or unsupported performance claims.

- ☐ Compare existing `market-research` web structure with `a-share-zoo-garden` and write a small mapping of reusable visual patterns.
- ☐ Add pages/cards for Style Factors 18Y and Global Six-Market Allocation only if their snapshot contracts are stable.
- ☐ Show lifecycle/evidence status, sample window, proxy/FX/dividend/cost caveats, and provenance link near every headline metric.
- ☐ Add web tests for missing/incomplete snapshot states and build the site.
- ☐ Keep visual changes in a separate PR from core calculation migration if the diff is materially large.

## Task 7: Cross-repository boundary notices and legacy redirects

**Files:**
- Modify: `quant-research/README.md`, style-factor directory notices, and any command migration docs.
- Modify: `quant-platform/README.md` and research-contract docs.
- Modify: `market-research/docs/compatibility.md` and migration docs.

- ☐ Mark migrated market-evidence paths as legacy/deprecated with canonical `market-research` locations and removal policy.
- ☐ Mark alpha/strategy paths explicitly as retained in `quant-research`.
- ☐ Mark platform APIs explicitly as retained in `quant-platform`; remove any study-specific `RESEARCH_YEARS=18` policy from platform-facing code if found.
- ☐ Do not mark a source deprecated until the replacement has passed its tests and provenance review.
- ☐ Verify all README links and commands from a clean checkout.

## Task 8: Verification, review, merge, and cleanup

**Files:**
- No new implementation files; update changelogs/PR descriptions as needed.

- ☐ Run `pytest` and project-specific lint/type checks in `market-research`, `quant-research`, and `quant-platform` as applicable.
- ☐ Run web tests and production build in `market-research`.
- ☐ Run a repository-wide secret/path scan for raw data roots, credentials, and oversized files.
- ☐ Review diffs for accidental changes to the user’s pre-existing uncommitted files.
- ☐ Request code review before merging each implementation PR.
- ☐ Merge in dependency order: contracts/study docs, core market-research implementation, boundary notices, then optional web presentation.
- ☐ Update each local main from origin after merge.
- ☐ Delete merged local/remote branches and remove their worktrees only after PR merge is confirmed.
- ☐ Verify `git worktree list`, clean mains, and canonical README links as the final handoff.

## Proposed PR sequence

1. `market-research`: study contracts, source inventory, and style evidence library.
2. `market-research`: global six-market study port and CLI/report integration.
3. `quant-research`: ownership notices and redirects; preserve alpha/strategy work.
4. `quant-platform`: ownership/contract documentation and only genuinely generic API changes.
5. `market-research`: web presentation inspired by `a-share-zoo-garden`, if snapshot contracts are ready.

Each PR gets its own feature branch/worktree. No PR will delete the legacy source until the replacement and compatibility mapping are verified.

## Expected final result

完成后，用户看到的不是“几个目录被搬走”，而是一套可解释的边界：

- `market-research` 回答市场现象和跨市场组合事实；
- `quant-research` 回答 alpha/策略是否值得采用；
- `quant-platform` 提供三者共同使用的无观点计算能力；
- 所有旧路径都有明确的 canonical location、状态和 provenance。

</details>

<details>
<summary>2026-09-18 · Quant Research Closeout</summary>

[2026-09-18-research-closeout.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-09-18-research-closeout.md)

# Quant Research Closeout Implementation Plan


**Goal:** 收口公开研究的状态、数据新鲜度、网页展示和发布验证，不把缺少外部原始数据的研究误报为已完成。

**Architecture:** 公开快照新增统一 provenance/freshness contract，网页通过共享 TypeScript 组件读取并展示；研究算法相关工作补充 Python 回归契约和可复现入口，外部数据不可用时保持 pending。发布流程先构建 Astro、再构建 MkDocs、创建 `.nojekyll`，最后执行静态验证。

**Tech Stack:** Python/pandas/pytest/ruff，Astro/React/TypeScript/Node test，MkDocs，GitHub Pages。

**Spec:** `docs/superpowers/specs/2026-09-18-research-closeout-design.md`

## Global Constraints

- 原始行情、凭证、完整股票级运行结果继续留在仓库外。
- 不在缺少外部输入时生成或发布新的收益数字。
- `generated_at` 与数据 `as_of` 必须分开表达。
- `verified`、`derived`、`incomplete`、`exploration`、`pending` 状态不得互相替代。
- 算法行为变化必须先写失败测试，再实现最小修改。

---

### Task 1: 建立公开快照 freshness contract

**Files:**
- Create: `web/src/lib/freshness.ts`
- Test: `web/src/freshness.test.mjs`
- Modify: `web/public/data/manifest.json`
- Modify: `web/src/lib/public-data.ts`

**Interfaces:**
- `type FreshnessStatus = "verified" | "derived" | "incomplete" | "exploration" | "pending"`
- `formatFreshness(meta): string`
- `snapshotFreshness(manifest, key): SnapshotFreshness | null`

- ☐ Write tests for separating generated time from coverage end, rendering missing dates as `日期待补`, and preserving per-market dates.
- ☐ Run `cd web && npm test` and verify the new tests fail because the helpers are absent.
- ☐ Implement pure freshness parsing/formatting and extend the manifest with reviewed snapshot entries for overview, microcap, turnover, liquidity, Barra, cashflow, and indices.
- ☐ Run focused freshness tests, then all web tests.
- ☐ Commit `feat: add public snapshot freshness contract`.

### Task 2: 在共享网页壳层展示 freshness

**Files:**
- Modify: `web/src/components/ResearchPage.astro`
- Modify: `web/src/components/ResearchOverview.tsx`
- Modify: `web/src/components/react/research-shared.tsx`
- Modify: `web/src/components/react/style-page.tsx`
- Modify: `web/src/components/react/liquidity-page.tsx`
- Modify: `web/src/components/react/cashflow-page.tsx`
- Modify: `web/src/components/react/microcap-page.tsx`
- Modify: `web/src/components/react/ResearchRoutes.tsx`
- Modify: `web/src/styles.css`
- Test: `web/src/freshness-ui.test.mjs`

**Interfaces:**
- `FreshnessPanel` renders generated time, as-of/coverage, source and quality state.
- `ThemeHeading` accepts optional freshness metadata without changing existing callers.

- ☐ Write source-level tests requiring the shared panel on overview and research pages, an explicit date on the indices page, and per-market dates on liquidity.
- ☐ Run the focused UI tests and verify failure.
- ☐ Implement the shared panel and wire each page to the manifest or its source snapshot; keep existing caveats visible.
- ☐ Add CSS for compact responsive freshness badges and accessible contrast.
- ☐ Run all web tests and inspect built HTML for freshness text.
- ☐ Commit `feat: show research snapshot freshness in web pages`.

### Task 3: 修复快照构建和发布校验闭环

**Files:**
- Modify: `web/scripts/build-public-snapshot.mjs`
- Modify: `web/scripts/verify-static-site.mjs`
- Modify: `.github/workflows/pages.yml`
- Modify: `web/package.json`
- Test: `web/src/static-site-verifier.test.mjs`

**Interfaces:**
- Snapshot generation writes deterministic `generated_at` and preserves source `as_of` fields.
- Static verification accepts only a site containing Astro pages, MkDocs docs, `.nojekyll`, and no private paths.

- ☐ Add tests for missing docs output, missing `.nojekyll`, and freshness metadata failures.
- ☐ Run the focused verifier tests and verify failure against the current incomplete fixture.
- ☐ Implement deterministic validation messages and a single documented build command that builds both site layers before verification.
- ☐ Add a `build:pages` script and use it in CI/local documentation.
- ☐ Run web tests, Astro build, MkDocs strict build, touch `.nojekyll`, and static verification.
- ☐ Commit `fix: close public pages build validation`.

### Task 4: 算法研究状态与回归契约收尾

**Files:**
- Modify: `docs/research-roadmap.md`
- Modify: `docs/research/factors/microcap.md`
- Modify: `docs/research/factors/low-turnover.md`
- Modify: `docs/research/factors/barra-factor-dictionary.md`
- Modify: `docs/research/experiments/turnover-microcap-followup-20260915.md`
- Modify: `scripts/analyze_microcap_history.py`
- Test: `tests/test_microcap_history_analysis.py`

**Interfaces:**
- No new headline performance result is published without external input manifest and hash.
- Research docs expose exact next command, input gate, quality status, and expected output boundary.

- ☐ Add regression tests for fail-closed input manifest checks and explicit incomplete status when point-in-time eligibility or price vintage data is absent.
- ☐ Run focused tests and verify failure.
- ☐ Implement only the validation/status layer; keep calculations unchanged unless a test proves an existing contract violation.
- ☐ Update research documents to distinguish completed audits, pending external-data reruns, and exploratory evidence.
- ☐ Run focused Python tests, full Python tests, Ruff, and `git diff --check`.
- ☐ Commit `docs: close research algorithm status gaps`.

### Task 5: 计划文档和包体积收尾

**Files:**
- Modify: `docs/superpowers/plans/2026-09-16-astro-research-site.md`
- Modify: `docs/superpowers/plans/2026-09-15-turnover-microcap-followup.md`
- Modify: `docs/superpowers/plans/2026-09-08-*.md` where implementation evidence exists
- Modify: `docs/web-bundle-baseline.md`
- Modify: `web/scripts/report-bundle-size.mjs`

- ☐ Mark only evidence-backed completed steps as complete; retain explicit unchecked external-data gates.
- ☐ Add a current bundle measurement and document the ECharts chunk warning and acceptable follow-up.
- ☐ Run docs build, web build, bundle report, and link checks.
- ☐ Commit `docs: reconcile research plans and web baseline`.

### Task 6: 全量验证与交付

- ☐ Run Python tests, Ruff, web tests, Astro build, MkDocs strict build, static verification, and E2E if Chromium is available.
- ☐ Inspect `git diff --check`, public output for local paths/secrets, and `git status`.
- ☐ Summarize remaining external-data gates and exact freshness dates.
- ☐ Commit any test-only corrections and prepare the branch for review.

</details>

<details>
<summary>2026-10-25 · Cross-repository candidate acceptance plan</summary>

[2026-10-25-crossrepo-candidates.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-25-crossrepo-candidates.md)

# Cross-repository candidate acceptance plan

Goal: Extend the existing synthetic workflow with explicit official-provider SHA candidates and retained machine evidence, without changing committed pins.

Architecture: Keep the current locked zero-skip test gate. A stdlib runner copies consumer sources/manifests into a disposable directory, uses uv dependency overrides there, and invokes the same real synthetic CLI with explicitly validated expected commits. Retain original/resolved locks, command exits, package provenance and receipts in a CI artifact.

Constraints: Official runchengxie repositories only; complete lowercase SHA; no secrets, shared data or production services; no shell interpolation of candidate inputs; no implicit promotion.

Review focus: unknown provider keys, malformed SHA, alternate source URLs, conflicting platform/contracts revisions, missing dependencies and failed command receipts.

- ☑ Add and observe failing tests for candidate validation and expected-revision handling.
- ☑ Implement the narrow candidate control surface and existing CLI expectation override.
- ☑ Extend the existing workflow with optional dispatch JSON, failure receipts and artifact upload; document use.
- ☑ Run complete Python suite with all extras, Ruff, real current/candidate chain and diff checks; request independent root diff review before merge.

</details>

<details>
<summary>2026-10-26 · Dependency PR acceptance</summary>

[2026-10-26-dependency-pr-acceptance.md](https://github.com/runchengxie/quant-market-research/blob/46d7c5fb74f6d8ac1500a4188aa22cf7a39bc990/docs/superpowers/plans/2026-10-26-dependency-pr-acceptance.md)

# Dependency PR acceptance

Goal: Automatically validate the checked-out consumer against the exact official provider combination declared by its manifest and committed lock. Formal upgrade PRs must synchronize the public default pin declarations; tests must cover both default entrypoints and the selected locked combination.

Design: A stdlib-only selection step validates five locked Git sources (official repository, full SHA, exact contracts subdirectory), coordinated platform/contracts, and all explicit manifest/override references before installation. The existing read-only pull_request workflow uses the selected mapping for synthetic tests/CLI and the disposable acceptance runner. Automatic locked mode copies the lock without re-resolution; manual candidates retain explicit isolated override resolution. No PR text, labels, privileged triggers, secrets or writes to source pins.

- ☑ Reproduce upgraded-lock selection, source/manifest disagreement and untrusted/ambiguous sources with failing tests.
- ☑ Add strict locked selection, route existing tests/CLI/runner through it, and retain no-relock receipt evidence.
- ☑ Run normal/no-formal control tests, complete all-extras suite, current and changed-pin disposable acceptance, Ruff/diff and exact-head CI.
- ☐ Independent root review, merge only after target/head checks, and task-only cleanup.

Review correction: the first implementation switched all chain tests to explicit expected maps, leaving the public default entrypoints uncovered after a manifest/lock-only bump. Root review rejected that coverage gap. The final design retains literal default pin declarations, verifies them against formal locks before installation, and keeps actual default API and CLI acceptance tests. Explicit temporary candidates remain separate.

</details>
