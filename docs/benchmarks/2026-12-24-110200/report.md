# Benchmark 2026-12-24 11:02:00

## Why it was run

Record the build that came before the batch encoder, so that later builds have something to compare with. The timings were taken by the benchmark scripts used before `tools/bench/run.py` and imported from their logs.

## What was measured

- Build: commit `f2295ff` plus uncommitted changes, source `0c602c50ee84`
- Compared with: Rust only, as no earlier run is saved
- Machine load at the start: 12.2

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

No earlier run is saved, so there is nothing to compare line by line. This build came after a round of speed work, and these parts of it matter for the results below:

- **English tokenizer:** ASCII text takes a single pass with a hash table (`word_piece.blood`).
- **Multilingual tokenizer:** it walks a trie instead of doing binary searches.
- **Vector summing:** it uses wider SIMD blocks, including for int8 models.
- **Sparse queries:** token weights are computed once, at load.

Where Blood is still slower than Rust, it is mostly in batches of short English queries (1.30–1.50) and in shimmer documents. There are no `flat` results because this build had no `encode_batch`.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.6 | 15.1 | – | 0.41 | – | yes |
| One text, potion-base-8M | 42.7 | 18.4 | – | 0.43 | – | yes |
| One text, potion-base-32M | 83.7 | 44.5 | – | 0.53 | – | yes |
| One text, multilingual-128M | 1394.7 | 404.3 | – | 0.29 | – | yes |
| 100k queries to JSON, 2M | 254.1 | 113.9 | – | 0.45 | – | yes |
| 4k documents to JSON, 8M | 90.0 | 53.2 | – | 0.59 | – | yes |
| 4k code documents to JSON, code-16M-v2 | 433.8 | 110.3 | – | 0.25 | – | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries single | 6.2 | 6.2 | – | 1.00 | – | yes |
| potion-base-2M dense docs single | 7.1 | 6.2 | – | 0.87 | – | yes |
| potion-base-8M dense queries single | 12.0 | 12.3 | – | 1.03 | – | yes |
| potion-base-8M dense docs single | 12.0 | 11.7 | – | 0.97 | – | yes |
| potion-base-32M dense queries single | 17.0 | 18.4 | – | 1.08 | – | yes |
| potion-base-32M dense docs single | 18.3 | 19.9 | – | 1.09 | – | yes |
| blink-8M-int8 dense queries single | 10.7 | 9.9 | – | 0.93 | – | yes |
| blink-8M-int8 dense docs single | 9.9 | 7.1 | – | 0.72 | – | yes |
| shimmer query queries single | 18.3 | 6.9 | – | 0.38 | – | no |
| shimmer query docs single | 11.6 | 10.8 | – | 0.93 | – | no |
| shimmer document queries single | 58.2 | 23.8 | – | 0.41 | – | no |
| shimmer document docs single | 19.6 | 24.4 | – | 1.24 | – | no |
| potion-code-16M-v2 dense queries single | 316.0 | 71.6 | – | 0.23 | – | yes |
| potion-code-16M-v2 dense docs single | 373.2 | 77.2 | – | 0.21 | – | yes |
| potion-multilingual-128M dense queries single | 423.5 | 226.1 | – | 0.53 | – | yes |
| potion-multilingual-128M dense docs single | 180.7 | 100.4 | – | 0.56 | – | yes |
| potion-base-2M dense queries batch | 6.2 | 9.3 | – | 1.50 | – | yes |
| potion-base-2M dense docs batch | 5.5 | 4.7 | – | 0.85 | – | yes |
| potion-base-8M dense queries batch | 14.5 | 19.6 | – | 1.35 | – | yes |
| potion-base-8M dense docs batch | 9.5 | 8.9 | – | 0.94 | – | yes |
| potion-base-32M dense queries batch | 22.6 | 30.3 | – | 1.34 | – | yes |
| potion-base-32M dense docs batch | 15.4 | 14.4 | – | 0.94 | – | yes |
| blink-8M-int8 dense queries batch | 13.8 | 17.9 | – | 1.30 | – | yes |
| blink-8M-int8 dense docs batch | 7.3 | 5.3 | – | 0.73 | – | yes |
| shimmer query queries batch | 9.1 | 8.1 | – | 0.89 | – | no |
| shimmer query docs batch | 7.7 | 7.8 | – | 1.01 | – | no |
| shimmer document queries batch | 16.3 | 22.8 | – | 1.40 | – | no |
| shimmer document docs batch | 12.1 | 17.4 | – | 1.44 | – | no |
| potion-code-16M-v2 dense queries batch | 358.4 | 71.1 | – | 0.20 | – | yes |
| potion-code-16M-v2 dense docs batch | 306.7 | 57.2 | – | 0.19 | – | yes |
| potion-multilingual-128M dense queries batch | 385.0 | 188.1 | – | 0.49 | – | yes |
| potion-multilingual-128M dense docs batch | 149.1 | 73.8 | – | 0.49 | – | yes |
