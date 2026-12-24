# Benchmark 2026-12-24 21:53:23

## Why it was run

Check that skipping the 64-id stack attempt for texts over 300 bytes recovers the document encoding slowdown without hurting queries

## What was measured

- Build: commit `cd8370e` plus uncommitted changes, source `153180b6bf56`
- Compared with: the run of 2026-12-24 21:37:49, source `9004edbef353`
- Machine load at the start: 5.8

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **potion-code-16M-v2 dense queries batch**: 0.20 → 0.16 (faster by 20%)
- **potion-multilingual-128M dense docs batch**: 0.46 → 0.39 (faster by 15%)
- **potion-base-2M dense queries batch**: 1.22 → 1.39 (slower by 14%)
- **potion-base-2M dense docs batch**: 1.01 → 0.88 (faster by 13%)
- **blink-8M-int8 dense docs batch**: 0.86 → 0.77 (faster by 11%)
- **potion-code-16M-v2 dense docs batch**: 0.20 → 0.18 (faster by 10%)
- **potion-base-2M dense docs single**: 0.95 → 0.86 (faster by 10%)

The only source change is in `StaticModel.encode`: texts over 300 bytes skip the 64-id stack buffer. Every English and code document is longer than that, and so are about 90% of the multilingual ones; no English or multilingual query is, and only 17 code queries are.

- **`potion-base-2M` `docs single` (0.95 → 0.86) and `docs batch` (1.01 → 0.88), `blink-8M-int8 dense docs batch` (0.86 → 0.77): caused by the change.** Documents are no longer tokenized twice. Blood's times fell (6.62 → 5.97, 5.23 → 4.60 and 5.80 → 5.26 ms) while Rust's moved by less than 2%. `potion-base-2M` is back at its 21:22 times, before the stack buffer (5.93 and 4.66 ms). `docs single` agrees with the paired profile of the same change (10% saved).
- **`potion-code-16M-v2` `queries batch` (0.20 → 0.16) and `docs batch` (0.20 → 0.18), `potion-multilingual-128M dense docs batch` (0.46 → 0.39): noise.** Rust slowed by 36%, 15% and 21% with unchanged code, and Blood did not get faster in any of them.
- **`potion-base-2M dense queries batch` (1.22 → 1.39): cause not established.** Blood went from 7.23 to 8.22 ms with Rust flat. These queries still take the stack path, and the change adds them one length comparison; `queries single`, which runs the same `encode`, rose only 3% (5.19 → 5.36 ms). The task uses all threads and the load at the start was 5.8 against 2.3, so scheduling is the likely cause, but this run does not prove it.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.3 | 10.0 | 9.9 | 0.28 | 0.28 | yes |
| One text, potion-base-8M | 41.6 | 9.9 | 9.8 | 0.24 | 0.24 | yes |
| One text, potion-base-32M | 80.7 | 16.7 | 16.5 | 0.21 | 0.21 | yes |
| One text, multilingual-128M | 1229.4 | 197.6 | 199.0 | 0.16 | 0.16 | yes |
| 100k queries to JSON, 2M | 246.4 | 80.3 | 80.0 | 0.33 | 0.33 | yes |
| 4k documents to JSON, 8M | 86.2 | 42.2 | 41.9 | 0.49 | 0.49 | yes |
| 4k code documents to JSON, code-16M-v2 | 416.5 | 123.1 | 119.7 | 0.30 | 0.29 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.9 | 5.4 | 5.4 | 0.91 | 0.94 | yes |
| potion-base-2M dense docs flat | 5.2 | 4.5 | 4.4 | 0.88 | 0.87 | yes |
| potion-base-2M dense queries batch | 5.9 | 8.2 | 7.2 | 1.39 | 1.22 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.6 | 5.2 | 0.88 | 1.01 | yes |
| potion-base-2M dense queries single | 6.0 | 5.4 | 5.2 | 0.89 | 0.88 | yes |
| potion-base-2M dense docs single | 7.0 | 6.0 | 6.6 | 0.86 | 0.95 | yes |
| potion-base-8M dense queries flat | 11.0 | 10.2 | 10.2 | 0.93 | 0.93 | yes |
| potion-base-8M dense docs flat | 8.7 | 8.4 | 8.4 | 0.97 | 0.97 | yes |
| potion-base-8M dense queries batch | 13.7 | 19.1 | 18.6 | 1.39 | 1.36 | yes |
| potion-base-8M dense docs batch | 9.2 | 8.7 | 9.2 | 0.94 | 1.01 | yes |
| potion-base-8M dense queries single | 11.2 | 11.1 | 10.9 | 0.99 | 0.99 | yes |
| potion-base-8M dense docs single | 11.5 | 11.2 | 11.8 | 0.98 | 1.04 | yes |
| potion-base-32M dense queries flat | 17.0 | 16.1 | 16.1 | 0.95 | 0.95 | yes |
| potion-base-32M dense docs flat | 13.4 | 13.5 | 13.4 | 1.01 | 1.02 | yes |
| potion-base-32M dense queries batch | 21.3 | 28.2 | 27.8 | 1.32 | 1.32 | yes |
| potion-base-32M dense docs batch | 14.2 | 13.8 | 14.4 | 0.97 | 1.03 | yes |
| potion-base-32M dense queries single | 16.4 | 17.1 | 16.7 | 1.04 | 1.04 | yes |
| potion-base-32M dense docs single | 17.5 | 19.1 | 19.5 | 1.09 | 1.14 | yes |
| blink-8M-int8 dense queries flat | 9.4 | 7.8 | 7.7 | 0.82 | 0.82 | yes |
| blink-8M-int8 dense docs flat | 6.8 | 5.0 | 5.0 | 0.73 | 0.74 | yes |
| blink-8M-int8 dense queries batch | 12.7 | 14.2 | 11.7 | 1.12 | 1.16 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.3 | 5.8 | 0.77 | 0.86 | yes |
| blink-8M-int8 dense queries single | 10.2 | 8.8 | 8.6 | 0.87 | 0.85 | yes |
| blink-8M-int8 dense docs single | 9.8 | 7.0 | 7.6 | 0.71 | 0.79 | yes |
| potion-code-16M-v2 dense queries flat | 338.1 | 61.5 | 62.2 | 0.18 | 0.19 | yes |
| potion-code-16M-v2 dense docs flat | 289.4 | 55.9 | 54.9 | 0.19 | 0.20 | yes |
| potion-code-16M-v2 dense queries batch | 450.9 | 72.7 | 66.4 | 0.16 | 0.20 | yes |
| potion-code-16M-v2 dense docs batch | 328.7 | 58.9 | 57.2 | 0.18 | 0.20 | yes |
| potion-code-16M-v2 dense queries single | 373.3 | 76.8 | 70.5 | 0.21 | 0.22 | yes |
| potion-code-16M-v2 dense docs single | 379.4 | 86.8 | 77.0 | 0.23 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 368.2 | 168.9 | 168.3 | 0.46 | 0.45 | yes |
| potion-multilingual-128M dense docs flat | 141.4 | 65.2 | 65.1 | 0.46 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 362.1 | 172.8 | 174.2 | 0.48 | 0.48 | yes |
| potion-multilingual-128M dense docs batch | 170.9 | 66.5 | 64.8 | 0.39 | 0.46 | yes |
| potion-multilingual-128M dense queries single | 381.9 | 198.7 | 197.3 | 0.52 | 0.52 | yes |
| potion-multilingual-128M dense docs single | 173.8 | 94.0 | 91.6 | 0.54 | 0.55 | yes |
| shimmer query queries batch | 8.7 | 5.5 | 5.4 | 0.63 | 0.66 | no |
| shimmer query docs batch | 7.7 | 6.2 | 6.1 | 0.81 | 0.84 | no |
| shimmer query queries single | 18.1 | 5.6 | 5.5 | 0.31 | 0.30 | no |
| shimmer query docs single | 11.6 | 7.7 | 7.6 | 0.67 | 0.66 | no |
| shimmer document queries batch | 14.8 | 13.0 | 12.8 | 0.88 | 0.89 | no |
| shimmer document docs batch | 11.5 | 11.7 | 11.7 | 1.02 | 1.03 | no |
| shimmer document queries single | 57.1 | 13.6 | 13.6 | 0.24 | 0.24 | no |
| shimmer document docs single | 19.4 | 16.2 | 15.9 | 0.84 | 0.83 | no |
