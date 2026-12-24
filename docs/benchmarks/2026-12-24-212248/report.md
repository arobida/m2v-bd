# Benchmark 2026-12-24 21:22:48

## Why it was run

Step 3.3: u32 CSR indices, closure-free packed sort_u64, precomputed single-contributor data_pow, and in-place sorted ids in sparse.blood

## What was measured

- Build: commit `1224b4c` plus uncommitted changes, source `8511935d181a`
- Compared with: the run of 2026-12-24 21:19:18, source `5d512eee29fa`
- Machine load at the start: 3.8

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **shimmer document queries single**: 0.40 → 0.24 (faster by 40%)
- **shimmer document queries batch**: 1.51 → 0.95 (faster by 37%)
- **shimmer document docs batch**: 1.44 → 0.98 (faster by 32%)
- **shimmer document docs single**: 1.23 → 0.83 (faster by 32%)
- **shimmer query docs single**: 0.92 → 0.66 (faster by 29%)
- **blink-8M-int8 dense docs flat**: 0.58 → 0.73 (slower by 26%)
- **shimmer query queries batch**: 0.94 → 0.75 (faster by 20%)
- **shimmer query docs batch**: 1.03 → 0.83 (faster by 19%)
- **shimmer query queries single**: 0.38 → 0.31 (faster by 19%)
- **blink-8M-int8 dense queries flat**: 0.73 → 0.82 (slower by 13%)
- **potion-base-2M dense docs single**: 0.76 → 0.85 (slower by 13%)

- **All 8 Shimmer benchmarks (`document` and `query`, `batch` and `single`, −19% to −40%):** real speedup from Step 3.3. Storing CSR column indices as `u32`, sorting token IDs in place with `sort_u32()` (eliminating the `token_counts` `Vec<(u64, f32)>` allocation), packing `(col << 32) | idx` for closure-free `sort_u64()` in `encode_document`, and precomputing `data_pow` for `count == 1` single-contributor columns brought every Shimmer task below Rust (`0.24`–`0.98×`).
- **Dense English harness ratios (`blink-8M-int8` docs/queries flat, `potion-base-2M` docs single):** noise on 4–10 ms passes; dense encoding code did not change in this step (for `blink-8M-int8` docs flat, Blood was 5.2 → 4.9 ms while Rust was 9.0 → 6.8 ms).

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 35.8 | 10.3 | 9.8 | 0.29 | 0.27 | yes |
| One text, potion-base-8M | 41.8 | 10.1 | 9.8 | 0.24 | 0.24 | yes |
| One text, potion-base-32M | 81.9 | 17.4 | 16.7 | 0.21 | 0.20 | yes |
| One text, multilingual-128M | 1211.9 | 207.8 | 210.8 | 0.17 | 0.17 | yes |
| 100k queries to JSON, 2M | 246.4 | 81.0 | 81.2 | 0.33 | 0.33 | yes |
| 4k documents to JSON, 8M | 86.1 | 40.9 | 44.2 | 0.47 | 0.51 | yes |
| 4k code documents to JSON, code-16M-v2 | 415.4 | 120.9 | 122.4 | 0.29 | 0.29 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 6.2 | 5.4 | 5.4 | 0.87 | 0.92 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.89 | 0.88 | yes |
| potion-base-2M dense queries batch | 6.0 | 9.1 | 9.0 | 1.51 | 1.52 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.7 | 4.6 | 0.89 | 0.87 | yes |
| potion-base-2M dense queries single | 6.0 | 6.0 | 6.1 | 1.01 | 0.95 | yes |
| potion-base-2M dense docs single | 7.0 | 5.9 | 5.9 | 0.85 | 0.76 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.1 | 10.1 | 0.93 | 0.91 | yes |
| potion-base-8M dense docs flat | 8.7 | 8.4 | 8.3 | 0.97 | 0.95 | yes |
| potion-base-8M dense queries batch | 13.8 | 19.1 | 19.7 | 1.38 | 1.42 | yes |
| potion-base-8M dense docs batch | 9.3 | 8.4 | 8.7 | 0.91 | 0.93 | yes |
| potion-base-8M dense queries single | 11.1 | 11.8 | 11.8 | 1.06 | 1.03 | yes |
| potion-base-8M dense docs single | 11.5 | 11.0 | 11.0 | 0.96 | 0.92 | yes |
| potion-base-32M dense queries flat | 17.0 | 16.2 | 16.2 | 0.95 | 0.96 | yes |
| potion-base-32M dense docs flat | 13.2 | 13.5 | 13.5 | 1.02 | 1.01 | yes |
| potion-base-32M dense queries batch | 21.4 | 29.5 | 29.7 | 1.38 | 1.39 | yes |
| potion-base-32M dense docs batch | 14.3 | 13.6 | 13.7 | 0.95 | 0.96 | yes |
| potion-base-32M dense queries single | 16.4 | 18.0 | 17.7 | 1.10 | 1.07 | yes |
| potion-base-32M dense docs single | 17.4 | 19.1 | 18.9 | 1.10 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 9.5 | 7.8 | 7.9 | 0.82 | 0.73 | yes |
| blink-8M-int8 dense docs flat | 6.8 | 4.9 | 5.2 | 0.73 | 0.58 | yes |
| blink-8M-int8 dense queries batch | 12.5 | 17.3 | 17.2 | 1.38 | 1.35 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.0 | 5.0 | 0.74 | 0.73 | yes |
| blink-8M-int8 dense queries single | 10.4 | 9.5 | 9.4 | 0.91 | 0.91 | yes |
| blink-8M-int8 dense docs single | 10.2 | 6.9 | 6.9 | 0.68 | 0.67 | yes |
| potion-code-16M-v2 dense queries flat | 334.4 | 62.3 | 61.4 | 0.19 | 0.18 | yes |
| potion-code-16M-v2 dense docs flat | 285.3 | 55.5 | 55.5 | 0.19 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 335.3 | 69.3 | 70.0 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs batch | 283.8 | 54.9 | 56.4 | 0.19 | 0.20 | yes |
| potion-code-16M-v2 dense queries single | 314.5 | 70.6 | 70.5 | 0.22 | 0.22 | yes |
| potion-code-16M-v2 dense docs single | 363.0 | 78.0 | 77.3 | 0.21 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 371.1 | 168.3 | 168.0 | 0.45 | 0.44 | yes |
| potion-multilingual-128M dense docs flat | 142.8 | 64.6 | 64.5 | 0.45 | 0.45 | yes |
| potion-multilingual-128M dense queries batch | 360.9 | 175.5 | 175.2 | 0.49 | 0.48 | yes |
| potion-multilingual-128M dense docs batch | 141.5 | 64.1 | 64.5 | 0.45 | 0.46 | yes |
| potion-multilingual-128M dense queries single | 381.9 | 197.3 | 194.0 | 0.52 | 0.51 | yes |
| potion-multilingual-128M dense docs single | 170.9 | 92.2 | 90.6 | 0.54 | 0.54 | yes |
| shimmer query queries batch | 8.3 | 6.2 | 7.6 | 0.75 | 0.94 | no |
| shimmer query docs batch | 7.2 | 5.9 | 7.5 | 0.83 | 1.03 | no |
| shimmer query queries single | 18.1 | 5.6 | 6.8 | 0.31 | 0.38 | no |
| shimmer query docs single | 11.6 | 7.6 | 10.5 | 0.66 | 0.92 | no |
| shimmer document queries batch | 14.0 | 13.4 | 21.4 | 0.95 | 1.51 | no |
| shimmer document docs batch | 11.3 | 11.1 | 16.4 | 0.98 | 1.44 | no |
| shimmer document queries single | 57.0 | 13.5 | 22.4 | 0.24 | 0.40 | no |
| shimmer document docs single | 19.3 | 16.1 | 23.4 | 0.83 | 1.23 | no |
