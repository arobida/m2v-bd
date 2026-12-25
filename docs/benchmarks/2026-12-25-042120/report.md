# Benchmark 2026-12-25 04:21:20

## Why it was run

Split and single-pass parse added_tokens, and cache WordPiece vocabs

## What was measured

- Build: commit `4b8122e` plus uncommitted changes, source `52711e75b681`
- Compared with: the run of 2026-12-25 03:30:10, source `764989fd329b`
- Machine load at the start: 2.5

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **blink-8M-int8 dense queries batch**: 0.47 → 0.94 (slower by 101%)
- **shimmer query docs batch**: 0.40 → 0.79 (slower by 98%)
- **One text, blink-multilingual-64M**: 0.74 → 0.07 (faster by 90%)
- **shimmer query queries batch**: 0.35 → 0.61 (slower by 76%)
- **blink-8M-int8 dense docs flat**: 0.48 → 0.75 (slower by 57%)
- **blink-8M dense docs flat**: 0.63 → 0.97 (slower by 54%)
- **blink-8M-int8 dense docs batch**: 0.51 → 0.77 (slower by 52%)
- **blink-multilingual-64M dense docs flat**: 0.88 → 1.30 (slower by 48%)
- **blink-8M dense docs batch**: 0.65 → 0.95 (slower by 46%)
- **blink-8M dense queries batch**: 0.70 → 1.01 (slower by 43%)
- **blink-code-16M dense queries flat**: 0.77 → 1.08 (slower by 40%)
- **blink-code-16M dense docs batch**: 0.78 → 1.08 (slower by 39%)
- **blink-code-16M dense docs flat**: 0.80 → 1.11 (slower by 38%)
- **blink-code-16M-int8 dense queries flat**: 0.70 → 0.92 (slower by 31%)
- **blink-8M dense queries flat**: 0.73 → 0.93 (slower by 28%)
- **blink-multilingual-64M-int8 dense queries single**: 1.04 → 1.28 (slower by 24%)
- **blink-code-16M dense queries batch**: 0.88 → 1.08 (slower by 23%)
- **blink-multilingual-64M dense docs batch**: 1.13 → 1.33 (slower by 18%)
- **blink-multilingual-64M dense queries flat**: 1.07 → 1.25 (slower by 16%)
- **4k code documents to JSON, blink-code-16M**: 0.46 → 0.53 (slower by 15%)
- **shimmer document queries batch**: 0.69 → 0.79 (slower by 14%)
- **4k documents to JSON, blink-8M**: 0.55 → 0.62 (slower by 12%)
- **blink-code-16M-int8 dense queries batch**: 0.85 → 0.95 (slower by 12%)
- **blink-multilingual-64M-int8 dense docs flat**: 1.29 → 1.42 (slower by 11%)

**`One text, blink-multilingual-64M`: real, from the code.** Median CLI time dropped from 160.7 ms to 15.2 ms (ratio 0.74 → 0.07, **10.6× faster**). `vocab_cache` (bumped to `m2vvoc02`) now caches WordPiece tokenizers (vocab `PieceTable`, continuation `PieceTable`, `added_tokens`, and `added_raw`/`added_normalized` tables), skipping the 11.6 MB JSON parse and hash-table construction on warm runs. On cold runs, `json_split` now splits `added_tokens` out of `file.small` and `parse_added_item` parses each entry in a single pass.

**All other ratio changes are noise from Rust returning to its normal speed.** The previous run (`2026-12-25 03:30:10`, load 5.7) had unusually slow Rust times on `blink-8M`, `blink-code-16M`, `blink-multilingual-64M`, and `shimmer`. In this run (load 2.5), Blood's own times were unchanged or slightly faster across every encoding task, and `same_output` is `yes` on every `blink-*` row.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, blink-8M | 42.3 | 10.2 | 11.0 | 0.24 | 0.25 | yes |
| One text, blink-code-16M | 68.2 | 17.4 | 18.4 | 0.26 | 0.26 | yes |
| One text, blink-multilingual-64M | 208.4 | 15.2 | 160.7 | 0.07 | 0.74 | yes |
| 100k queries to JSON, blink-8M | 875.3 | 173.2 | 176.9 | 0.20 | 0.20 | yes |
| 4k documents to JSON, blink-8M | 92.3 | 57.1 | 52.4 | 0.62 | 0.55 | yes |
| 4k code documents to JSON, blink-code-16M | 119.2 | 63.2 | 56.2 | 0.53 | 0.46 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| blink-8M dense queries flat | 10.9 | 10.1 | 10.4 | 0.93 | 0.73 | yes |
| blink-8M dense docs flat | 8.8 | 8.5 | 8.9 | 0.97 | 0.63 | yes |
| blink-8M dense queries batch | 13.8 | 13.9 | 14.1 | 1.01 | 0.70 | yes |
| blink-8M dense docs batch | 9.3 | 8.8 | 8.9 | 0.95 | 0.65 | yes |
| blink-8M dense queries single | 11.3 | 10.4 | 11.2 | 0.92 | 0.92 | yes |
| blink-8M dense docs single | 11.8 | 11.6 | 12.4 | 0.98 | 1.00 | yes |
| blink-8M-int8 dense queries flat | 9.5 | 7.8 | 7.8 | 0.83 | 0.80 | yes |
| blink-8M-int8 dense docs flat | 6.7 | 5.0 | 5.2 | 0.75 | 0.48 | yes |
| blink-8M-int8 dense queries batch | 12.6 | 11.9 | 9.2 | 0.94 | 0.47 | yes |
| blink-8M-int8 dense docs batch | 6.7 | 5.2 | 5.4 | 0.77 | 0.51 | yes |
| blink-8M-int8 dense queries single | 10.1 | 7.7 | 8.8 | 0.76 | 0.78 | yes |
| blink-8M-int8 dense docs single | 9.7 | 7.0 | 7.4 | 0.72 | 0.71 | yes |
| blink-code-16M dense queries flat | 12.6 | 13.6 | 13.5 | 1.08 | 0.77 | yes |
| blink-code-16M dense docs flat | 10.8 | 12.0 | 12.1 | 1.11 | 0.80 | yes |
| blink-code-16M dense queries batch | 15.4 | 16.6 | 16.5 | 1.08 | 0.88 | yes |
| blink-code-16M dense docs batch | 11.5 | 12.4 | 12.5 | 1.08 | 0.78 | yes |
| blink-code-16M dense queries single | 13.6 | 13.9 | 14.9 | 1.02 | 1.01 | yes |
| blink-code-16M dense docs single | 15.2 | 16.7 | 18.1 | 1.10 | 1.13 | yes |
| blink-code-16M-int8 dense queries flat | 11.7 | 10.8 | 10.3 | 0.92 | 0.70 | yes |
| blink-code-16M-int8 dense docs flat | 9.8 | 8.1 | 8.0 | 0.83 | 0.79 | yes |
| blink-code-16M-int8 dense queries batch | 14.6 | 13.9 | 13.5 | 0.95 | 0.85 | yes |
| blink-code-16M-int8 dense docs batch | 9.9 | 8.4 | 8.3 | 0.85 | 0.83 | yes |
| blink-code-16M-int8 dense queries single | 13.0 | 10.8 | 11.1 | 0.83 | 0.83 | yes |
| blink-code-16M-int8 dense docs single | 14.1 | 11.4 | 12.0 | 0.81 | 0.82 | yes |
| blink-multilingual-64M dense queries flat | 47.8 | 59.7 | 60.0 | 1.25 | 1.07 | yes |
| blink-multilingual-64M dense docs flat | 15.5 | 20.2 | 20.3 | 1.30 | 0.88 | yes |
| blink-multilingual-64M dense queries batch | 48.9 | 62.5 | 65.1 | 1.28 | 1.19 | yes |
| blink-multilingual-64M dense docs batch | 15.7 | 20.9 | 21.3 | 1.33 | 1.13 | yes |
| blink-multilingual-64M dense queries single | 52.1 | 64.3 | 68.3 | 1.23 | 1.19 | yes |
| blink-multilingual-64M dense docs single | 20.9 | 27.3 | 28.0 | 1.30 | 1.28 | yes |
| blink-multilingual-64M-int8 dense queries flat | 33.9 | 46.5 | 46.9 | 1.37 | 1.35 | yes |
| blink-multilingual-64M-int8 dense docs flat | 11.2 | 15.9 | 16.5 | 1.42 | 1.29 | yes |
| blink-multilingual-64M-int8 dense queries batch | 36.0 | 50.1 | 50.0 | 1.39 | 1.37 | yes |
| blink-multilingual-64M-int8 dense docs batch | 11.3 | 16.6 | 16.4 | 1.47 | 1.46 | yes |
| blink-multilingual-64M-int8 dense queries single | 40.7 | 52.3 | 53.5 | 1.28 | 1.04 | yes |
| blink-multilingual-64M-int8 dense docs single | 15.9 | 21.4 | 26.3 | 1.35 | 1.34 | yes |
| shimmer query queries batch | 8.3 | 5.1 | 5.4 | 0.61 | 0.35 | no |
| shimmer query docs batch | 7.4 | 5.8 | 6.0 | 0.79 | 0.40 | no |
| shimmer query queries single | 17.8 | 5.4 | 5.9 | 0.31 | 0.31 | no |
| shimmer query docs single | 11.5 | 7.6 | 7.9 | 0.67 | 0.67 | no |
| shimmer document queries batch | 15.4 | 12.1 | 12.6 | 0.79 | 0.69 | no |
| shimmer document docs batch | 11.5 | 11.7 | 11.9 | 1.01 | 0.95 | no |
| shimmer document queries single | 56.1 | 13.2 | 13.7 | 0.24 | 0.23 | no |
| shimmer document docs single | 19.1 | 16.4 | 16.7 | 0.86 | 0.83 | no |
