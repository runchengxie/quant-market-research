# Quant Market Research

[中文 README](README.zh-CN.md)

Maintain two queues. Use [strategy research](docs/research-closeout-status.md) for questions and existing SC identifiers for small-cap work. Use [engineering and algorithms](docs/execution-validation-next-stage.md) for data and execution checks. Past protocols and launch criteria are reference material.

Reproducible public market research methods, reviewed derived results, and a research website covering indices and ETFs, liquidity, microcaps, cash flow, and style factors. Raw market data and complete run outputs remain outside the repository.

Private strategies and models are maintained by `quant-research`. Market data is owned by `quant-market-data-platform`. Shared backtesting and execution simulation come from `quant-platform`.

This repository owns independent public market research projects, their reproducible methods, and project-specific evidence. The [Quant Factor Observatory](https://runchengxie.com/quant-factor-observatory/) owns factor catalog organization, standardized factor studies, publication status, and reviewed projections under its publication contract. When a topic appears in both places, each site links to the authoritative source recorded in the study or publication manifest instead of copying the full material.

## Browse the research

- [Research index](docs/index.md)
- [Research website](https://runchengxie.com/quant-market-research/)
- [Methods and research documentation](https://runchengxie.com/quant-market-research/docs/)
- [Low-turnover research](docs/research/factors/low-turnover.md)
- [Microcap research](docs/research/factors/microcap.md)
- [BMLL US liquidity pilot](docs/research/bmll/README.md): reproducible queries and limitations; provider-derived results remain private.

Ongoing in-depth small- and micro-cap investigations, literature cross-checks, and cross-market research are maintained in [A Study in Small Caps](https://runchengxie.com/a-study-in-small-caps/). Existing figures and records here remain dated historical sources; this handoff does not rerun them.

## Local development

Requirements: Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --locked --extra dev --extra duckdb
uv run market-research --help
```

Before running a report, follow the [local runbook](docs/runbook-local.en.md), configure the data directories, and check each report's data requirements. Use `configs/local.example.toml` as the configuration template. The local `configs/local.toml` file is ignored by Git.

## Documentation and layout

- [Documentation index](docs/index.md): research and data topics.
- The public Markdown allowlist is rendered directly by Astro. MkDocs is no longer part of the site build or runtime dependencies.
- [Local runbook](docs/runbook-local.en.md): data setup, reports, and website checks.
- [Frozen reproduction baselines](docs/validation/frozen-research-baselines.md): retained snapshots and owner retirement conditions.
- [Synthetic DATA → research → runtime → report check](docs/validation/crossrepo-smoke.md): pinned integration command and evidence boundaries.
- [Browser verification](docs/runbook-browser.md): isolated preview servers and layout checks.
- [Compatibility and ownership](docs/compatibility.md): repository responsibilities and migration boundaries.
- [Snapshot migration](docs/snapshot-migration.md): explicit inputs and safeguards for the legacy reviewed snapshot copier.

```text
src/market_research/  reusable Python research code and CLI implementation
scripts/              maintenance and data-preparation scripts
studies/              study configuration, methods, review records, and notebooks
web/                  Astro website with its own source, tests, and dependencies
docs/                 runbooks, data documentation, and research methods
```

Trading costs and capacity: [study protocol](studies/ashare_execution_costs/README.md) · [public topic](https://runchengxie.com/quant-market-research/research/execution-costs/). Ten selected L2 dates and eighteen constrained strategy sensitivities are complete; actual execution calibration remains pending.

- [Commodity futures and equities](studies/china_commodity_equity/README.md): rolling allocation risks, cost budgets, sector ETF checks and macro-vintage limits.
