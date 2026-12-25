# Benchmark 2026-12-25 02:14:18

## Why it was run

Check whether the slower multilingual encoding of the previous run repeats, now with cheaper trie lookups

## What was measured

- Build: commit `d073e48` plus uncommitted changes, source `b055172d3f48`
- Compared with: the run of 2026-12-25 02:09:52, source `4d1cd2f16a0b`
- Machine load at the start: 7.9

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **4k code documents to JSON, code-16M-v2**: 0.09 → 0.12 (slower by 37%)
- **One text, multilingual-128M**: 0.01 → 0.01 (slower by 34%)
- **One text, potion-base-8M**: 0.33 → 0.24 (faster by 30%)
- **blink-8M-int8 dense queries batch**: 0.70 → 0.90 (slower by 27%)
- **One text, potion-base-2M**: 0.37 → 0.28 (faster by 26%)
- **potion-code-16M-v2 dense queries batch**: 0.07 → 0.05 (faster by 25%)
- **potion-base-8M dense queries batch**: 1.02 → 0.78 (faster by 24%)
- **blink-8M-int8 dense docs flat**: 0.73 → 0.57 (faster by 22%)
- **shimmer query docs batch**: 0.79 → 0.67 (faster by 15%)
- **shimmer query queries batch**: 0.61 → 0.52 (faster by 15%)
- **100k queries to JSON, 2M**: 0.30 → 0.25 (faster by 14%)
- **potion-code-16M-v2 dense docs batch**: 0.04 → 0.03 (faster by 12%)
- **One text, potion-base-32M**: 0.23 → 0.20 (faster by 11%)
- **potion-multilingual-128M dense docs batch**: 0.45 → 0.40 (faster by 10%)
- **potion-base-8M dense queries flat**: 0.93 → 0.84 (faster by 10%)
- **potion-code-16M-v2 dense queries flat**: 0.04 → 0.04 (faster by 10%)
- **shimmer document queries batch**: 0.89 → 0.80 (faster by 10%)

The only code change since the previous run is in the Unigram trie: the offset of its labels is stored, and a node's child range is read with one bounds check. On a multilingual run of 24k documents that saved 6% of the instructions and about 2% of the cycles. It can only affect the multilingual rows.

**Does the slower multilingual encoding repeat?** Mostly not. Ratios before the vocab cache ([01:36 run](../2026-12-25-013617/report.md)), in the previous run and now:

| Multilingual encoding | Before | Previous | Now |
|---|---:|---:|---:|
| queries `flat` | 0.41 | 0.43 | 0.40 |
| docs `flat` | 0.40 | 0.45 | 0.41 |
| queries `batch` | 0.42 | 0.45 | 0.46 |
| docs `batch` | 0.39 | 0.45 | 0.40 |
| queries `single` | 0.45 | 0.48 | 0.44 |
| docs `single` | 0.47 | 0.53 | 0.52 |

Four of six are back within 2%. `queries batch` and `docs single` are still about 10% slower in both runs, so a small cost of the flat trie is not ruled out.

The other rows are noise, as their code did not change:

- **`One text, multilingual-128M`** took 13.4 ms, against 14.1 in the previous run; only Rust's time differed.
- **`4k code documents to JSON`** took 52.0 ms, against 58.0; again only Rust's time differed.
- **`One text` with the small models** is back where it was before the previous run.

**Output:** every dense result matches Rust exactly. Shimmer differs in the last digits, as in earlier runs.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 36.6 | 10.1 | 15.9 | 0.28 | 0.37 | yes |
| One text, potion-base-8M | 43.3 | 10.2 | 14.6 | 0.24 | 0.33 | yes |
| One text, potion-base-32M | 83.3 | 17.0 | 20.7 | 0.20 | 0.23 | yes |
| One text, multilingual-128M | 1253.6 | 13.4 | 14.1 | 0.01 | 0.01 | yes |
| 100k queries to JSON, 2M | 256.0 | 64.9 | 86.9 | 0.25 | 0.30 | yes |
| 4k documents to JSON, 8M | 89.7 | 44.1 | 48.5 | 0.49 | 0.47 | yes |
| 4k code documents to JSON, code-16M-v2 | 427.2 | 52.0 | 58.0 | 0.12 | 0.09 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 6.0 | 5.6 | 5.3 | 0.92 | 0.93 | yes |
| potion-base-2M dense docs flat | 5.4 | 4.6 | 4.5 | 0.85 | 0.88 | yes |
| potion-base-2M dense queries batch | 6.2 | 5.9 | 5.9 | 0.96 | 1.00 | yes |
| potion-base-2M dense docs batch | 5.3 | 4.8 | 4.7 | 0.89 | 0.90 | yes |
| potion-base-2M dense queries single | 6.2 | 5.4 | 5.3 | 0.86 | 0.88 | yes |
| potion-base-2M dense docs single | 7.4 | 6.4 | 6.1 | 0.86 | 0.86 | yes |
| potion-base-8M dense queries flat | 12.8 | 10.7 | 10.2 | 0.84 | 0.93 | yes |
| potion-base-8M dense docs flat | 9.9 | 8.6 | 9.0 | 0.87 | 0.91 | yes |
| potion-base-8M dense queries batch | 18.5 | 14.4 | 14.8 | 0.78 | 1.02 | yes |
| potion-base-8M dense docs batch | 9.5 | 8.8 | 9.0 | 0.92 | 0.94 | yes |
| potion-base-8M dense queries single | 11.2 | 10.3 | 11.3 | 0.92 | 0.93 | yes |
| potion-base-8M dense docs single | 11.6 | 11.2 | 12.6 | 0.97 | 0.94 | yes |
| potion-base-32M dense queries flat | 17.2 | 16.0 | 16.3 | 0.93 | 0.92 | yes |
| potion-base-32M dense docs flat | 13.3 | 13.6 | 14.1 | 1.02 | 1.01 | yes |
| potion-base-32M dense queries batch | 21.5 | 23.1 | 24.1 | 1.07 | 0.99 | yes |
| potion-base-32M dense docs batch | 14.6 | 13.9 | 14.8 | 0.95 | 0.96 | yes |
| potion-base-32M dense queries single | 17.7 | 16.4 | 17.7 | 0.93 | 1.00 | yes |
| potion-base-32M dense docs single | 18.2 | 20.1 | 21.4 | 1.10 | 1.10 | yes |
| blink-8M-int8 dense queries flat | 10.4 | 7.9 | 8.0 | 0.75 | 0.81 | yes |
| blink-8M-int8 dense docs flat | 9.1 | 5.2 | 5.2 | 0.57 | 0.73 | yes |
| blink-8M-int8 dense queries batch | 13.4 | 12.0 | 9.2 | 0.90 | 0.70 | yes |
| blink-8M-int8 dense docs batch | 7.5 | 5.2 | 5.3 | 0.70 | 0.77 | yes |
| blink-8M-int8 dense queries single | 10.4 | 7.9 | 8.8 | 0.76 | 0.80 | yes |
| blink-8M-int8 dense docs single | 10.7 | 7.2 | 7.4 | 0.67 | 0.70 | yes |
| potion-code-16M-v2 dense queries flat | 372.8 | 14.7 | 15.0 | 0.04 | 0.04 | yes |
| potion-code-16M-v2 dense docs flat | 323.5 | 10.3 | 10.4 | 0.03 | 0.04 | yes |
| potion-code-16M-v2 dense queries batch | 463.5 | 22.9 | 22.6 | 0.05 | 0.07 | yes |
| potion-code-16M-v2 dense docs batch | 334.5 | 10.6 | 10.5 | 0.03 | 0.04 | yes |
| potion-code-16M-v2 dense queries single | 329.3 | 17.2 | 15.9 | 0.05 | 0.05 | yes |
| potion-code-16M-v2 dense docs single | 377.5 | 15.8 | 14.9 | 0.04 | 0.04 | yes |
| potion-multilingual-128M dense queries flat | 411.3 | 162.7 | 164.6 | 0.40 | 0.43 | yes |
| potion-multilingual-128M dense docs flat | 174.1 | 70.9 | 64.5 | 0.41 | 0.45 | yes |
| potion-multilingual-128M dense queries batch | 393.7 | 181.4 | 171.0 | 0.46 | 0.45 | yes |
| potion-multilingual-128M dense docs batch | 158.2 | 63.3 | 65.3 | 0.40 | 0.45 | yes |
| potion-multilingual-128M dense queries single | 437.7 | 194.1 | 200.3 | 0.44 | 0.48 | yes |
| potion-multilingual-128M dense docs single | 187.5 | 97.0 | 93.4 | 0.52 | 0.53 | yes |
| shimmer query queries batch | 10.4 | 5.4 | 5.1 | 0.52 | 0.61 | no |
| shimmer query docs batch | 8.8 | 5.9 | 5.8 | 0.67 | 0.79 | no |
| shimmer query queries single | 19.2 | 5.9 | 5.5 | 0.31 | 0.30 | no |
| shimmer query docs single | 11.8 | 7.9 | 7.8 | 0.67 | 0.67 | no |
| shimmer document queries batch | 15.1 | 12.1 | 12.6 | 0.80 | 0.89 | no |
| shimmer document docs batch | 12.0 | 11.6 | 11.7 | 0.97 | 1.01 | no |
| shimmer document queries single | 58.4 | 13.6 | 13.4 | 0.23 | 0.23 | no |
| shimmer document docs single | 19.8 | 16.4 | 16.6 | 0.83 | 0.83 | no |
