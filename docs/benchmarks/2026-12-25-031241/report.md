# Benchmark 2026-12-25 03:12:41

## Why it was run

Give the blink-code models 7 passes per process instead of 2, which only measured Blood's slower first passes.

## What was measured

- Build: commit `eaa94fb`, source `bb595dbb743a`
- Compared with: the run of 2026-12-25 03:03:57, source `f4c8bde3f99d`
- Machine load at the start: 10.0

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **shimmer query docs batch**: 0.82 → 0.33 (faster by 60%)
- **potion-base-32M dense docs flat**: 0.64 → 1.01 (slower by 58%)
- **shimmer document queries batch**: 0.78 → 0.45 (faster by 42%)
- **potion-base-8M dense docs batch**: 0.68 → 0.90 (slower by 31%)
- **shimmer query queries batch**: 0.63 → 0.48 (faster by 25%)
- **potion-base-32M dense docs batch**: 0.78 → 0.97 (slower by 24%)
- **blink-code-16M dense queries batch**: 1.26 → 0.98 (faster by 22%)
- **potion-multilingual-128M dense docs single**: 0.53 → 0.43 (faster by 20%)
- **potion-base-8M dense docs single**: 0.87 → 1.03 (slower by 19%)
- **blink-code-16M-int8 dense docs batch**: 0.71 → 0.83 (slower by 17%)
- **potion-base-32M dense docs single**: 0.95 → 1.10 (slower by 16%)
- **shimmer document docs batch**: 1.02 → 0.86 (faster by 16%)
- **potion-base-8M dense queries batch**: 0.85 → 0.98 (slower by 16%)
- **potion-base-32M dense queries batch**: 0.93 → 1.07 (slower by 15%)
- **potion-base-8M dense docs flat**: 0.84 → 0.96 (slower by 15%)
- **blink-code-16M-int8 dense queries batch**: 1.12 → 0.97 (faster by 13%)
- **potion-code-16M-v2 dense queries batch**: 0.06 → 0.07 (slower by 10%)

No Blood code explains a faster row here. The encoder is the committed one again: the previous run measured the 16-row `add_rows`, which was reverted.

- **`blink-code-16M` and `-int8` `queries batch`: a measuring error, now fixed.** Blood took 21.7 and 18.7 ms in the two runs before and 16.7 and 14.2 ms here, only because each process now makes 7 passes instead of 2. In a separate test of the F32 model, Blood's first two passes took about 22 ms and every later one about 17 ms, with chunks of 16 to 1024 texts alike. The likely cause is the allocator growing to hold 100k separate results; that was not proven. The report keeps the fastest pass, so 2 passes only showed the slow ones.
- **`potion-base-32M`: the revert.** `docs single` is back from 16.8 to 19.1 ms, `docs flat` and `docs batch` from 13.0 to 13.8 and 13.9. The larger swings in those ratios, and `queries batch`, are Rust, which was slow in the previous run.
- **`potion-base-8M`: mostly Rust,** which was slow in the previous run. Blood moved by 4% or less.
- **`shimmer`: Rust was slow in this run,** for example 17.3 ms against 7.2 in `query docs batch`. Blood stayed within 5%, so these gains are not real.
- **`potion-multilingual-128M` `docs single`:** both were slower than before (Blood 91.5 to 107.2 ms, Rust 172.2 to 250.7), so something disturbed the machine.
- **`blink-code-16M-int8` `docs batch` and `potion-code-16M-v2` `queries batch`:** Rust's times moved; Blood's changed by 4% or less.

`potion-code-16M-v2` and `potion-multilingual-128M` still make 2 passes, so their `queries batch` times may be too high for the same reason. Both are far ahead of Rust anyway.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.5 | 10.0 | 9.9 | 0.27 | 0.27 | yes |
| One text, potion-base-8M | 42.7 | 10.0 | 9.9 | 0.23 | 0.24 | yes |
| One text, potion-base-32M | 82.9 | 16.5 | 16.3 | 0.20 | 0.20 | yes |
| One text, multilingual-128M | 1253.1 | 13.6 | 13.5 | 0.01 | 0.01 | yes |
| 100k queries to JSON, 2M | 250.1 | 65.5 | 66.2 | 0.26 | 0.26 | yes |
| 4k documents to JSON, 8M | 87.8 | 43.1 | 43.1 | 0.49 | 0.49 | yes |
| 4k code documents to JSON, code-16M-v2 | 422.8 | 47.0 | 46.0 | 0.11 | 0.11 | yes |
| 4k code documents to JSON, blink-code-16M | 118.9 | 51.9 | 50.1 | 0.44 | 0.43 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.8 | 5.4 | 5.5 | 0.92 | 0.95 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.88 | 0.88 | yes |
| potion-base-2M dense queries batch | 6.0 | 5.9 | 6.0 | 0.99 | 1.02 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.7 | 4.7 | 0.89 | 0.92 | yes |
| potion-base-2M dense queries single | 6.0 | 5.3 | 5.4 | 0.88 | 0.89 | yes |
| potion-base-2M dense docs single | 7.1 | 6.1 | 6.6 | 0.86 | 0.84 | yes |
| potion-base-8M dense queries flat | 11.0 | 10.2 | 10.4 | 0.93 | 0.86 | yes |
| potion-base-8M dense docs flat | 8.8 | 8.4 | 8.1 | 0.96 | 0.84 | yes |
| potion-base-8M dense queries batch | 14.3 | 14.0 | 14.3 | 0.98 | 0.85 | yes |
| potion-base-8M dense docs batch | 10.0 | 9.0 | 9.0 | 0.90 | 0.68 | yes |
| potion-base-8M dense queries single | 11.8 | 10.8 | 11.6 | 0.91 | 0.95 | yes |
| potion-base-8M dense docs single | 11.7 | 12.1 | 11.8 | 1.03 | 0.87 | yes |
| potion-base-32M dense queries flat | 17.4 | 16.2 | 16.8 | 0.93 | 0.93 | yes |
| potion-base-32M dense docs flat | 13.8 | 13.8 | 13.0 | 1.01 | 0.64 | yes |
| potion-base-32M dense queries batch | 21.4 | 23.0 | 23.7 | 1.07 | 0.93 | yes |
| potion-base-32M dense docs batch | 14.3 | 13.9 | 13.0 | 0.97 | 0.78 | yes |
| potion-base-32M dense queries single | 16.4 | 16.2 | 16.8 | 0.99 | 0.99 | yes |
| potion-base-32M dense docs single | 17.4 | 19.1 | 16.8 | 1.10 | 0.95 | yes |
| blink-8M-int8 dense queries flat | 9.5 | 7.8 | 7.7 | 0.82 | 0.80 | yes |
| blink-8M-int8 dense docs flat | 6.9 | 5.0 | 5.0 | 0.73 | 0.75 | yes |
| blink-8M-int8 dense queries batch | 12.7 | 11.9 | 11.9 | 0.94 | 0.94 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.2 | 5.2 | 0.76 | 0.77 | yes |
| blink-8M-int8 dense queries single | 10.2 | 7.8 | 7.8 | 0.76 | 0.77 | yes |
| blink-8M-int8 dense docs single | 9.9 | 7.0 | 7.0 | 0.71 | 0.71 | yes |
| potion-code-16M-v2 dense queries flat | 335.9 | 14.7 | 14.5 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense docs flat | 282.2 | 10.2 | 10.2 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense queries batch | 340.2 | 22.1 | 21.7 | 0.07 | 0.06 | yes |
| potion-code-16M-v2 dense docs batch | 285.9 | 10.3 | 10.5 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense queries single | 314.1 | 15.8 | 15.6 | 0.05 | 0.05 | yes |
| potion-code-16M-v2 dense docs single | 364.6 | 14.8 | 14.8 | 0.04 | 0.04 | yes |
| blink-code-16M dense queries flat | 12.6 | 13.3 | 13.6 | 1.06 | 1.08 | yes |
| blink-code-16M dense docs flat | 10.9 | 12.0 | 11.8 | 1.11 | 1.08 | yes |
| blink-code-16M dense queries batch | 17.1 | 16.7 | 22.1 | 0.98 | 1.26 | yes |
| blink-code-16M dense docs batch | 13.1 | 12.3 | 11.9 | 0.94 | 1.04 | yes |
| blink-code-16M dense queries single | 14.4 | 16.0 | 14.5 | 1.11 | 1.03 | yes |
| blink-code-16M dense docs single | 15.6 | 16.8 | 16.4 | 1.08 | 1.06 | yes |
| blink-code-16M-int8 dense queries flat | 12.0 | 10.4 | 10.7 | 0.87 | 0.91 | yes |
| blink-code-16M-int8 dense docs flat | 9.9 | 7.8 | 8.1 | 0.79 | 0.83 | yes |
| blink-code-16M-int8 dense queries batch | 14.6 | 14.2 | 18.7 | 0.97 | 1.12 | yes |
| blink-code-16M-int8 dense docs batch | 9.9 | 8.2 | 8.5 | 0.83 | 0.71 | yes |
| blink-code-16M-int8 dense queries single | 13.2 | 11.3 | 11.9 | 0.86 | 0.86 | yes |
| blink-code-16M-int8 dense docs single | 14.9 | 11.4 | 11.6 | 0.76 | 0.80 | yes |
| potion-multilingual-128M dense queries flat | 366.0 | 161.7 | 161.0 | 0.44 | 0.43 | yes |
| potion-multilingual-128M dense docs flat | 143.1 | 62.1 | 63.2 | 0.43 | 0.45 | yes |
| potion-multilingual-128M dense queries batch | 377.7 | 167.6 | 169.7 | 0.44 | 0.45 | yes |
| potion-multilingual-128M dense docs batch | 145.4 | 63.3 | 64.4 | 0.44 | 0.45 | yes |
| potion-multilingual-128M dense queries single | 448.6 | 231.8 | 190.4 | 0.52 | 0.49 | yes |
| potion-multilingual-128M dense docs single | 250.7 | 107.2 | 91.5 | 0.43 | 0.53 | yes |
| shimmer query queries batch | 10.8 | 5.2 | 5.2 | 0.48 | 0.63 | no |
| shimmer query docs batch | 17.3 | 5.7 | 5.9 | 0.33 | 0.82 | no |
| shimmer query queries single | 19.0 | 5.8 | 5.5 | 0.30 | 0.30 | no |
| shimmer query docs single | 12.3 | 7.9 | 7.8 | 0.65 | 0.66 | no |
| shimmer document queries batch | 28.4 | 12.8 | 12.2 | 0.45 | 0.78 | no |
| shimmer document docs batch | 13.7 | 11.8 | 11.5 | 0.86 | 1.02 | no |
| shimmer document queries single | 60.5 | 13.7 | 13.4 | 0.23 | 0.24 | no |
| shimmer document docs single | 20.5 | 17.0 | 16.2 | 0.83 | 0.84 | no |
