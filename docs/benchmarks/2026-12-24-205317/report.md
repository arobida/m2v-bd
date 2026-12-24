# Benchmark 2026-12-24 20:53:17

## Why it was run

Step 3.1: zero-copy lines_views, chunk-level JSON formatting with buffer reuse, direct chunk writes, and larger CHUNK/BATCH

## What was measured

- Build: commit `1224b4c` plus uncommitted changes, source `4648db926387`
- Compared with: the run of 2026-12-24 13:46:22, source `5472502b1408`
- Machine load at the start: 3.2

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **4k code documents to JSON, code-16M-v2**: 0.25 → 0.32 (slower by 29%)
- **100k queries to JSON, 2M**: 0.47 → 0.34 (faster by 27%)
- **potion-base-2M dense docs batch**: 0.69 → 0.87 (slower by 25%)
- **potion-multilingual-128M dense docs batch**: 0.61 → 0.46 (faster by 24%)
- **blink-8M-int8 dense docs batch**: 0.63 → 0.73 (slower by 16%)
- **potion-base-2M dense queries batch**: 1.32 → 1.53 (slower by 16%)

- **100k queries to JSON, 2M (0.47 → 0.34, 117.6 → 84.7 ms):** real speedup from Step 3.1. Replacing `.lines()` with zero-copy `std.text.lines_views`, reusing `ids` and `row` per chunk via `model_encode_into`, formatting each 32-text chunk directly into one pre-sized `Bytes` buffer (`push_json_row`), writing chunks straight to `AtomicFile.write_all` without main-thread concatenation, and raising `CHUNK`/`BATCH` from `8`/`1024` to `32`/`4096` eliminated the per-query heap allocations and ~75 MB `memmove`.
- **4k code documents to JSON, code-16M-v2 (0.25 → 0.32, 113.5 → 134.9 ms):** slower in this run. Likely cause is coarser dynamic work-stealing (`CHUNK = 32` instead of `8`) on uneven, long code documents creating straggler chunks across worker threads (and more `AtomicFile.write_all` calls per batch), since `potion-code-16M-v2` encoding itself in the harness was unchanged (0.18–0.22).
- **Encoding-only harness ratios (`potion-base-2M` docs/queries batch, `blink-8M-int8` docs batch, `potion-multilingual-128M` docs batch):** noise. The encoding harness does not use `main.blood` or `model_encode_into`, and in the 4–9 ms `potion-base-2M` / `blink-8M-int8` passes ~1 ms of variance is >10%; `potion-multilingual-128M` docs batch returned to its earlier 0.46 ratio (after the previous run's 0.61 spike).

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 35.8 | 14.7 | 15.7 | 0.41 | 0.42 | yes |
| One text, potion-base-8M | 41.9 | 17.6 | 18.5 | 0.42 | 0.42 | yes |
| One text, potion-base-32M | 82.5 | 42.4 | 44.4 | 0.51 | 0.52 | yes |
| One text, multilingual-128M | 1226.1 | 381.6 | 404.6 | 0.31 | 0.30 | yes |
| 100k queries to JSON, 2M | 246.0 | 84.7 | 117.6 | 0.34 | 0.47 | yes |
| 4k documents to JSON, 8M | 86.5 | 50.0 | 54.6 | 0.58 | 0.61 | yes |
| 4k code documents to JSON, code-16M-v2 | 417.3 | 134.9 | 113.5 | 0.32 | 0.25 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.9 | 5.5 | 5.4 | 0.93 | 0.92 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.88 | 0.88 | yes |
| potion-base-2M dense queries batch | 6.0 | 9.1 | 7.9 | 1.53 | 1.32 | yes |
| potion-base-2M dense docs batch | 5.3 | 4.6 | 5.3 | 0.87 | 0.69 | yes |
| potion-base-2M dense queries single | 5.9 | 6.0 | 7.1 | 1.02 | 1.13 | yes |
| potion-base-2M dense docs single | 7.0 | 6.0 | 6.2 | 0.85 | 0.87 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.1 | 10.3 | 0.92 | 0.87 | yes |
| potion-base-8M dense docs flat | 8.6 | 8.2 | 11.4 | 0.95 | 0.98 | yes |
| potion-base-8M dense queries batch | 13.8 | 20.0 | 22.1 | 1.45 | 1.39 | yes |
| potion-base-8M dense docs batch | 9.2 | 8.6 | 9.2 | 0.93 | 0.89 | yes |
| potion-base-8M dense queries single | 11.1 | 11.6 | 13.3 | 1.05 | 1.11 | yes |
| potion-base-8M dense docs single | 11.3 | 11.0 | 11.4 | 0.97 | 0.96 | yes |
| potion-base-32M dense queries flat | 17.0 | 16.1 | 17.1 | 0.95 | 0.94 | yes |
| potion-base-32M dense docs flat | 13.3 | 13.6 | 13.9 | 1.02 | 1.00 | yes |
| potion-base-32M dense queries batch | 21.2 | 29.2 | 30.0 | 1.38 | 1.32 | yes |
| potion-base-32M dense docs batch | 14.3 | 13.7 | 14.1 | 0.96 | 0.94 | yes |
| potion-base-32M dense queries single | 16.2 | 17.8 | 18.9 | 1.10 | 1.11 | yes |
| potion-base-32M dense docs single | 17.2 | 18.8 | 19.9 | 1.09 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 9.4 | 7.7 | 7.9 | 0.82 | 0.81 | yes |
| blink-8M-int8 dense docs flat | 6.7 | 5.0 | 5.1 | 0.75 | 0.73 | yes |
| blink-8M-int8 dense queries batch | 12.5 | 17.0 | 18.2 | 1.36 | 1.29 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.0 | 6.0 | 0.73 | 0.63 | yes |
| blink-8M-int8 dense queries single | 10.3 | 9.2 | 10.7 | 0.90 | 0.95 | yes |
| blink-8M-int8 dense docs single | 10.2 | 6.9 | 7.0 | 0.67 | 0.68 | yes |
| potion-code-16M-v2 dense queries flat | 336.3 | 62.2 | 67.3 | 0.18 | 0.18 | yes |
| potion-code-16M-v2 dense docs flat | 282.8 | 55.0 | 56.8 | 0.19 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 337.6 | 69.7 | 71.1 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs batch | 285.1 | 55.6 | 57.2 | 0.19 | 0.20 | yes |
| potion-code-16M-v2 dense queries single | 311.3 | 69.9 | 71.1 | 0.22 | 0.22 | yes |
| potion-code-16M-v2 dense docs single | 362.1 | 77.3 | 78.6 | 0.21 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 367.1 | 170.4 | 172.0 | 0.46 | 0.45 | yes |
| potion-multilingual-128M dense docs flat | 141.3 | 64.7 | 66.6 | 0.46 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 367.9 | 175.0 | 178.8 | 0.48 | 0.47 | yes |
| potion-multilingual-128M dense docs batch | 141.9 | 65.1 | 91.6 | 0.46 | 0.61 | yes |
| potion-multilingual-128M dense queries single | 382.3 | 195.5 | 229.8 | 0.51 | 0.53 | yes |
| potion-multilingual-128M dense docs single | 168.5 | 91.4 | 104.9 | 0.54 | 0.55 | yes |
| shimmer query queries batch | 8.1 | 7.4 | 8.2 | 0.92 | 0.97 | no |
| shimmer query docs batch | 7.3 | 7.4 | 8.4 | 1.02 | 1.10 | no |
| shimmer query queries single | 18.1 | 6.8 | 7.1 | 0.38 | 0.37 | no |
| shimmer query docs single | 11.4 | 10.5 | 11.2 | 0.92 | 0.94 | no |
| shimmer document queries batch | 14.2 | 21.1 | 22.7 | 1.49 | 1.56 | no |
| shimmer document docs batch | 11.4 | 16.8 | 16.7 | 1.46 | 1.43 | no |
| shimmer document queries single | 56.1 | 22.6 | 24.8 | 0.40 | 0.41 | no |
| shimmer document docs single | 19.1 | 23.5 | 25.0 | 1.23 | 1.24 | no |
