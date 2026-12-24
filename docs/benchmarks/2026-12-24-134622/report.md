# Benchmark 2026-12-24 13:46:22

## Why it was run

Confirm that putting the `encode` command back on its single pass (embed and write JSON together) undoes the small slowdown of the previous run. `encode_batch` stays as a library function.

## What was measured

- Build: commit `f2295ff` plus uncommitted changes, source `5472502b1408`
- Compared with: the run of 2026-12-24 13:22:21, source `99a41d22caf8`
- Machine load at the start: 5.8

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **potion-multilingual-128M dense docs batch**: 0.44 → 0.61 (slower by 37%)
- **potion-base-2M dense docs batch**: 0.87 → 0.69 (faster by 20%)
- **blink-8M-int8 dense docs batch**: 0.76 → 0.63 (faster by 16%)
- **potion-base-2M dense queries single**: 1.00 → 1.13 (slower by 13%)
- **potion-base-2M dense queries batch**: 1.50 → 1.32 (faster by 12%)

**All five are most likely noise.** They time `encode` called once per text, and that code is identical in both builds: only `main.blood` changed, which the encoding tests do not use.

- **potion-base-2M and blink-8M-int8 docs batch:** Blood did not get faster. Rust was slower this time (5.4 → 7.6 ms and 6.9 → 9.5 ms).
- **multilingual docs batch:** Blood took 91.6 ms instead of 67.5. This is the largest swing; if it shows up again in the next run, it needs a closer look.
- **potion-base-2M queries:** passes of 6–9 ms, where a difference of 1 ms is already more than 10%.

**What the single pass changed**

- 100k queries to JSON went from 124.9 to 117.6 ms (0.49 → 0.47). That is under the 10% limit, but it agrees with the direct comparison of the two builds the same day (118 → 113 ms). It is still above the 0.45 of the 11:02 run, so this run alone does not prove the slowdown is fully undone.
- The other command-line tasks did not change beyond noise.
- `encode_batch` is still measured by the `flat` rows and is now only for programs that use this package as a library.

**Output:** every dense result matches Rust exactly. Shimmer differs in the last digits because Blood's f32 `pow` rounds differently (at most 4 ulp).

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 37.4 | 15.7 | 15.9 | 0.42 | 0.42 | yes |
| One text, potion-base-8M | 43.7 | 18.5 | 18.7 | 0.42 | 0.43 | yes |
| One text, potion-base-32M | 86.0 | 44.4 | 44.5 | 0.52 | 0.52 | yes |
| One text, multilingual-128M | 1360.6 | 404.6 | 410.3 | 0.30 | 0.30 | yes |
| 100k queries to JSON, 2M | 250.9 | 117.6 | 124.9 | 0.47 | 0.49 | yes |
| 4k documents to JSON, 8M | 89.2 | 54.6 | 55.5 | 0.61 | 0.61 | yes |
| 4k code documents to JSON, code-16M-v2 | 451.4 | 113.5 | 116.9 | 0.25 | 0.25 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.9 | 5.4 | 5.5 | 0.92 | 0.88 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.88 | 0.86 | yes |
| potion-base-2M dense queries batch | 6.0 | 7.9 | 9.2 | 1.32 | 1.50 | yes |
| potion-base-2M dense docs batch | 7.6 | 5.3 | 4.7 | 0.69 | 0.87 | yes |
| potion-base-2M dense queries single | 6.3 | 7.1 | 6.2 | 1.13 | 1.00 | yes |
| potion-base-2M dense docs single | 7.1 | 6.2 | 6.3 | 0.87 | 0.88 | yes |
| potion-base-8M dense queries flat | 11.9 | 10.3 | 10.3 | 0.87 | 0.93 | yes |
| potion-base-8M dense docs flat | 11.6 | 11.4 | 8.5 | 0.98 | 0.95 | yes |
| potion-base-8M dense queries batch | 15.9 | 22.1 | 20.3 | 1.39 | 1.38 | yes |
| potion-base-8M dense docs batch | 10.4 | 9.2 | 8.6 | 0.89 | 0.92 | yes |
| potion-base-8M dense queries single | 12.0 | 13.3 | 12.8 | 1.11 | 1.10 | yes |
| potion-base-8M dense docs single | 11.9 | 11.4 | 12.2 | 0.96 | 0.99 | yes |
| potion-base-32M dense queries flat | 18.3 | 17.1 | 16.3 | 0.94 | 0.93 | yes |
| potion-base-32M dense docs flat | 14.0 | 13.9 | 13.8 | 1.00 | 1.00 | yes |
| potion-base-32M dense queries batch | 22.7 | 30.0 | 30.4 | 1.32 | 1.37 | yes |
| potion-base-32M dense docs batch | 14.9 | 14.1 | 13.7 | 0.94 | 0.95 | yes |
| potion-base-32M dense queries single | 17.0 | 18.9 | 19.9 | 1.11 | 1.11 | yes |
| potion-base-32M dense docs single | 18.2 | 19.9 | 20.0 | 1.09 | 1.06 | yes |
| blink-8M-int8 dense queries flat | 9.8 | 7.9 | 7.6 | 0.81 | 0.77 | yes |
| blink-8M-int8 dense docs flat | 7.0 | 5.1 | 5.2 | 0.73 | 0.75 | yes |
| blink-8M-int8 dense queries batch | 14.2 | 18.2 | 17.7 | 1.29 | 1.35 | yes |
| blink-8M-int8 dense docs batch | 9.5 | 6.0 | 5.2 | 0.63 | 0.76 | yes |
| blink-8M-int8 dense queries single | 11.2 | 10.7 | 10.0 | 0.95 | 0.91 | yes |
| blink-8M-int8 dense docs single | 10.3 | 7.0 | 7.1 | 0.68 | 0.71 | yes |
| potion-code-16M-v2 dense queries flat | 364.1 | 67.3 | 63.9 | 0.18 | 0.19 | yes |
| potion-code-16M-v2 dense docs flat | 293.0 | 56.8 | 56.8 | 0.19 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 332.2 | 71.1 | 72.0 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs batch | 286.1 | 57.2 | 58.0 | 0.20 | 0.19 | yes |
| potion-code-16M-v2 dense queries single | 316.2 | 71.1 | 73.9 | 0.22 | 0.23 | yes |
| potion-code-16M-v2 dense docs single | 373.0 | 78.6 | 81.0 | 0.21 | 0.22 | yes |
| potion-multilingual-128M dense queries flat | 381.1 | 172.0 | 181.6 | 0.45 | 0.47 | yes |
| potion-multilingual-128M dense docs flat | 143.6 | 66.6 | 67.9 | 0.46 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 379.4 | 178.8 | 187.2 | 0.47 | 0.48 | yes |
| potion-multilingual-128M dense docs batch | 150.7 | 91.6 | 67.5 | 0.61 | 0.44 | yes |
| potion-multilingual-128M dense queries single | 435.0 | 229.8 | 225.6 | 0.53 | 0.52 | yes |
| potion-multilingual-128M dense docs single | 191.2 | 104.9 | 103.9 | 0.55 | 0.56 | yes |
| shimmer query queries batch | 8.4 | 8.2 | 8.4 | 0.97 | 1.01 | no |
| shimmer query docs batch | 7.7 | 8.4 | 8.1 | 1.10 | 1.06 | no |
| shimmer query queries single | 18.9 | 7.1 | 7.0 | 0.37 | 0.37 | no |
| shimmer query docs single | 11.9 | 11.2 | 10.8 | 0.94 | 0.91 | no |
| shimmer document queries batch | 14.6 | 22.7 | 22.9 | 1.56 | 1.50 | no |
| shimmer document docs batch | 11.7 | 16.7 | 17.3 | 1.43 | 1.47 | no |
| shimmer document queries single | 60.1 | 24.8 | 23.6 | 0.41 | 0.40 | no |
| shimmer document docs single | 20.2 | 25.0 | 25.3 | 1.24 | 1.28 | no |
