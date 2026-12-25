# Benchmark 2026-12-25 03:30:10

## Why it was run

Measure hashing non-ASCII words and added tokens and classifying characters by table, meant to speed up blink-multilingual-64M.

## What was measured

- Build: commit `8142790` plus uncommitted changes, source `764989fd329b`
- Compared with: the run of 2026-12-25 03:19:14, source `bb595dbb743a`
- Machine load at the start: 5.7

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **blink-multilingual-64M dense docs flat**: 3.12 → 0.88 (faster by 72%)
- **blink-multilingual-64M-int8 dense queries single**: 3.58 → 1.04 (faster by 71%)
- **blink-multilingual-64M-int8 dense docs flat**: 4.00 → 1.29 (faster by 68%)
- **blink-multilingual-64M-int8 dense docs single**: 4.08 → 1.34 (faster by 67%)
- **blink-multilingual-64M dense docs batch**: 3.11 → 1.13 (faster by 64%)
- **blink-multilingual-64M-int8 dense docs batch**: 4.01 → 1.46 (faster by 63%)
- **blink-multilingual-64M dense docs single**: 3.34 → 1.28 (faster by 62%)
- **blink-multilingual-64M-int8 dense queries flat**: 3.48 → 1.35 (faster by 61%)
- **blink-multilingual-64M-int8 dense queries batch**: 3.44 → 1.37 (faster by 60%)
- **blink-multilingual-64M dense queries single**: 3.00 → 1.19 (faster by 60%)
- **blink-multilingual-64M dense queries flat**: 2.70 → 1.07 (faster by 60%)
- **blink-multilingual-64M dense queries batch**: 2.72 → 1.19 (faster by 56%)
- **shimmer query docs batch**: 0.81 → 0.40 (faster by 51%)
- **blink-8M-int8 dense queries batch**: 0.93 → 0.47 (faster by 50%)
- **shimmer query queries batch**: 0.63 → 0.35 (faster by 45%)
- **blink-8M dense docs flat**: 0.97 → 0.63 (faster by 35%)
- **blink-8M-int8 dense docs batch**: 0.78 → 0.51 (faster by 35%)
- **blink-8M-int8 dense docs flat**: 0.73 → 0.48 (faster by 34%)
- **blink-8M dense docs batch**: 0.95 → 0.65 (faster by 31%)
- **blink-8M dense queries batch**: 1.00 → 0.70 (faster by 30%)
- **blink-code-16M dense queries flat**: 1.07 → 0.77 (faster by 28%)
- **blink-code-16M dense docs batch**: 1.06 → 0.78 (faster by 27%)
- **blink-code-16M dense docs flat**: 1.09 → 0.80 (faster by 26%)
- **4k code documents to JSON, blink-code-16M**: 0.62 → 0.46 (faster by 25%)
- **blink-code-16M-int8 dense queries flat**: 0.91 → 0.70 (faster by 23%)
- **4k documents to JSON, blink-8M**: 0.71 → 0.55 (faster by 22%)
- **blink-8M dense queries flat**: 0.92 → 0.73 (faster by 21%)
- **blink-code-16M dense queries batch**: 1.09 → 0.88 (faster by 20%)
- **100k queries to JSON, blink-8M**: 0.24 → 0.20 (faster by 18%)
- **shimmer document queries batch**: 0.81 → 0.69 (faster by 15%)
- **blink-code-16M-int8 dense queries batch**: 0.98 → 0.85 (faster by 13%)

**`blink-multilingual-64M` and `-int8`: real, from the code.** Blood takes 50–63% less time in all twelve rows. Three changes, each checked with cycle counts of `docs single` (before 227 million per pass, after 84, Rust 70):

- `word_to_ids` finds pieces in the hash tables, through `PieceTable.longest`, instead of by binary search.
- `normalize` and `word_piece_span` read a character's class from one table, `CharClasses`, instead of searching the Unicode ranges several times.
- `split_added` looks up added tokens in a hash table. This model has 30,002 of them, and the sorted list was searched at nearly every character that is not ASCII.

**The new multilingual ratios flatter Blood.** Rust, whose code did not change, was slower in this run, for example 23.1 ms against 15.4 in `docs flat`. Against Rust's times from the previous run, Blood is still 1.26–1.37 times slower with the F32 model and 1.32–1.67 with the int8 one. The 0.88 in `docs flat` is not a win.

**Every other ratio that moved is noise.** The `blink-8M`, `blink-code-16M` and `shimmer` gains in the `flat` and `batch` modes are mostly Rust being slow in this run. Blood's own times there mostly moved by 6% or less; in `blink-8M-int8` `queries batch` it went from 11.9 to 9.2 ms, which no change explains. The `single` modes took Blood up to 13% more time, and Rust up to 10% more; cycle counts of `blink-code-16M` and `blink-8M` showed no consistent change.

**Command line:** one text takes 0.8–8.4 ms more than in the previous run. Rust slowed by a similar share, so the ratios barely moved, but building the new tables may account for some of it. `blink-multilingual-64M` uses 1.4 MB more memory. `4k code documents to JSON, blink-code-16M` is back from its one-off 71.8 to 56.2 ms.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, blink-8M | 43.4 | 11.0 | 10.2 | 0.25 | 0.24 | yes |
| One text, blink-code-16M | 71.3 | 18.4 | 17.2 | 0.26 | 0.25 | yes |
| One text, blink-multilingual-64M | 216.6 | 160.7 | 152.3 | 0.74 | 0.74 | yes |
| 100k queries to JSON, blink-8M | 891.2 | 176.9 | 210.0 | 0.20 | 0.24 | yes |
| 4k documents to JSON, blink-8M | 95.2 | 52.4 | 64.7 | 0.55 | 0.71 | yes |
| 4k code documents to JSON, blink-code-16M | 121.5 | 56.2 | 71.8 | 0.46 | 0.62 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| blink-8M dense queries flat | 14.3 | 10.4 | 10.1 | 0.73 | 0.92 | yes |
| blink-8M dense docs flat | 14.0 | 8.9 | 8.5 | 0.63 | 0.97 | yes |
| blink-8M dense queries batch | 20.1 | 14.1 | 13.8 | 0.70 | 1.00 | yes |
| blink-8M dense docs batch | 13.7 | 8.9 | 8.8 | 0.65 | 0.95 | yes |
| blink-8M dense queries single | 12.2 | 11.2 | 10.3 | 0.92 | 0.92 | yes |
| blink-8M dense docs single | 12.4 | 12.4 | 11.5 | 1.00 | 0.98 | yes |
| blink-8M-int8 dense queries flat | 9.7 | 7.8 | 7.8 | 0.80 | 0.83 | yes |
| blink-8M-int8 dense docs flat | 10.8 | 5.2 | 4.9 | 0.48 | 0.73 | yes |
| blink-8M-int8 dense queries batch | 19.8 | 9.2 | 11.9 | 0.47 | 0.93 | yes |
| blink-8M-int8 dense docs batch | 10.7 | 5.4 | 5.2 | 0.51 | 0.78 | yes |
| blink-8M-int8 dense queries single | 11.2 | 8.8 | 7.8 | 0.78 | 0.76 | yes |
| blink-8M-int8 dense docs single | 10.4 | 7.4 | 6.9 | 0.71 | 0.71 | yes |
| blink-code-16M dense queries flat | 17.5 | 13.5 | 13.4 | 0.77 | 1.07 | yes |
| blink-code-16M dense docs flat | 15.1 | 12.1 | 11.8 | 0.80 | 1.09 | yes |
| blink-code-16M dense queries batch | 18.8 | 16.5 | 16.5 | 0.88 | 1.09 | yes |
| blink-code-16M dense docs batch | 16.1 | 12.5 | 12.1 | 0.78 | 1.06 | yes |
| blink-code-16M dense queries single | 14.8 | 14.9 | 14.3 | 1.01 | 1.05 | yes |
| blink-code-16M dense docs single | 16.0 | 18.1 | 16.6 | 1.13 | 1.08 | yes |
| blink-code-16M-int8 dense queries flat | 14.8 | 10.3 | 10.6 | 0.70 | 0.91 | yes |
| blink-code-16M-int8 dense docs flat | 10.2 | 8.0 | 7.9 | 0.79 | 0.81 | yes |
| blink-code-16M-int8 dense queries batch | 15.9 | 13.5 | 14.2 | 0.85 | 0.98 | yes |
| blink-code-16M-int8 dense docs batch | 10.0 | 8.3 | 8.2 | 0.83 | 0.83 | yes |
| blink-code-16M-int8 dense queries single | 13.4 | 11.1 | 11.1 | 0.83 | 0.86 | yes |
| blink-code-16M-int8 dense docs single | 14.6 | 12.0 | 11.1 | 0.82 | 0.79 | yes |
| blink-multilingual-64M dense queries flat | 55.8 | 60.0 | 128.4 | 1.07 | 2.70 | yes |
| blink-multilingual-64M dense docs flat | 23.1 | 20.3 | 48.0 | 0.88 | 3.12 | yes |
| blink-multilingual-64M dense queries batch | 54.6 | 65.1 | 130.9 | 1.19 | 2.72 | yes |
| blink-multilingual-64M dense docs batch | 18.8 | 21.3 | 48.5 | 1.13 | 3.11 | yes |
| blink-multilingual-64M dense queries single | 57.4 | 68.3 | 155.5 | 1.19 | 3.00 | yes |
| blink-multilingual-64M dense docs single | 22.0 | 28.0 | 69.2 | 1.28 | 3.34 | yes |
| blink-multilingual-64M-int8 dense queries flat | 34.8 | 46.9 | 119.7 | 1.35 | 3.48 | yes |
| blink-multilingual-64M-int8 dense docs flat | 12.8 | 16.5 | 44.0 | 1.29 | 4.00 | yes |
| blink-multilingual-64M-int8 dense queries batch | 36.6 | 50.0 | 122.1 | 1.37 | 3.44 | yes |
| blink-multilingual-64M-int8 dense docs batch | 11.2 | 16.4 | 44.5 | 1.46 | 4.01 | yes |
| blink-multilingual-64M-int8 dense queries single | 51.7 | 53.5 | 145.0 | 1.04 | 3.58 | yes |
| blink-multilingual-64M-int8 dense docs single | 19.6 | 26.3 | 64.4 | 1.34 | 4.08 | yes |
| shimmer query queries batch | 15.5 | 5.4 | 5.1 | 0.35 | 0.63 | no |
| shimmer query docs batch | 15.1 | 6.0 | 5.8 | 0.40 | 0.81 | no |
| shimmer query queries single | 18.8 | 5.9 | 5.4 | 0.31 | 0.30 | no |
| shimmer query docs single | 11.8 | 7.9 | 7.6 | 0.67 | 0.66 | no |
| shimmer document queries batch | 18.2 | 12.6 | 12.2 | 0.69 | 0.81 | no |
| shimmer document docs batch | 12.5 | 11.9 | 11.6 | 0.95 | 1.02 | no |
| shimmer document queries single | 60.0 | 13.7 | 13.2 | 0.23 | 0.23 | no |
| shimmer document docs single | 20.1 | 16.7 | 15.9 | 0.83 | 0.83 | no |
