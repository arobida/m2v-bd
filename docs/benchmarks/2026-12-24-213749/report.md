# Benchmark 2026-12-24 21:37:49

## Why it was run

Full benchmark of the committed optimizations (d121514), requested by the user

## What was measured

- Build: commit `d121514`, source `9004edbef353`
- Compared with: the run of 2026-12-24 21:26:06, source `aed85917b447`
- Machine load at the start: 2.3

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **potion-base-2M dense docs single**: 0.85 → 0.95 (slower by 12%)
- **blink-8M-int8 dense queries batch**: 1.31 → 1.16 (faster by 12%)

Source changed since the previous run: `word_piece.blood` was saved at 21:28:37, after that run started. The previous source was never committed, so the exact edit is unknown. Neither difference below shows evidence of an effect from it.

- **`potion-base-2M dense docs single` (0.85 → 0.95): no new slowdown.** Blood was flat (6.65 → 6.62 ms); Rust went from 7.83 to 6.96 ms, and it has alternated between about 7.0 and 7.8 ms over the last five runs. The slow Rust sample hid a real Blood slowdown in the previous run: 5.93 → 6.65 ms (12%) between 21:22 and 21:26, still present here.
- **`blink-8M-int8 dense queries batch` (1.31 → 1.16): not established as a code improvement.** Rust, whose code did not change, also got 20% faster (12.67 → 10.13 ms) after four steady runs, so the conditions changed for this task. Blood fell more (16.57 → 11.71 ms), but one run cannot separate that from the conditions.

Below the 10% threshold, but relevant to the previous run's changes (stack `[u32; 64]` path and harness chunks of 64):

- **The document slowdowns persist.** `blink-8M-int8 dense docs single` stayed at 0.79 (0.67–0.68 before those changes) and `docs batch` at 0.86 (0.73–0.74 before). Two runs agree, so this is not noise. `single` does not use the harness chunks, which points to the stack path; retrying texts that overflow 64 ids is the likely cause, not yet profiled.
- **`potion-base-2M dense queries batch` (1.11 → 1.22)** kept most of its gain from 1.51; the 0.5 ms increase in Blood is unexplained.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 35.8 | 9.9 | 9.9 | 0.28 | 0.27 | yes |
| One text, potion-base-8M | 41.1 | 9.8 | 9.7 | 0.24 | 0.23 | yes |
| One text, potion-base-32M | 80.4 | 16.5 | 16.5 | 0.21 | 0.20 | yes |
| One text, multilingual-128M | 1236.2 | 199.0 | 198.2 | 0.16 | 0.16 | yes |
| 100k queries to JSON, 2M | 244.7 | 80.0 | 79.0 | 0.33 | 0.32 | yes |
| 4k documents to JSON, 8M | 85.8 | 41.9 | 42.0 | 0.49 | 0.49 | yes |
| 4k code documents to JSON, code-16M-v2 | 414.4 | 119.7 | 122.2 | 0.29 | 0.29 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.7 | 5.4 | 5.4 | 0.94 | 0.94 | yes |
| potion-base-2M dense docs flat | 5.0 | 4.4 | 4.4 | 0.87 | 0.88 | yes |
| potion-base-2M dense queries batch | 5.9 | 7.2 | 6.7 | 1.22 | 1.11 | yes |
| potion-base-2M dense docs batch | 5.2 | 5.2 | 5.2 | 1.01 | 0.92 | yes |
| potion-base-2M dense queries single | 5.9 | 5.2 | 5.5 | 0.88 | 0.84 | yes |
| potion-base-2M dense docs single | 7.0 | 6.6 | 6.7 | 0.95 | 0.85 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.2 | 10.2 | 0.93 | 0.93 | yes |
| potion-base-8M dense docs flat | 8.6 | 8.4 | 8.4 | 0.97 | 0.96 | yes |
| potion-base-8M dense queries batch | 13.7 | 18.6 | 18.9 | 1.36 | 1.37 | yes |
| potion-base-8M dense docs batch | 9.1 | 9.2 | 9.1 | 1.01 | 1.05 | yes |
| potion-base-8M dense queries single | 11.0 | 10.9 | 11.1 | 0.99 | 0.96 | yes |
| potion-base-8M dense docs single | 11.3 | 11.8 | 11.9 | 1.04 | 0.99 | yes |
| potion-base-32M dense queries flat | 16.8 | 16.1 | 16.2 | 0.95 | 0.96 | yes |
| potion-base-32M dense docs flat | 13.1 | 13.4 | 13.5 | 1.02 | 1.03 | yes |
| potion-base-32M dense queries batch | 21.1 | 27.8 | 27.9 | 1.32 | 1.31 | yes |
| potion-base-32M dense docs batch | 14.0 | 14.4 | 14.4 | 1.03 | 1.02 | yes |
| potion-base-32M dense queries single | 16.1 | 16.7 | 17.1 | 1.04 | 1.01 | yes |
| potion-base-32M dense docs single | 17.1 | 19.5 | 19.8 | 1.14 | 1.11 | yes |
| blink-8M-int8 dense queries flat | 9.4 | 7.7 | 7.8 | 0.82 | 0.81 | yes |
| blink-8M-int8 dense docs flat | 6.7 | 5.0 | 5.1 | 0.74 | 0.76 | yes |
| blink-8M-int8 dense queries batch | 10.1 | 11.7 | 16.6 | 1.16 | 1.31 | yes |
| blink-8M-int8 dense docs batch | 6.7 | 5.8 | 5.8 | 0.86 | 0.86 | yes |
| blink-8M-int8 dense queries single | 10.0 | 8.6 | 8.7 | 0.85 | 0.85 | yes |
| blink-8M-int8 dense docs single | 9.7 | 7.6 | 7.8 | 0.79 | 0.79 | yes |
| potion-code-16M-v2 dense queries flat | 335.4 | 62.2 | 62.6 | 0.19 | 0.18 | yes |
| potion-code-16M-v2 dense docs flat | 280.5 | 54.9 | 56.8 | 0.20 | 0.20 | yes |
| potion-code-16M-v2 dense queries batch | 331.6 | 66.4 | 68.9 | 0.20 | 0.21 | yes |
| potion-code-16M-v2 dense docs batch | 287.0 | 57.2 | 56.6 | 0.20 | 0.20 | yes |
| potion-code-16M-v2 dense queries single | 316.0 | 70.5 | 70.7 | 0.22 | 0.23 | yes |
| potion-code-16M-v2 dense docs single | 365.2 | 77.0 | 77.8 | 0.21 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 373.3 | 168.3 | 170.1 | 0.45 | 0.47 | yes |
| potion-multilingual-128M dense docs flat | 141.6 | 65.1 | 65.1 | 0.46 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 363.0 | 174.2 | 175.9 | 0.48 | 0.48 | yes |
| potion-multilingual-128M dense docs batch | 141.6 | 64.8 | 67.0 | 0.46 | 0.47 | yes |
| potion-multilingual-128M dense queries single | 378.1 | 197.3 | 200.0 | 0.52 | 0.52 | yes |
| potion-multilingual-128M dense docs single | 167.2 | 91.6 | 93.3 | 0.55 | 0.54 | yes |
| shimmer query queries batch | 8.2 | 5.4 | 5.5 | 0.66 | 0.67 | no |
| shimmer query docs batch | 7.2 | 6.1 | 6.2 | 0.84 | 0.85 | no |
| shimmer query queries single | 17.9 | 5.5 | 5.6 | 0.30 | 0.31 | no |
| shimmer query docs single | 11.5 | 7.6 | 7.8 | 0.66 | 0.66 | no |
| shimmer document queries batch | 14.3 | 12.8 | 13.1 | 0.89 | 0.92 | no |
| shimmer document docs batch | 11.4 | 11.7 | 11.7 | 1.03 | 1.02 | no |
| shimmer document queries single | 56.7 | 13.6 | 13.6 | 0.24 | 0.24 | no |
| shimmer document docs single | 19.1 | 15.9 | 16.2 | 0.83 | 0.83 | no |
