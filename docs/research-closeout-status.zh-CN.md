# 研究收口状态

[English page](research-closeout-status.md)

## 策略探索待办

低换手与小微盘沿用下方登记表，状态只在登记表中更新。其他方向按以下条件重启，旧协议保留原始设计。

- 风格归因先比较四项质量子因子与 ROE、ROA 口径，同时报告覆盖率和组合暴露变化。
- 板块与 ETF 先核对共同覆盖期，再检验费用与跟踪误差。代表性配对无法说明全市场表现。

## 小微盘研究还缺哪些证据？

[11 月 29 日复核的任务清单](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.zh-CN.md)记录了 30 项交付。6 项完成限定范围内的工作，16 项部分完成，8 项等待证据。进度以清单为准。

| 问题 | 目前能判断什么 | 复核入口 |
| --- | --- | --- |
| 120 个交易日的结果能引用哪个？ | 7.60%、4.22% 和 6.26% 还没有对齐。找回文件也不足以还原原始运行。 | [SC-002](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.zh-CN.md#sc-002) 核对输入、生成代码和样本筛选规则。 |
| 三组目标名单能比较净收益吗？ | 名单已生成。历史成员、公司行动、缺价退市处理和现金账本仍未全部核实。 | [SC-009](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.zh-CN.md#sc-009) 列出四项前置检查。 |
| 前瞻验证已经开始了吗？ | 协议仍是草案，12 期和 24 期两个版本尚未统一。历史数据不能补作前瞻样本。 | [SC-027](https://github.com/runchengxie/quant-market-research/blob/main/studies/smallcap_investability/README.zh-CN.md#sc-027) 记录冻结条件。 |

## 2026 年 9 月 18 日复核记录

状态词的意思 `exploration` 表示仍在探索，结论可能随新检查改变。`incomplete` 表示关键数据或核验还缺失。`derived` 表示这是从其他数据加工出的结果，并不自动等于已独立验证。表格中的 PIT 是点时数据，即研究当时已经能够获得的信息。ADV 是一段时间内的平均成交额，用于粗略衡量交易容量。

| 主题 | 当时状态 | 本轮处理 | 仍需外部数据或人工核验 |
| --- | --- | --- | --- |
| 低换手 | `exploration` | 固定研究窗口、来源和下一步验证边界。网页标明探索性 | 点时截面暴露、独立前瞻月份、ADV/涨跌停成本和容量 |
| 微盘重建 | `incomplete` | 保留跨数据源边界和缺价风险说明。网页标明不完整 | 逐股复核复权因子、退市、停牌、成员资格、公司行动 |
| 市场风格 | `derived` | 明确历史合成序列和 市场风格研究边界。网页标明来源和样本范围 | PIT 财务版本、Quality 重算、ROE/ROA 敏感性、样本外检验 |
| 指数与 ETF | `derived` | 增加实际快照日期和价格回报/ETF 口径提示 | 扩大代表性覆盖、费用/跟踪误差和更新频率审计 |
| 跨市场流动性 | `incomplete` | 保留逐市场 as-of 和待刷新状态 | 香港、美国、日本本地刷新。共同覆盖区间和可比性复核 |

## 数据新鲜度规则

- `generated_at` 是派生快照生成时间，不代表行情截至时间。
- `as_of` 或 `coverage_end` 是数据实际可用的最后日期。没有日期时显示日期待补。
- 跨市场数据必须逐市场显示日期，不能用一个最新覆盖所有市场。
- 探索性和不完整结果可以展示，但不得使用已验证可交易或最新作为替代描述。

## 可复现入口

微盘历史重建仍需仓库外数据根目录和运行输出目录

```bash
uv run --locked --extra duckdb python scripts/analyze_microcap_history.py \
  --data-root /path/to/quant-market-data-platform \
  --output /path/to/research-outputs/microcap-history
```

低换手后续分析必须先冻结输入快照、代码版本、形成日名单、权重和评价指标，再写入仓库外结果目录。当前公开网页只发布审核后的汇总。

## 网页发布

在 `web/` 目录执行 `npm run build:pages`，它构建 Astro、创建 `.nojekyll`，最后运行静态路由和公开边界校验。公开说明也由 Astro 从审核过的 Markdown 清单生成。该命令不会刷新仓库外行情，也不会自动把 pending 数据变成 published。
