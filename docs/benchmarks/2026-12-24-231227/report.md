# Benchmark 2026-12-24 23:12:27

## Why it was run

Repeat the fixed-harness run, requested by the user before committing: the previous one started at load 30, which spoiled its command-line numbers

## What was measured

- Build: commit `4d5da8a`, source `153180b6bf56`
- Compared with: the run of 2026-12-24 22:13:57, source `153180b6bf56`
- Machine load at the start: 4.2

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **100k queries to JSON, 2M**: 0.44 → 0.32 (faster by 26%)
- **4k documents to JSON, 8M**: 0.55 → 0.46 (faster by 17%)

Nothing in the code or the harness changed since the previous run, so neither difference comes from code.

- **`100k queries to JSON, 2M` (0.44 → 0.32) and `4k documents to JSON, 8M` (0.55 → 0.46): the previous run was the outlier.** It started at load 30.4, this one at 4.2. Both ratios are close to the runs before it (0.33 and 0.49).

This run also confirms the harness fix: `queries batch` is 0.98 on `potion-base-2M`, 0.99 on `8M`, 1.07 on `32M` and 0.93 on `blink-8M-int8`, against 0.97, 1.02, 1.05 and 0.90 in the previous run. `blink-8M-int8 dense queries single` repeated its 0.78 (0.85–0.87 with the old harness), so that is not a one-off; the harness fix is the likely cause, not tested separately.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 37.4 | 10.4 | 11.2 | 0.28 | 0.29 | yes |
| One text, potion-base-8M | 43.3 | 10.6 | 10.8 | 0.24 | 0.24 | yes |
| One text, potion-base-32M | 85.5 | 17.8 | 18.9 | 0.21 | 0.21 | yes |
| One text, multilingual-128M | 1266.6 | 204.0 | 211.0 | 0.16 | 0.15 | yes |
| 100k queries to JSON, 2M | 246.8 | 79.1 | 114.9 | 0.32 | 0.44 | yes |
| 4k documents to JSON, 8M | 87.2 | 40.1 | 52.0 | 0.46 | 0.55 | yes |
| 4k code documents to JSON, code-16M-v2 | 425.9 | 123.6 | 142.2 | 0.29 | 0.32 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.8 | 5.5 | 5.6 | 0.94 | 0.95 | yes |
| potion-base-2M dense docs flat | 5.2 | 4.5 | 4.5 | 0.86 | 0.87 | yes |
| potion-base-2M dense queries batch | 6.0 | 5.9 | 5.9 | 0.98 | 0.97 | yes |
| potion-base-2M dense docs batch | 5.4 | 4.7 | 4.8 | 0.88 | 0.91 | yes |
| potion-base-2M dense queries single | 5.9 | 5.2 | 5.3 | 0.87 | 0.87 | yes |
| potion-base-2M dense docs single | 7.0 | 6.0 | 6.1 | 0.86 | 0.87 | yes |
| potion-base-8M dense queries flat | 11.0 | 10.2 | 10.2 | 0.93 | 0.92 | yes |
| potion-base-8M dense docs flat | 8.7 | 8.2 | 8.5 | 0.95 | 0.97 | yes |
| potion-base-8M dense queries batch | 13.8 | 13.7 | 14.5 | 0.99 | 1.02 | yes |
| potion-base-8M dense docs batch | 9.1 | 8.6 | 9.1 | 0.95 | 0.96 | yes |
| potion-base-8M dense queries single | 11.1 | 10.2 | 10.9 | 0.92 | 0.90 | yes |
| potion-base-8M dense docs single | 11.4 | 11.1 | 12.0 | 0.97 | 0.96 | yes |
| potion-base-32M dense queries flat | 16.9 | 15.8 | 16.6 | 0.93 | 0.94 | yes |
| potion-base-32M dense docs flat | 13.2 | 13.5 | 13.6 | 1.02 | 1.00 | yes |
| potion-base-32M dense queries batch | 21.6 | 23.0 | 23.5 | 1.07 | 1.05 | yes |
| potion-base-32M dense docs batch | 15.4 | 14.1 | 14.2 | 0.92 | 0.97 | yes |
| potion-base-32M dense queries single | 16.5 | 16.1 | 16.9 | 0.97 | 0.96 | yes |
| potion-base-32M dense docs single | 17.6 | 19.2 | 21.7 | 1.09 | 1.12 | yes |
| blink-8M-int8 dense queries flat | 9.5 | 7.7 | 7.7 | 0.80 | 0.80 | yes |
| blink-8M-int8 dense docs flat | 6.9 | 5.1 | 5.1 | 0.75 | 0.74 | yes |
| blink-8M-int8 dense queries batch | 12.7 | 11.7 | 12.0 | 0.93 | 0.90 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.3 | 5.3 | 0.77 | 0.74 | yes |
| blink-8M-int8 dense queries single | 10.2 | 8.0 | 8.4 | 0.78 | 0.78 | yes |
| blink-8M-int8 dense docs single | 9.7 | 6.9 | 7.1 | 0.71 | 0.72 | yes |
| potion-code-16M-v2 dense queries flat | 330.3 | 60.0 | 60.0 | 0.18 | 0.17 | yes |
| potion-code-16M-v2 dense docs flat | 285.7 | 54.6 | 53.7 | 0.19 | 0.18 | yes |
| potion-code-16M-v2 dense queries batch | 328.6 | 66.2 | 66.9 | 0.20 | 0.20 | yes |
| potion-code-16M-v2 dense docs batch | 285.5 | 55.3 | 56.8 | 0.19 | 0.19 | yes |
| potion-code-16M-v2 dense queries single | 311.9 | 66.0 | 68.4 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs single | 371.1 | 73.9 | 76.8 | 0.20 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 369.6 | 170.2 | 174.7 | 0.46 | 0.45 | yes |
| potion-multilingual-128M dense docs flat | 141.5 | 66.1 | 67.5 | 0.47 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 368.1 | 174.6 | 182.8 | 0.47 | 0.49 | yes |
| potion-multilingual-128M dense docs batch | 142.8 | 66.6 | 70.0 | 0.47 | 0.46 | yes |
| potion-multilingual-128M dense queries single | 390.5 | 200.8 | 224.5 | 0.51 | 0.52 | yes |
| potion-multilingual-128M dense docs single | 174.2 | 93.6 | 102.8 | 0.54 | 0.56 | yes |
| shimmer query queries batch | 8.0 | 5.2 | 5.3 | 0.65 | 0.64 | no |
| shimmer query docs batch | 7.5 | 5.8 | 5.9 | 0.77 | 0.80 | no |
| shimmer query queries single | 18.0 | 5.5 | 5.6 | 0.31 | 0.30 | no |
| shimmer query docs single | 11.4 | 7.6 | 7.7 | 0.67 | 0.66 | no |
| shimmer document queries batch | 15.4 | 12.0 | 12.6 | 0.78 | 0.82 | no |
| shimmer document docs batch | 11.6 | 11.6 | 11.7 | 1.00 | 1.01 | no |
| shimmer document queries single | 57.3 | 13.4 | 14.0 | 0.23 | 0.24 | no |
| shimmer document docs single | 19.4 | 16.2 | 16.6 | 0.83 | 0.85 | no |
