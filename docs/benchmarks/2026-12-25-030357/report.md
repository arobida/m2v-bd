# Benchmark 2026-12-25 03:03:57

## Why it was run

Measure add_rows summing 16 rows at a time, meant to speed up models with large F32 tables.

## What was measured

- Build: commit `2c297e2` plus uncommitted changes, source `f4c8bde3f99d`
- Compared with: the run of 2026-12-25 02:43:02, source `bb595dbb743a`
- Machine load at the start: 6.4

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **blink-code-16M-int8 dense docs flat**: 0.32 → 0.83 (slower by 157%)
- **blink-code-16M-int8 dense queries flat**: 0.36 → 0.91 (slower by 153%)
- **potion-multilingual-128M dense queries batch**: 0.25 → 0.45 (slower by 81%)
- **potion-multilingual-128M dense docs flat**: 0.26 → 0.45 (slower by 73%)
- **potion-base-32M dense docs flat**: 1.02 → 0.64 (faster by 38%)
- **potion-base-8M dense docs batch**: 0.94 → 0.68 (faster by 28%)
- **potion-multilingual-128M dense queries flat**: 0.33 → 0.43 (slower by 28%)
- **blink-code-16M-int8 dense queries batch**: 0.93 → 1.12 (slower by 20%)
- **potion-base-32M dense docs batch**: 0.96 → 0.78 (faster by 18%)
- **potion-base-8M dense queries batch**: 1.02 → 0.85 (faster by 17%)
- **blink-code-16M dense queries flat**: 0.93 → 1.08 (slower by 16%)
- **potion-code-16M-v2 dense docs batch**: 0.03 → 0.04 (slower by 16%)
- **potion-base-32M dense docs single**: 1.10 → 0.95 (faster by 14%)
- **potion-base-8M dense docs flat**: 0.95 → 0.84 (faster by 12%)
- **potion-base-32M dense queries batch**: 1.05 → 0.93 (faster by 11%)
- **potion-base-8M dense docs single**: 0.97 → 0.87 (faster by 11%)

**The change was reverted after this run**, so no commit contains the measured source. The change makes `add_rows` sum 16 rows at a time, so it can only affect encoding with F32 and F16 models. Blood's own times, which Rust's swings do not touch:

- **`potion-base-32M` documents: faster, real.** 4–12% less time (`docs single` 19.1 to 16.8 ms). Cycle counts of prototypes, single-threaded, agree: 10–12% fewer.
- **`potion-base-32M` queries: 3–5% more time.** Cycle counts showed no difference, so this may be noise.
- **`blink-code-16M`: no proven gain against Rust.** Blood took 8–10% less time in the two `single` modes and -3 to +2% in the others, but Rust sped up as well and those ratios barely moved (1.07 to 1.03, 1.06 to 1.06). Cycle counts showed about 6% fewer. `queries batch` is still the worst row (1.26).
- **Small models: no gain.** `potion-base-2M` took 1–8% more time and `potion-base-8M` between 4% less and 13% more. Cycle counts were within about 5% either way.

**Noise from Rust, whose code did not change:** the int8 and multilingual ratios. The change does not run for them. Rust was disturbed in the previous run and is back to normal, for example 25.8 to 9.8 ms in `blink-code-16M-int8` `docs flat`. The large `potion-base-32M` and `potion-base-8M` gains in the `flat` and `batch` modes are mostly Rust being slow in this run, and `blink-code-16M` `queries flat` (0.93 to 1.08) is Rust being faster; Blood stayed at 13.7 ms.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.7 | 9.9 | 10.0 | 0.27 | 0.27 | yes |
| One text, potion-base-8M | 41.8 | 9.9 | 9.9 | 0.24 | 0.24 | yes |
| One text, potion-base-32M | 80.1 | 16.3 | 16.3 | 0.20 | 0.20 | yes |
| One text, multilingual-128M | 1238.0 | 13.5 | 13.2 | 0.01 | 0.01 | yes |
| 100k queries to JSON, 2M | 250.0 | 66.2 | 63.6 | 0.26 | 0.25 | yes |
| 4k documents to JSON, 8M | 88.0 | 43.1 | 41.7 | 0.49 | 0.48 | yes |
| 4k code documents to JSON, code-16M-v2 | 419.8 | 46.0 | 46.8 | 0.11 | 0.11 | yes |
| 4k code documents to JSON, blink-code-16M | 116.1 | 50.1 | 50.9 | 0.43 | 0.43 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.8 | 5.5 | 5.3 | 0.95 | 0.92 | yes |
| potion-base-2M dense docs flat | 5.2 | 4.5 | 4.4 | 0.88 | 0.88 | yes |
| potion-base-2M dense queries batch | 5.9 | 6.0 | 5.8 | 1.02 | 1.00 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.7 | 4.7 | 0.92 | 0.89 | yes |
| potion-base-2M dense queries single | 6.0 | 5.4 | 5.3 | 0.89 | 0.87 | yes |
| potion-base-2M dense docs single | 7.8 | 6.6 | 6.1 | 0.84 | 0.86 | yes |
| potion-base-8M dense queries flat | 12.1 | 10.4 | 10.1 | 0.86 | 0.93 | yes |
| potion-base-8M dense docs flat | 9.7 | 8.1 | 8.4 | 0.84 | 0.95 | yes |
| potion-base-8M dense queries batch | 16.9 | 14.3 | 14.1 | 0.85 | 1.02 | yes |
| potion-base-8M dense docs batch | 13.2 | 9.0 | 8.7 | 0.68 | 0.94 | yes |
| potion-base-8M dense queries single | 12.2 | 11.6 | 10.3 | 0.95 | 0.92 | yes |
| potion-base-8M dense docs single | 13.6 | 11.8 | 11.2 | 0.87 | 0.97 | yes |
| potion-base-32M dense queries flat | 18.2 | 16.8 | 16.0 | 0.93 | 0.94 | yes |
| potion-base-32M dense docs flat | 20.4 | 13.0 | 13.6 | 0.64 | 1.02 | yes |
| potion-base-32M dense queries batch | 25.3 | 23.7 | 23.0 | 0.93 | 1.05 | yes |
| potion-base-32M dense docs batch | 16.6 | 13.0 | 13.8 | 0.78 | 0.96 | yes |
| potion-base-32M dense queries single | 17.0 | 16.8 | 16.2 | 0.99 | 0.99 | yes |
| potion-base-32M dense docs single | 17.7 | 16.8 | 19.1 | 0.95 | 1.10 | yes |
| blink-8M-int8 dense queries flat | 9.6 | 7.7 | 7.8 | 0.80 | 0.82 | yes |
| blink-8M-int8 dense docs flat | 6.7 | 5.0 | 5.0 | 0.75 | 0.72 | yes |
| blink-8M-int8 dense queries batch | 12.6 | 11.9 | 11.9 | 0.94 | 0.94 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.2 | 5.2 | 0.77 | 0.76 | yes |
| blink-8M-int8 dense queries single | 10.2 | 7.8 | 7.8 | 0.77 | 0.77 | yes |
| blink-8M-int8 dense docs single | 9.8 | 7.0 | 7.0 | 0.71 | 0.71 | yes |
| potion-code-16M-v2 dense queries flat | 340.3 | 14.5 | 14.7 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense docs flat | 287.4 | 10.2 | 10.1 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense queries batch | 367.9 | 21.7 | 22.1 | 0.06 | 0.06 | yes |
| potion-code-16M-v2 dense docs batch | 284.2 | 10.5 | 10.3 | 0.04 | 0.03 | yes |
| potion-code-16M-v2 dense queries single | 313.0 | 15.6 | 16.2 | 0.05 | 0.05 | yes |
| potion-code-16M-v2 dense docs single | 365.3 | 14.8 | 15.4 | 0.04 | 0.04 | yes |
| blink-code-16M dense queries flat | 12.7 | 13.6 | 13.7 | 1.08 | 0.93 | yes |
| blink-code-16M dense docs flat | 11.0 | 11.8 | 12.1 | 1.08 | 1.08 | yes |
| blink-code-16M dense queries batch | 17.6 | 22.1 | 21.7 | 1.26 | 1.21 | yes |
| blink-code-16M dense docs batch | 11.5 | 11.9 | 12.3 | 1.04 | 1.04 | yes |
| blink-code-16M dense queries single | 14.1 | 14.5 | 15.8 | 1.03 | 1.07 | yes |
| blink-code-16M dense docs single | 15.5 | 16.4 | 18.3 | 1.06 | 1.06 | yes |
| blink-code-16M-int8 dense queries flat | 11.8 | 10.7 | 10.5 | 0.91 | 0.36 | yes |
| blink-code-16M-int8 dense docs flat | 9.8 | 8.1 | 8.3 | 0.83 | 0.32 | yes |
| blink-code-16M-int8 dense queries batch | 16.8 | 18.7 | 18.7 | 1.12 | 0.93 | yes |
| blink-code-16M-int8 dense docs batch | 12.0 | 8.5 | 8.4 | 0.71 | 0.79 | yes |
| blink-code-16M-int8 dense queries single | 13.9 | 11.9 | 12.0 | 0.86 | 0.86 | yes |
| blink-code-16M-int8 dense docs single | 14.5 | 11.6 | 11.9 | 0.80 | 0.79 | yes |
| potion-multilingual-128M dense queries flat | 378.2 | 161.0 | 172.4 | 0.43 | 0.33 | yes |
| potion-multilingual-128M dense docs flat | 141.9 | 63.2 | 62.8 | 0.45 | 0.26 | yes |
| potion-multilingual-128M dense queries batch | 374.5 | 169.7 | 175.9 | 0.45 | 0.25 | yes |
| potion-multilingual-128M dense docs batch | 142.8 | 64.4 | 63.8 | 0.45 | 0.44 | yes |
| potion-multilingual-128M dense queries single | 388.1 | 190.4 | 188.9 | 0.49 | 0.48 | yes |
| potion-multilingual-128M dense docs single | 172.2 | 91.5 | 89.1 | 0.53 | 0.52 | yes |
| shimmer query queries batch | 8.2 | 5.2 | 5.1 | 0.63 | 0.64 | no |
| shimmer query docs batch | 7.2 | 5.9 | 5.9 | 0.82 | 0.82 | no |
| shimmer query queries single | 18.1 | 5.5 | 5.5 | 0.30 | 0.30 | no |
| shimmer query docs single | 11.7 | 7.8 | 7.8 | 0.66 | 0.67 | no |
| shimmer document queries batch | 15.7 | 12.2 | 12.2 | 0.78 | 0.81 | no |
| shimmer document docs batch | 11.3 | 11.5 | 11.7 | 1.02 | 1.01 | no |
| shimmer document queries single | 57.0 | 13.4 | 13.4 | 0.24 | 0.23 | no |
| shimmer document docs single | 19.4 | 16.2 | 16.9 | 0.84 | 0.87 | no |
