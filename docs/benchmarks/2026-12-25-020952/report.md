# Benchmark 2026-12-25 02:09:52

## Why it was run

Measure the vocab cache, joined file writes and always-inlined F16 conversion against the previous build

## What was measured

- Build: commit `d073e48` plus uncommitted changes, source `4d1cd2f16a0b`
- Compared with: the run of 2026-12-25 01:36:17, source `29527cb6b134`
- Machine load at the start: 9.9

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **One text, multilingual-128M**: 0.15 → 0.01 (faster by 95%)
- **4k code documents to JSON, code-16M-v2**: 0.19 → 0.09 (faster by 52%)
- **One text, potion-base-8M**: 0.23 → 0.33 (slower by 43%)
- **One text, potion-base-2M**: 0.28 → 0.37 (slower by 35%)
- **blink-8M-int8 dense queries batch**: 0.94 → 0.70 (faster by 25%)
- **potion-multilingual-128M dense docs batch**: 0.39 → 0.45 (slower by 13%)
- **potion-multilingual-128M dense docs single**: 0.47 → 0.53 (slower by 13%)
- **potion-multilingual-128M dense docs flat**: 0.40 → 0.45 (slower by 12%)
- **One text, potion-base-32M**: 0.21 → 0.23 (slower by 11%)

From the code:

- **`One text, multilingual-128M`: the vocab cache.** The first run saves the sorted, parsed vocab as a flat trie in `~/.cache/m2v-bd/vocab`; later runs read that file instead of parsing 18 MB of JSON. This is the median of 11 runs, so it shows runs with a cache; a first run still takes as long as before. Peak memory fell from 91.1 to 40.7 MB.
- **`4k code documents to JSON`: the F16 conversion is now always inlined.** In the command-line build, `f16x8.to_f32` had been compiled as a call per 8 columns. The encoding-only rows for this model did not move.

Possibly from the code:

- **Multilingual encoding (`docs` rows, 12–13% slower).** The trie now sits in one buffer, with more offset arithmetic per lookup. The [next run](../2026-12-25-021418/report.md) checks this with cheaper lookups.

Noise, from a busy machine (load 9.9):

- **`One text` with the small models.** Their loading did not change, `potion-base-2M` took 18.9 and 19.0 ms in alternating runs of both builds, and the next run is back at the old ratios.
- **`blink-8M-int8 dense queries batch`.** Its code did not change, and the next run is back at 0.90.

File writes are now joined to about 1 MB. `100k queries to JSON` moved by less than 10% here (0.33 → 0.30).

**Output:** every dense result matches Rust exactly. Shimmer differs in the last digits, as in earlier runs.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 42.8 | 15.9 | 9.9 | 0.37 | 0.28 | yes |
| One text, potion-base-8M | 43.7 | 14.6 | 9.7 | 0.33 | 0.23 | yes |
| One text, potion-base-32M | 90.2 | 20.7 | 16.5 | 0.23 | 0.21 | yes |
| One text, multilingual-128M | 1767.9 | 14.1 | 188.1 | 0.01 | 0.15 | yes |
| 100k queries to JSON, 2M | 293.2 | 86.9 | 81.0 | 0.30 | 0.33 | yes |
| 4k documents to JSON, 8M | 102.3 | 48.5 | 41.7 | 0.47 | 0.48 | yes |
| 4k code documents to JSON, code-16M-v2 | 651.7 | 58.0 | 77.4 | 0.09 | 0.19 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.7 | 5.3 | 5.3 | 0.93 | 0.91 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.88 | 0.90 | yes |
| potion-base-2M dense queries batch | 5.9 | 5.9 | 5.9 | 1.00 | 1.01 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.7 | 4.6 | 0.90 | 0.88 | yes |
| potion-base-2M dense queries single | 6.0 | 5.3 | 5.2 | 0.88 | 0.88 | yes |
| potion-base-2M dense docs single | 7.1 | 6.1 | 6.0 | 0.86 | 0.86 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.2 | 10.2 | 0.93 | 0.94 | yes |
| potion-base-8M dense docs flat | 9.9 | 9.0 | 8.4 | 0.91 | 0.98 | yes |
| potion-base-8M dense queries batch | 14.5 | 14.8 | 13.9 | 1.02 | 1.00 | yes |
| potion-base-8M dense docs batch | 9.6 | 9.0 | 8.7 | 0.94 | 0.95 | yes |
| potion-base-8M dense queries single | 12.3 | 11.3 | 10.2 | 0.93 | 0.93 | yes |
| potion-base-8M dense docs single | 13.3 | 12.6 | 11.1 | 0.94 | 0.98 | yes |
| potion-base-32M dense queries flat | 17.8 | 16.3 | 16.1 | 0.92 | 0.95 | yes |
| potion-base-32M dense docs flat | 13.9 | 14.1 | 13.5 | 1.01 | 1.02 | yes |
| potion-base-32M dense queries batch | 24.3 | 24.1 | 22.5 | 0.99 | 1.05 | yes |
| potion-base-32M dense docs batch | 15.5 | 14.8 | 13.8 | 0.96 | 0.97 | yes |
| potion-base-32M dense queries single | 17.6 | 17.7 | 15.9 | 1.00 | 0.98 | yes |
| potion-base-32M dense docs single | 19.5 | 21.4 | 18.9 | 1.10 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 9.8 | 8.0 | 7.8 | 0.81 | 0.81 | yes |
| blink-8M-int8 dense docs flat | 7.1 | 5.2 | 5.0 | 0.73 | 0.74 | yes |
| blink-8M-int8 dense queries batch | 13.1 | 9.2 | 12.0 | 0.70 | 0.94 | yes |
| blink-8M-int8 dense docs batch | 6.9 | 5.3 | 5.2 | 0.77 | 0.75 | yes |
| blink-8M-int8 dense queries single | 11.0 | 8.8 | 7.7 | 0.80 | 0.77 | yes |
| blink-8M-int8 dense docs single | 10.5 | 7.4 | 6.9 | 0.70 | 0.71 | yes |
| potion-code-16M-v2 dense queries flat | 343.2 | 15.0 | 14.7 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense docs flat | 295.5 | 10.4 | 10.2 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense queries batch | 343.2 | 22.6 | 22.2 | 0.07 | 0.07 | yes |
| potion-code-16M-v2 dense docs batch | 290.8 | 10.5 | 10.5 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense queries single | 313.6 | 15.9 | 15.8 | 0.05 | 0.05 | yes |
| potion-code-16M-v2 dense docs single | 368.8 | 14.9 | 14.9 | 0.04 | 0.04 | yes |
| potion-multilingual-128M dense queries flat | 382.4 | 164.6 | 149.6 | 0.43 | 0.41 | yes |
| potion-multilingual-128M dense docs flat | 142.9 | 64.5 | 57.0 | 0.45 | 0.40 | yes |
| potion-multilingual-128M dense queries batch | 377.4 | 171.0 | 155.4 | 0.45 | 0.42 | yes |
| potion-multilingual-128M dense docs batch | 146.4 | 65.3 | 56.1 | 0.45 | 0.39 | yes |
| potion-multilingual-128M dense queries single | 415.2 | 200.3 | 173.0 | 0.48 | 0.45 | yes |
| potion-multilingual-128M dense docs single | 177.8 | 93.4 | 80.9 | 0.53 | 0.47 | yes |
| shimmer query queries batch | 8.4 | 5.1 | 5.1 | 0.61 | 0.62 | no |
| shimmer query docs batch | 7.3 | 5.8 | 5.8 | 0.79 | 0.80 | no |
| shimmer query queries single | 18.1 | 5.5 | 5.5 | 0.30 | 0.30 | no |
| shimmer query docs single | 11.6 | 7.8 | 7.8 | 0.67 | 0.67 | no |
| shimmer document queries batch | 14.2 | 12.6 | 12.2 | 0.89 | 0.82 | no |
| shimmer document docs batch | 11.5 | 11.7 | 11.7 | 1.01 | 1.01 | no |
| shimmer document queries single | 57.2 | 13.4 | 13.2 | 0.23 | 0.23 | no |
| shimmer document docs single | 19.9 | 16.6 | 16.0 | 0.83 | 0.83 | no |
