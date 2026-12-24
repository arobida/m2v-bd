# Benchmark 2026-12-24 21:26:06

## Why it was run

Step 3.4: stack [u32; 64] ids fast path in StaticModel.encode and chunk size 64 in harness par_map_dynamic

## What was measured

- Build: commit `1224b4c` plus uncommitted changes, source `aed85917b447`
- Compared with: the run of 2026-12-24 21:22:48, source `8511935d181a`
- Machine load at the start: 5.4

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **potion-base-2M dense queries batch**: 1.51 → 1.11 (faster by 26%)
- **potion-base-2M dense queries single**: 1.01 → 0.84 (faster by 17%)
- **blink-8M-int8 dense docs single**: 0.68 → 0.79 (slower by 16%)
- **blink-8M-int8 dense docs batch**: 0.74 → 0.86 (slower by 16%)
- **potion-base-8M dense docs batch**: 0.91 → 1.05 (slower by 15%)
- **shimmer query queries batch**: 0.75 → 0.67 (faster by 10%)

- **`potion-base-2M dense queries batch` (1.51 → 1.11, 9.1 → 6.7 ms) and `queries single` (1.01 → 0.84, 6.0 → 5.5 ms), plus `shimmer query queries batch` (0.75 → 0.67):** real speedup from Step 3.4. Avoiding heap `Vec<u32>` allocation in `StaticModel.encode` via `tokenize_word_piece_stack` (`[u32; 64]`) and increasing `par_map_dynamic` chunk size from `8` to `64` in `harness.blood.txt` reduced per-query overhead and dynamic scheduling contention.
- **`blink-8M-int8 dense docs single` (0.68 → 0.79), `docs batch` (0.74 → 0.86), and `potion-base-8M dense docs batch` (0.91 → 1.05):** documents often exceed 64 tokens (hitting the `tokenize_word_piece_stack` spill/fallback path) and `chunk_len = 64` is coarser on 4k uneven documents; `potion-base-8M` / `32M` / `blink-8M-int8` `queries batch` improved modestly (`1.38 → 1.31–1.37`), with the remaining gap attributable to per-text `Vec<f32>` result allocation vs. `encode_batch`/`flat`.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.4 | 9.9 | 10.3 | 0.27 | 0.29 | yes |
| One text, potion-base-8M | 41.6 | 9.7 | 10.1 | 0.23 | 0.24 | yes |
| One text, potion-base-32M | 81.5 | 16.5 | 17.4 | 0.20 | 0.21 | yes |
| One text, multilingual-128M | 1231.8 | 198.2 | 207.8 | 0.16 | 0.17 | yes |
| 100k queries to JSON, 2M | 245.3 | 79.0 | 81.0 | 0.32 | 0.33 | yes |
| 4k documents to JSON, 8M | 86.0 | 42.0 | 40.9 | 0.49 | 0.47 | yes |
| 4k code documents to JSON, code-16M-v2 | 420.6 | 122.2 | 120.9 | 0.29 | 0.29 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.8 | 5.4 | 5.4 | 0.94 | 0.87 | yes |
| potion-base-2M dense docs flat | 5.0 | 4.4 | 4.5 | 0.88 | 0.89 | yes |
| potion-base-2M dense queries batch | 6.0 | 6.7 | 9.1 | 1.11 | 1.51 | yes |
| potion-base-2M dense docs batch | 5.6 | 5.2 | 4.7 | 0.92 | 0.89 | yes |
| potion-base-2M dense queries single | 6.5 | 5.5 | 6.0 | 0.84 | 1.01 | yes |
| potion-base-2M dense docs single | 7.8 | 6.7 | 5.9 | 0.85 | 0.85 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.2 | 10.1 | 0.93 | 0.93 | yes |
| potion-base-8M dense docs flat | 8.7 | 8.4 | 8.4 | 0.96 | 0.97 | yes |
| potion-base-8M dense queries batch | 13.7 | 18.9 | 19.1 | 1.37 | 1.38 | yes |
| potion-base-8M dense docs batch | 8.7 | 9.1 | 8.4 | 1.05 | 0.91 | yes |
| potion-base-8M dense queries single | 11.6 | 11.1 | 11.8 | 0.96 | 1.06 | yes |
| potion-base-8M dense docs single | 12.1 | 11.9 | 11.0 | 0.99 | 0.96 | yes |
| potion-base-32M dense queries flat | 16.8 | 16.2 | 16.2 | 0.96 | 0.95 | yes |
| potion-base-32M dense docs flat | 13.1 | 13.5 | 13.5 | 1.03 | 1.02 | yes |
| potion-base-32M dense queries batch | 21.3 | 27.9 | 29.5 | 1.31 | 1.38 | yes |
| potion-base-32M dense docs batch | 14.1 | 14.4 | 13.6 | 1.02 | 0.95 | yes |
| potion-base-32M dense queries single | 16.8 | 17.1 | 18.0 | 1.01 | 1.10 | yes |
| potion-base-32M dense docs single | 17.9 | 19.8 | 19.1 | 1.11 | 1.10 | yes |
| blink-8M-int8 dense queries flat | 9.6 | 7.8 | 7.8 | 0.81 | 0.82 | yes |
| blink-8M-int8 dense docs flat | 6.7 | 5.1 | 4.9 | 0.76 | 0.73 | yes |
| blink-8M-int8 dense queries batch | 12.7 | 16.6 | 17.3 | 1.31 | 1.38 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.8 | 5.0 | 0.86 | 0.74 | yes |
| blink-8M-int8 dense queries single | 10.2 | 8.7 | 9.5 | 0.85 | 0.91 | yes |
| blink-8M-int8 dense docs single | 9.9 | 7.8 | 6.9 | 0.79 | 0.68 | yes |
| potion-code-16M-v2 dense queries flat | 343.7 | 62.6 | 62.3 | 0.18 | 0.19 | yes |
| potion-code-16M-v2 dense docs flat | 283.0 | 56.8 | 55.5 | 0.20 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 322.4 | 68.9 | 69.3 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs batch | 281.7 | 56.6 | 54.9 | 0.20 | 0.19 | yes |
| potion-code-16M-v2 dense queries single | 312.3 | 70.7 | 70.6 | 0.23 | 0.22 | yes |
| potion-code-16M-v2 dense docs single | 363.1 | 77.8 | 78.0 | 0.21 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 361.4 | 170.1 | 168.3 | 0.47 | 0.45 | yes |
| potion-multilingual-128M dense docs flat | 141.4 | 65.1 | 64.6 | 0.46 | 0.45 | yes |
| potion-multilingual-128M dense queries batch | 365.7 | 175.9 | 175.5 | 0.48 | 0.49 | yes |
| potion-multilingual-128M dense docs batch | 142.5 | 67.0 | 64.1 | 0.47 | 0.45 | yes |
| potion-multilingual-128M dense queries single | 383.5 | 200.0 | 197.3 | 0.52 | 0.52 | yes |
| potion-multilingual-128M dense docs single | 174.0 | 93.3 | 92.2 | 0.54 | 0.54 | yes |
| shimmer query queries batch | 8.2 | 5.5 | 6.2 | 0.67 | 0.75 | no |
| shimmer query docs batch | 7.2 | 6.2 | 5.9 | 0.85 | 0.83 | no |
| shimmer query queries single | 18.2 | 5.6 | 5.6 | 0.31 | 0.31 | no |
| shimmer query docs single | 11.7 | 7.8 | 7.6 | 0.66 | 0.66 | no |
| shimmer document queries batch | 14.2 | 13.1 | 13.4 | 0.92 | 0.95 | no |
| shimmer document docs batch | 11.5 | 11.7 | 11.1 | 1.02 | 0.98 | no |
| shimmer document queries single | 57.5 | 13.6 | 13.5 | 0.24 | 0.24 | no |
| shimmer document docs single | 19.4 | 16.2 | 16.1 | 0.83 | 0.83 | no |
