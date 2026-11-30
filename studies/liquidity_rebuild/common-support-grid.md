# Four size–activity groups have samples in both markets on every shared date

[中文](common-support-grid.zh-CN.md)

In the observed US and SH-SZ A-share feature samples, four of nine fixed size–ADV groups were nonempty in both markets on all 1,170 shared local dates in 2020–2024. All nine appeared at least once, but that does not mean they were available continuously.

The table shows the smallest daily number of observed eligible identifiers over those dates. ADV is average traded value over the preceding 20 source-market sessions, in USD.

| Capitalization, USD | ADV, USD per session | A-share minimum | US minimum |
| --- | --- | ---: | ---: |
| 100m–1bn | 1m–10m | 703 | 645 |
| 100m–1bn | At least 10m | 542 | 79 |
| At least 1bn | 1m–10m | 41 | 53 |
| At least 1bn | At least 10m | 1,027 | 1,449 |

For example, the 100m–1bn/high-ADV US group falls to 79 identifiers on its smallest day. Its presence throughout the period does not supply 150 identifiers on every day. These are sample counts, not a test of portfolio construction or capital capacity; membership can change from day to day.

The below-100m A-share groups have empty dates in this source. Missing observations are not filled as zero ADV. Observed zero ADV remains in the lowest activity group. Boundaries are left closed and right open; the highest groups are open ended.

## Measurement and scope

US traded value is a closing-price-times-volume proxy; A-share traded value is reported by its source. The common calendar is the intersection of eligible local date labels, not a simultaneous global information set or a certified exchange calendar. Historical membership, source revisions and point-in-time availability remain uncertified. This study computes neither returns nor own-order impact.

The [reviewed public projection](../../web/public/data/liquidity/common-support-grid.json) contains 18 market groups and nine paired-support flags. It has no security records, private locators, runtime paths or daily count rows. Publication SHA-256 is `dd70de565516cff373514f5cb8d17ebbf0cdc070352716f3c685a2f4796a9290`; calculation source is `6f8a662ecf2fedcd7d1f3ec7f0d87393ff85cb99`. The canonical aggregate content hash is `febb96cad423f46c9187aef4a7deb966c9c9176a5cec74cebee3857e6b075ef5`.

The private numerical run, an independent streaming audit of 21,240 checks and a repeat under this repository's matching locked scientific dependencies agree. Different Parquet writer metadata is not claimed as byte-identical numerical data. New publication tests pin the reviewed bytes, reject private fields and reconcile counts and paired flags. The generic calculation command is `scripts/build_liquidity_support_grid.py --help`; raw inputs and runtime records remain outside Git.
