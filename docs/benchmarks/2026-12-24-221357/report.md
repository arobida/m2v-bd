# Benchmark 2026-12-24 22:13:57

## Why it was run

Measure with the fixed Blood harness, which now frees each result before timing the next run as the Rust harness does; the encoder is unchanged

## What was measured

- Build: commit `4d5da8a`, source `153180b6bf56`
- Compared with: the run of 2026-12-24 21:53:23, source `153180b6bf56`
- Machine load at the start: 30.4

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **100k queries to JSON, 2M**: 0.33 → 0.44 (slower by 34%)
- **potion-base-2M dense queries batch**: 1.39 → 0.97 (faster by 30%)
- **potion-base-8M dense queries batch**: 1.39 → 1.02 (faster by 27%)
- **potion-code-16M-v2 dense queries batch**: 0.16 → 0.20 (slower by 23%)
- **potion-base-32M dense queries batch**: 1.32 → 1.05 (faster by 21%)
- **blink-8M-int8 dense queries batch**: 1.12 → 0.90 (faster by 20%)
- **potion-multilingual-128M dense docs batch**: 0.39 → 0.46 (slower by 18%)
- **4k documents to JSON, 8M**: 0.49 → 0.55 (slower by 13%)
- **potion-code-16M-v2 dense docs single**: 0.23 → 0.21 (faster by 10%)
- **blink-8M-int8 dense queries single**: 0.87 → 0.78 (faster by 10%)

Only the Blood benchmark harness changed; the package source is the same (`153180b6bf56`). `harness.blood.txt` used to keep each run's result alive while timing the next one. It now frees it first, as `harness.rs` always did. **None of the differences is a faster or slower encoder**, and Blood encoding times are not directly comparable with earlier runs.

- **`queries batch` on `potion-base-2M` (1.39 → 0.97), `8M` (1.39 → 1.02), `32M` (1.32 → 1.05) and `blink-8M-int8` (1.12 → 0.90): caused by the harness fix.** This mode returns 100,000 separate vectors, so it suffered most from the old result staying in memory. A separate experiment that changed only this gave the same improvement on all four models.
- **`100k queries to JSON, 2M` (0.33 → 0.44) and `4k documents to JSON, 8M` (0.49 → 0.55): noise from a busy machine.** The command-line tool does not use the harness and its source is unchanged. The load at the start was 30.4 against 5.8, and Rust slowed on these tasks too (7% and 9%). Do not use this run's command-line numbers as a reference.
- **`potion-code-16M-v2 dense queries batch` (0.16 → 0.20) and `potion-multilingual-128M dense docs batch` (0.39 → 0.46): noise in the previous run.** Rust was unusually slow there; both ratios are back to their earlier values.
- **`potion-code-16M-v2 dense docs single` (0.23 → 0.21): back to its earlier value.** Blood's previous time (86.8 ms) was the outlier; it was 77–78 ms in the three runs before.
- **`blink-8M-int8 dense queries single` (0.87 → 0.78): cause not established.** Blood fell 5% (8.81 → 8.40 ms), possibly from the harness fix, and Rust rose 6%.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 39.1 | 11.2 | 10.0 | 0.29 | 0.28 | yes |
| One text, potion-base-8M | 45.5 | 10.8 | 9.9 | 0.24 | 0.24 | yes |
| One text, potion-base-32M | 89.6 | 18.9 | 16.7 | 0.21 | 0.21 | yes |
| One text, multilingual-128M | 1409.4 | 211.0 | 197.6 | 0.15 | 0.16 | yes |
| 100k queries to JSON, 2M | 263.6 | 114.9 | 80.3 | 0.44 | 0.33 | yes |
| 4k documents to JSON, 8M | 93.9 | 52.0 | 42.2 | 0.55 | 0.49 | yes |
| 4k code documents to JSON, code-16M-v2 | 448.8 | 142.2 | 123.1 | 0.32 | 0.30 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.9 | 5.6 | 5.4 | 0.95 | 0.91 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.87 | 0.88 | yes |
| potion-base-2M dense queries batch | 6.1 | 5.9 | 8.2 | 0.97 | 1.39 | yes |
| potion-base-2M dense docs batch | 5.3 | 4.8 | 4.6 | 0.91 | 0.88 | yes |
| potion-base-2M dense queries single | 6.1 | 5.3 | 5.4 | 0.87 | 0.89 | yes |
| potion-base-2M dense docs single | 7.0 | 6.1 | 6.0 | 0.87 | 0.86 | yes |
| potion-base-8M dense queries flat | 11.1 | 10.2 | 10.2 | 0.92 | 0.93 | yes |
| potion-base-8M dense docs flat | 8.8 | 8.5 | 8.4 | 0.97 | 0.97 | yes |
| potion-base-8M dense queries batch | 14.3 | 14.5 | 19.1 | 1.02 | 1.39 | yes |
| potion-base-8M dense docs batch | 9.4 | 9.1 | 8.7 | 0.96 | 0.94 | yes |
| potion-base-8M dense queries single | 12.2 | 10.9 | 11.1 | 0.90 | 0.99 | yes |
| potion-base-8M dense docs single | 12.5 | 12.0 | 11.2 | 0.96 | 0.98 | yes |
| potion-base-32M dense queries flat | 17.6 | 16.6 | 16.1 | 0.94 | 0.95 | yes |
| potion-base-32M dense docs flat | 13.7 | 13.6 | 13.5 | 1.00 | 1.01 | yes |
| potion-base-32M dense queries batch | 22.4 | 23.5 | 28.2 | 1.05 | 1.32 | yes |
| potion-base-32M dense docs batch | 14.7 | 14.2 | 13.8 | 0.97 | 0.97 | yes |
| potion-base-32M dense queries single | 17.5 | 16.9 | 17.1 | 0.96 | 1.04 | yes |
| potion-base-32M dense docs single | 19.4 | 21.7 | 19.1 | 1.12 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 9.7 | 7.7 | 7.8 | 0.80 | 0.82 | yes |
| blink-8M-int8 dense docs flat | 6.9 | 5.1 | 5.0 | 0.74 | 0.73 | yes |
| blink-8M-int8 dense queries batch | 13.4 | 12.0 | 14.2 | 0.90 | 1.12 | yes |
| blink-8M-int8 dense docs batch | 7.2 | 5.3 | 5.3 | 0.74 | 0.77 | yes |
| blink-8M-int8 dense queries single | 10.8 | 8.4 | 8.8 | 0.78 | 0.87 | yes |
| blink-8M-int8 dense docs single | 9.8 | 7.1 | 7.0 | 0.72 | 0.71 | yes |
| potion-code-16M-v2 dense queries flat | 347.2 | 60.0 | 61.5 | 0.17 | 0.18 | yes |
| potion-code-16M-v2 dense docs flat | 294.3 | 53.7 | 55.9 | 0.18 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 337.7 | 66.9 | 72.7 | 0.20 | 0.16 | yes |
| potion-code-16M-v2 dense docs batch | 297.5 | 56.8 | 58.9 | 0.19 | 0.18 | yes |
| potion-code-16M-v2 dense queries single | 321.4 | 68.4 | 76.8 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs single | 374.7 | 76.8 | 86.8 | 0.21 | 0.23 | yes |
| potion-multilingual-128M dense queries flat | 388.9 | 174.7 | 168.9 | 0.45 | 0.46 | yes |
| potion-multilingual-128M dense docs flat | 146.8 | 67.5 | 65.2 | 0.46 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 371.8 | 182.8 | 172.8 | 0.49 | 0.48 | yes |
| potion-multilingual-128M dense docs batch | 152.0 | 70.0 | 66.5 | 0.46 | 0.39 | yes |
| potion-multilingual-128M dense queries single | 434.9 | 224.5 | 198.7 | 0.52 | 0.52 | yes |
| potion-multilingual-128M dense docs single | 183.0 | 102.8 | 94.0 | 0.56 | 0.54 | yes |
| shimmer query queries batch | 8.3 | 5.3 | 5.5 | 0.64 | 0.63 | no |
| shimmer query docs batch | 7.4 | 5.9 | 6.2 | 0.80 | 0.81 | no |
| shimmer query queries single | 18.6 | 5.6 | 5.6 | 0.30 | 0.31 | no |
| shimmer query docs single | 11.7 | 7.7 | 7.7 | 0.66 | 0.67 | no |
| shimmer document queries batch | 15.5 | 12.6 | 13.0 | 0.82 | 0.88 | no |
| shimmer document docs batch | 11.6 | 11.7 | 11.7 | 1.01 | 1.02 | no |
| shimmer document queries single | 58.9 | 14.0 | 13.6 | 0.24 | 0.24 | no |
| shimmer document docs single | 19.6 | 16.6 | 16.2 | 0.85 | 0.84 | no |
