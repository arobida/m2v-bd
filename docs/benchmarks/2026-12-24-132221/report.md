# Benchmark 2026-12-24 13:22:21

## Why it was run

See whether using the new batch encoder (`StaticModel.encode_batch`, all vectors in one buffer) in the `encode` command makes it faster, and try out `tools/bench/run.py`.

## What was measured

- Build: commit `f2295ff` plus uncommitted changes, source `99a41d22caf8`
- Compared with: the run of 2026-12-24 11:02:00, source `0c602c50ee84`
- Machine load at the start: 4.8

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **shimmer query queries batch**: 0.89 → 1.01 (slower by 13%)
- **potion-multilingual-128M dense docs batch**: 0.49 → 0.44 (faster by 10%)

**Both are most likely noise.** The code they time did not change in a way that explains them:

- **shimmer query queries batch:** `sparse.blood` is identical in both builds, and sparse models do not use the batch encoder. Another run of this build the same day gave 0.96.
- **multilingual docs batch:** this mode calls `encode` once per text, not `encode_batch`. Another run of this build the same day gave 0.45.

**What the batch encoder changed**

- **Encoding alone is faster in one buffer.** On English queries the `flat` ratios are 0.77–0.93, against 1.35–1.50 for `batch`, which allocates a vector per text. These rows are new, so they have no previous value.
- **The `encode` command did not get faster.** 100k queries to JSON went from 0.45 to 0.49, under the 10% limit. A direct comparison of the two builds the same day (47 runs each) also had the new one slower, 113 → 118 ms, so this small loss is probably real.
- **Likely cause, not profiled:** `encode` now makes two parallel passes per 1,024 texts, one to embed and one to write JSON. Before, one pass did both.
- **One-text runs use the same path** and did not change beyond noise.

**Output:** every dense result matches Rust exactly. The shimmer checksums differ from Rust's in both runs, as expected: Blood's f32 `pow` rounds differently (at most 4 ulp).

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 38.0 | 15.9 | 15.1 | 0.42 | 0.41 | yes |
| One text, potion-base-8M | 44.0 | 18.7 | 18.4 | 0.43 | 0.43 | yes |
| One text, potion-base-32M | 85.4 | 44.5 | 44.5 | 0.52 | 0.53 | yes |
| One text, multilingual-128M | 1385.6 | 410.3 | 404.3 | 0.30 | 0.29 | yes |
| 100k queries to JSON, 2M | 257.2 | 124.9 | 113.9 | 0.49 | 0.45 | yes |
| 4k documents to JSON, 8M | 90.2 | 55.5 | 53.2 | 0.61 | 0.59 | yes |
| 4k code documents to JSON, code-16M-v2 | 458.7 | 116.9 | 110.3 | 0.25 | 0.25 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 6.2 | 5.5 | – | 0.88 | – | yes |
| potion-base-2M dense docs flat | 5.2 | 4.5 | – | 0.86 | – | yes |
| potion-base-2M dense queries batch | 6.1 | 9.2 | 9.3 | 1.50 | 1.50 | yes |
| potion-base-2M dense docs batch | 5.4 | 4.7 | 4.7 | 0.87 | 0.85 | yes |
| potion-base-2M dense queries single | 6.2 | 6.2 | 6.2 | 1.00 | 1.00 | yes |
| potion-base-2M dense docs single | 7.2 | 6.3 | 6.2 | 0.88 | 0.87 | yes |
| potion-base-8M dense queries flat | 11.0 | 10.3 | – | 0.93 | – | yes |
| potion-base-8M dense docs flat | 8.9 | 8.5 | – | 0.95 | – | yes |
| potion-base-8M dense queries batch | 14.7 | 20.3 | 19.6 | 1.38 | 1.35 | yes |
| potion-base-8M dense docs batch | 9.4 | 8.6 | 8.9 | 0.92 | 0.94 | yes |
| potion-base-8M dense queries single | 11.7 | 12.8 | 12.3 | 1.10 | 1.03 | yes |
| potion-base-8M dense docs single | 12.3 | 12.2 | 11.7 | 0.99 | 0.97 | yes |
| potion-base-32M dense queries flat | 17.5 | 16.3 | – | 0.93 | – | yes |
| potion-base-32M dense docs flat | 13.8 | 13.8 | – | 1.00 | – | yes |
| potion-base-32M dense queries batch | 22.2 | 30.4 | 30.3 | 1.37 | 1.34 | yes |
| potion-base-32M dense docs batch | 14.4 | 13.7 | 14.4 | 0.95 | 0.94 | yes |
| potion-base-32M dense queries single | 17.8 | 19.9 | 18.4 | 1.11 | 1.08 | yes |
| potion-base-32M dense docs single | 18.8 | 20.0 | 19.9 | 1.06 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 9.9 | 7.6 | – | 0.77 | – | yes |
| blink-8M-int8 dense docs flat | 7.0 | 5.2 | – | 0.75 | – | yes |
| blink-8M-int8 dense queries batch | 13.1 | 17.7 | 17.9 | 1.35 | 1.30 | yes |
| blink-8M-int8 dense docs batch | 6.9 | 5.2 | 5.3 | 0.76 | 0.73 | yes |
| blink-8M-int8 dense queries single | 11.0 | 10.0 | 9.9 | 0.91 | 0.93 | yes |
| blink-8M-int8 dense docs single | 10.0 | 7.1 | 7.1 | 0.71 | 0.72 | yes |
| potion-code-16M-v2 dense queries flat | 343.9 | 63.9 | – | 0.19 | – | yes |
| potion-code-16M-v2 dense docs flat | 300.8 | 56.8 | – | 0.19 | – | yes |
| potion-code-16M-v2 dense queries batch | 348.6 | 72.0 | 71.1 | 0.21 | 0.20 | yes |
| potion-code-16M-v2 dense docs batch | 301.9 | 58.0 | 57.2 | 0.19 | 0.19 | yes |
| potion-code-16M-v2 dense queries single | 324.0 | 73.9 | 71.6 | 0.23 | 0.23 | yes |
| potion-code-16M-v2 dense docs single | 376.6 | 81.0 | 77.2 | 0.22 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 385.6 | 181.6 | – | 0.47 | – | yes |
| potion-multilingual-128M dense docs flat | 148.7 | 67.9 | – | 0.46 | – | yes |
| potion-multilingual-128M dense queries batch | 392.5 | 187.2 | 188.1 | 0.48 | 0.49 | yes |
| potion-multilingual-128M dense docs batch | 151.9 | 67.5 | 73.8 | 0.44 | 0.49 | yes |
| potion-multilingual-128M dense queries single | 436.1 | 225.6 | 226.1 | 0.52 | 0.53 | yes |
| potion-multilingual-128M dense docs single | 186.5 | 103.9 | 100.4 | 0.56 | 0.56 | yes |
| shimmer query queries batch | 8.3 | 8.4 | 8.1 | 1.01 | 0.89 | no |
| shimmer query docs batch | 7.6 | 8.1 | 7.8 | 1.06 | 1.01 | no |
| shimmer query queries single | 18.7 | 7.0 | 6.9 | 0.37 | 0.38 | no |
| shimmer query docs single | 11.8 | 10.8 | 10.8 | 0.91 | 0.93 | no |
| shimmer document queries batch | 15.2 | 22.9 | 22.8 | 1.50 | 1.40 | no |
| shimmer document docs batch | 11.7 | 17.3 | 17.4 | 1.47 | 1.44 | no |
| shimmer document queries single | 59.2 | 23.6 | 23.8 | 0.40 | 0.41 | no |
| shimmer document docs single | 19.8 | 25.3 | 24.4 | 1.28 | 1.24 | no |
