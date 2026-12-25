# Benchmark 2026-12-25 02:43:02

## Why it was run

Add the blink-code-16M models, which had no benchmark, and measure eb87a21, which keeps the vocab cache to four models.

## What was measured

- Build: commit `eb87a21`, source `bb595dbb743a`
- Compared with: the run of 2026-12-25 02:14:18, source `b055172d3f48`
- Machine load at the start: 7.1

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **potion-multilingual-128M dense queries batch**: 0.46 → 0.25 (faster by 46%)
- **potion-multilingual-128M dense docs flat**: 0.41 → 0.26 (faster by 37%)
- **potion-base-8M dense queries batch**: 0.78 → 1.02 (slower by 31%)
- **blink-8M-int8 dense docs flat**: 0.57 → 0.72 (slower by 27%)
- **shimmer query queries batch**: 0.52 → 0.64 (slower by 22%)
- **shimmer query docs batch**: 0.67 → 0.82 (slower by 22%)
- **potion-code-16M-v2 dense queries batch**: 0.05 → 0.06 (slower by 19%)
- **potion-multilingual-128M dense queries flat**: 0.40 → 0.33 (faster by 16%)
- **potion-base-8M dense queries flat**: 0.84 → 0.93 (slower by 11%)
- **potion-multilingual-128M dense docs batch**: 0.40 → 0.44 (slower by 11%)
- **potion-code-16M-v2 dense docs flat**: 0.03 → 0.04 (slower by 10%)

None of these come from the code. The only change since the previous run (eb87a21) marks a vocab cache file as used and removes old ones, which happens while loading a model. The encoding rows do not run it. Rust's times moved instead, and Rust did not change either:

- **`potion-multilingual-128M`**: Rust was slowed down in this run. `queries batch` took it 701 ms, against 368–394 in the five runs before, `docs flat` 244 ms against 142–174, and `queries flat` 516 ms against 368–411. Blood stayed within its earlier range, so these gains are not real. `docs batch` went from 63.3 to 63.8 ms; there Rust was slow in the previous run.
- **`potion-base-8M`, `blink-8M-int8`, `shimmer` and `potion-code-16M-v2`**: Rust was slow in the previous run and is back to normal or closer to it. Blood took the same time or slightly less in every one of these rows, and the ratios are back near those of the runs before.

`One text, multilingual-128M`, the only row that uses the cache, did not slow down (13.2 ms, 13.4 before). It reads an existing cache file, so removing old files was not measured.

**New rows:** `blink-code-16M` and `blink-code-16M-int8` have no earlier run to compare with.

- Start to finish, 4k code documents take 50.9 ms, against 117.1 in Rust.
- Encoding only, the F32 model is 7% faster than Rust in `queries flat` and 4–21% slower in the other five modes. `queries batch` is the worst (21.7 ms against 18.0).
- The int8 model is faster in all six modes. Do not rely on its two `flat` ratios (0.36 and 0.32): Rust took about twice as long as with the larger F32 model, and those rows ran just before the disturbed multilingual ones. The other four are 0.79–0.93.

**Output:** every dense result matches Rust exactly, including the new models. Shimmer differs in the last digits, as in earlier runs.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.7 | 10.0 | 10.1 | 0.27 | 0.28 | yes |
| One text, potion-base-8M | 42.0 | 9.9 | 10.2 | 0.24 | 0.24 | yes |
| One text, potion-base-32M | 81.2 | 16.3 | 17.0 | 0.20 | 0.20 | yes |
| One text, multilingual-128M | 1245.7 | 13.2 | 13.4 | 0.01 | 0.01 | yes |
| 100k queries to JSON, 2M | 252.0 | 63.6 | 64.9 | 0.25 | 0.25 | yes |
| 4k documents to JSON, 8M | 87.3 | 41.7 | 44.1 | 0.48 | 0.49 | yes |
| 4k code documents to JSON, code-16M-v2 | 419.6 | 46.8 | 52.0 | 0.11 | 0.12 | yes |
| 4k code documents to JSON, blink-code-16M | 117.1 | 50.9 | – | 0.43 | – | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.8 | 5.3 | 5.6 | 0.92 | 0.92 | yes |
| potion-base-2M dense docs flat | 5.0 | 4.4 | 4.6 | 0.88 | 0.85 | yes |
| potion-base-2M dense queries batch | 5.8 | 5.8 | 5.9 | 1.00 | 0.96 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.7 | 4.8 | 0.89 | 0.89 | yes |
| potion-base-2M dense queries single | 6.0 | 5.3 | 5.4 | 0.87 | 0.86 | yes |
| potion-base-2M dense docs single | 7.1 | 6.1 | 6.4 | 0.86 | 0.86 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.1 | 10.7 | 0.93 | 0.84 | yes |
| potion-base-8M dense docs flat | 8.8 | 8.4 | 8.6 | 0.95 | 0.87 | yes |
| potion-base-8M dense queries batch | 13.9 | 14.1 | 14.4 | 1.02 | 0.78 | yes |
| potion-base-8M dense docs batch | 9.2 | 8.7 | 8.8 | 0.94 | 0.92 | yes |
| potion-base-8M dense queries single | 11.2 | 10.3 | 10.3 | 0.92 | 0.92 | yes |
| potion-base-8M dense docs single | 11.5 | 11.2 | 11.2 | 0.97 | 0.97 | yes |
| potion-base-32M dense queries flat | 17.0 | 16.0 | 16.0 | 0.94 | 0.93 | yes |
| potion-base-32M dense docs flat | 13.3 | 13.6 | 13.6 | 1.02 | 1.02 | yes |
| potion-base-32M dense queries batch | 22.0 | 23.0 | 23.1 | 1.05 | 1.07 | yes |
| potion-base-32M dense docs batch | 14.5 | 13.8 | 13.9 | 0.96 | 0.95 | yes |
| potion-base-32M dense queries single | 16.4 | 16.2 | 16.4 | 0.99 | 0.93 | yes |
| potion-base-32M dense docs single | 17.4 | 19.1 | 20.1 | 1.10 | 1.10 | yes |
| blink-8M-int8 dense queries flat | 9.5 | 7.8 | 7.9 | 0.82 | 0.75 | yes |
| blink-8M-int8 dense docs flat | 6.9 | 5.0 | 5.2 | 0.72 | 0.57 | yes |
| blink-8M-int8 dense queries batch | 12.7 | 11.9 | 12.0 | 0.94 | 0.90 | yes |
| blink-8M-int8 dense docs batch | 6.9 | 5.2 | 5.2 | 0.76 | 0.70 | yes |
| blink-8M-int8 dense queries single | 10.2 | 7.8 | 7.9 | 0.77 | 0.76 | yes |
| blink-8M-int8 dense docs single | 9.9 | 7.0 | 7.2 | 0.71 | 0.67 | yes |
| potion-code-16M-v2 dense queries flat | 348.1 | 14.7 | 14.7 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense docs flat | 288.3 | 10.1 | 10.3 | 0.04 | 0.03 | yes |
| potion-code-16M-v2 dense queries batch | 376.4 | 22.1 | 22.9 | 0.06 | 0.05 | yes |
| potion-code-16M-v2 dense docs batch | 321.8 | 10.3 | 10.6 | 0.03 | 0.03 | yes |
| potion-code-16M-v2 dense queries single | 322.3 | 16.2 | 17.2 | 0.05 | 0.05 | yes |
| potion-code-16M-v2 dense docs single | 373.8 | 15.4 | 15.8 | 0.04 | 0.04 | yes |
| blink-code-16M dense queries flat | 14.8 | 13.7 | – | 0.93 | – | yes |
| blink-code-16M dense docs flat | 11.2 | 12.1 | – | 1.08 | – | yes |
| blink-code-16M dense queries batch | 18.0 | 21.7 | – | 1.21 | – | yes |
| blink-code-16M dense docs batch | 11.8 | 12.3 | – | 1.04 | – | yes |
| blink-code-16M dense queries single | 14.7 | 15.8 | – | 1.07 | – | yes |
| blink-code-16M dense docs single | 17.2 | 18.3 | – | 1.06 | – | yes |
| blink-code-16M-int8 dense queries flat | 29.5 | 10.5 | – | 0.36 | – | yes |
| blink-code-16M-int8 dense docs flat | 25.8 | 8.3 | – | 0.32 | – | yes |
| blink-code-16M-int8 dense queries batch | 20.1 | 18.7 | – | 0.93 | – | yes |
| blink-code-16M-int8 dense docs batch | 10.7 | 8.4 | – | 0.79 | – | yes |
| blink-code-16M-int8 dense queries single | 13.9 | 12.0 | – | 0.86 | – | yes |
| blink-code-16M-int8 dense docs single | 15.1 | 11.9 | – | 0.79 | – | yes |
| potion-multilingual-128M dense queries flat | 516.4 | 172.4 | 162.7 | 0.33 | 0.40 | yes |
| potion-multilingual-128M dense docs flat | 244.3 | 62.8 | 70.9 | 0.26 | 0.41 | yes |
| potion-multilingual-128M dense queries batch | 701.4 | 175.9 | 181.4 | 0.25 | 0.46 | yes |
| potion-multilingual-128M dense docs batch | 144.2 | 63.8 | 63.3 | 0.44 | 0.40 | yes |
| potion-multilingual-128M dense queries single | 396.6 | 188.9 | 194.1 | 0.48 | 0.44 | yes |
| potion-multilingual-128M dense docs single | 171.0 | 89.1 | 97.0 | 0.52 | 0.52 | yes |
| shimmer query queries batch | 8.1 | 5.1 | 5.4 | 0.64 | 0.52 | no |
| shimmer query docs batch | 7.2 | 5.9 | 5.9 | 0.82 | 0.67 | no |
| shimmer query queries single | 18.1 | 5.5 | 5.9 | 0.30 | 0.31 | no |
| shimmer query docs single | 11.6 | 7.8 | 7.9 | 0.67 | 0.67 | no |
| shimmer document queries batch | 15.1 | 12.2 | 12.1 | 0.81 | 0.80 | no |
| shimmer document docs batch | 11.5 | 11.7 | 11.6 | 1.01 | 0.97 | no |
| shimmer document queries single | 57.2 | 13.4 | 13.6 | 0.23 | 0.23 | no |
| shimmer document docs single | 19.4 | 16.9 | 16.4 | 0.87 | 0.83 | no |
