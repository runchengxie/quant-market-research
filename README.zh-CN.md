# Quant Market Research

[English README](README.md)

只在两处排任务。[策略探索](docs/research-closeout-status.zh-CN.md)按问题查证据，小微盘子任务沿用 SC 编号。[代码与算法](docs/execution-validation-next-stage.zh-CN.md)维护数据与执行验证顺序。旧方案和启动检查表只作复核依据。

本项目维护可复现的公开市场研究代码、方法说明和研究网页，主题包括指数与 ETF、流动性、微盘股、现金流和风格因子。原始行情和完整运行结果保存在仓库之外。

本项目属于 Quant Research 项目系列，与同系列的数据、研究框架和交付项目各自独立维护、按接口协作。私有策略和模型由 `quant-research` 管理，市场原始数据由 `quant-market-data-platform` 管理，通用回测能力由 `quant-platform` 提供。

本仓库维护独立的公开市场研究项目、可复现方法和项目级证据。[Quant Factor Observatory](https://runchengxie.com/quant-factor-observatory/) 负责因子目录组织、标准化因子专题、发布状态和符合其发布契约的审核投影。同一主题同时出现在两站时，以专题或发布 manifest 标注的权威来源为准，通过链接导览，不复制整份材料。

## 浏览研究

- [研究索引](docs/index.zh-CN.md)
- [研究网页](https://runchengxie.com/quant-market-research/)
- [研究方法与说明](https://runchengxie.com/quant-market-research/docs/)
- [低换手研究](docs/research/factors/low-turnover.zh-CN.md)
- [微盘股研究](docs/research/factors/microcap.zh-CN.md)
- [BMLL 美股流动性试验](docs/research/bmll/README.zh-CN.md)，包含复现查询与解释限制，供应商派生结果保留在私有数据目录。
- 网站由 `web/` 中的 Astro 应用构建，只有公开 Markdown allowlist 中的文档会被渲染。MkDocs 已不属于网站构建流程或运行依赖。

小盘股与微盘股的持续深入研究、文献交叉核查和跨市场研究，现由 [A Study in Small Caps](https://runchengxie.com/a-study-in-small-caps/) 维护。本站现有图表与记录保留为注明日期的历史来源；本次衔接没有重新运行研究。

## 本地运行

需要 Python 3.11 或更新版本，以及 [uv](https://docs.astral.sh/uv/)：

```bash
uv sync --locked --extra dev --extra duckdb
uv run market-research --help
```

运行报告前，先按[本地运行手册](docs/runbook-local.md)配置数据目录，并查看每份报告需要的数据。示例配置在 `configs/local.example.toml`，本机配置 `configs/local.toml` 已被 Git 忽略。

## 文档

- [文档首页](docs/index.md)：按主题查找研究和数据说明
- [本地运行手册](docs/runbook-local.md)：配置数据、运行报告和网页检查
- [浏览器验证](docs/runbook-browser.md)：独立预览服务器和布局检查，中文步骤见本地运行手册
- [兼容与职责说明](docs/compatibility.md)：查看仓库职责和迁移边界
- [快照迁移](docs/snapshot-migration.md)：查看旧版审核快照复制工具的显式输入和安全限制

## 目录说明

- `src/market_research/`：可复用的 Python 研究代码和命令行实现，包括研究计算模块。
- `scripts/`：独立维护和数据整理脚本。
- `studies/`：各项研究的配置、方法说明、复核记录和 notebook，不存放 Python 包代码。
- `web/`：独立的 Astro 网站应用，有自己的源码、脚本、测试和依赖。
- `docs/`：运行手册、数据说明和研究方法文档。

交易成本与策略容量：[专题协议](studies/ashare_execution_costs/README.zh-CN.md) · [公开专题](https://runchengxie.com/quant-market-research/research/execution-costs/)。已完成十个交易日的盘口扩展与18组受约束策略诊断，真实执行校准仍待完成。

- [商品期货与股票收益](studies/china_commodity_equity/README.zh-CN.md)：滚动配置风险、成本空间、商品ETF核对与宏观历史版本限制。
