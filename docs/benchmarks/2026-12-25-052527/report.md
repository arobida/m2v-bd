# Benchmark 2026-12-25 05:25:27

## Why it was run

measure the WordPiece piece-length filter and the one-pass non-ASCII word path

## What was measured

- Build: commit `0ff1df0` plus uncommitted changes, source `e9eca0fd1cea`
- Compared with: the run of 2026-12-25 04:21:20, source `52711e75b681`
- Machine load at the start: 6.5

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **blink-multilingual-64M-int8 dense queries flat**: 1.37 → 0.97 (faster by 30%)
- **blink-multilingual-64M-int8 dense docs batch**: 1.47 → 1.04 (faster by 29%)
- **blink-multilingual-64M-int8 dense docs flat**: 1.42 → 1.04 (faster by 27%)
- **blink-multilingual-64M-int8 dense queries batch**: 1.39 → 1.02 (faster by 27%)
- **blink-multilingual-64M-int8 dense docs single**: 1.35 → 1.00 (faster by 26%)
- **blink-multilingual-64M-int8 dense queries single**: 1.28 → 0.95 (faster by 26%)
- **blink-multilingual-64M dense docs flat**: 1.30 → 1.01 (faster by 23%)
- **blink-multilingual-64M dense docs batch**: 1.33 → 1.04 (faster by 22%)
- **blink-multilingual-64M dense docs single**: 1.30 → 1.03 (faster by 21%)
- **blink-multilingual-64M dense queries flat**: 1.25 → 0.99 (faster by 21%)
- **blink-multilingual-64M dense queries batch**: 1.28 → 1.01 (faster by 21%)
- **blink-multilingual-64M dense queries single**: 1.23 → 0.99 (faster by 20%)
- **4k code documents to JSON, blink-code-16M**: 0.53 → 0.43 (faster by 19%)
- **4k documents to JSON, blink-8M**: 0.62 → 0.51 (faster by 18%)

**All `blink-multilingual-64M` encoding rows: real, from the code.** Two changes in `word_piece.blood`, checked by timing builds with and without them on the same texts:

- `PieceTable.lens` records which piece lengths exist for the first 4 bytes of a piece, so `longest_packed` looks up only those instead of every length from 16 bytes down. This gave most of the gain: about 20% less time on the int8 model.
- `word_piece_word` cleans, lowercases and splits non-ASCII words in one pass, and looks a word up in the text itself unless normalizing changed it. Before, each span was copied to a `Vec<u32>`, normalized into another, then copied to a `str`. This gave another 3-10%. It applies only without `strip_accents`; other models still take the old path.

**`4k code documents to JSON, blink-code-16M` and `4k documents to JSON, blink-8M`: noise.** Running the old and new command-line tools alternately (15 counted runs each, on the similar `single` document texts) gave 1.00 and 0.96 times the old time. The same test on `blink-multilingual-64M` gave 0.97: start-up, JSON output and threads hide most of the encoding gain there.

The shimmer rows did not match Rust's output in the previous run either; the old and new builds give the same shimmer checksums.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, blink-8M | 42.5 | 10.3 | 10.2 | 0.24 | 0.24 | yes |
| One text, blink-code-16M | 69.1 | 17.6 | 17.4 | 0.26 | 0.26 | yes |
| One text, blink-multilingual-64M | 212.9 | 15.5 | 15.2 | 0.07 | 0.07 | yes |
| 100k queries to JSON, blink-8M | 874.4 | 158.1 | 173.2 | 0.18 | 0.20 | yes |
| 4k documents to JSON, blink-8M | 91.7 | 46.3 | 57.1 | 0.51 | 0.62 | yes |
| 4k code documents to JSON, blink-code-16M | 118.7 | 50.8 | 63.2 | 0.43 | 0.53 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| blink-8M dense queries flat | 11.0 | 10.3 | 10.1 | 0.94 | 0.93 | yes |
| blink-8M dense docs flat | 8.9 | 8.5 | 8.5 | 0.96 | 0.97 | yes |
| blink-8M dense queries batch | 14.0 | 14.3 | 13.9 | 1.02 | 1.01 | yes |
| blink-8M dense docs batch | 9.5 | 8.9 | 8.8 | 0.93 | 0.95 | yes |
| blink-8M dense queries single | 12.1 | 10.9 | 10.4 | 0.91 | 0.92 | yes |
| blink-8M dense docs single | 13.3 | 13.7 | 11.6 | 1.02 | 0.98 | yes |
| blink-8M-int8 dense queries flat | 9.5 | 8.1 | 7.8 | 0.84 | 0.83 | yes |
| blink-8M-int8 dense docs flat | 6.9 | 4.9 | 5.0 | 0.72 | 0.75 | yes |
| blink-8M-int8 dense queries batch | 13.0 | 12.1 | 11.9 | 0.93 | 0.94 | yes |
| blink-8M-int8 dense docs batch | 6.8 | 5.2 | 5.2 | 0.75 | 0.77 | yes |
| blink-8M-int8 dense queries single | 10.5 | 8.1 | 7.7 | 0.77 | 0.76 | yes |
| blink-8M-int8 dense docs single | 9.8 | 6.9 | 7.0 | 0.70 | 0.72 | yes |
| blink-code-16M dense queries flat | 12.6 | 13.1 | 13.6 | 1.04 | 1.08 | yes |
| blink-code-16M dense docs flat | 11.0 | 11.4 | 12.0 | 1.04 | 1.11 | yes |
| blink-code-16M dense queries batch | 15.5 | 16.2 | 16.6 | 1.05 | 1.08 | yes |
| blink-code-16M dense docs batch | 11.5 | 11.7 | 12.4 | 1.01 | 1.08 | yes |
| blink-code-16M dense queries single | 14.1 | 14.2 | 13.9 | 1.01 | 1.02 | yes |
| blink-code-16M dense docs single | 15.5 | 16.1 | 16.7 | 1.04 | 1.10 | yes |
| blink-code-16M-int8 dense queries flat | 11.9 | 10.3 | 10.8 | 0.86 | 0.92 | yes |
| blink-code-16M-int8 dense docs flat | 10.1 | 7.7 | 8.1 | 0.76 | 0.83 | yes |
| blink-code-16M-int8 dense queries batch | 14.9 | 13.9 | 13.9 | 0.93 | 0.95 | yes |
| blink-code-16M-int8 dense docs batch | 10.1 | 8.0 | 8.4 | 0.79 | 0.85 | yes |
| blink-code-16M-int8 dense queries single | 13.4 | 11.1 | 10.8 | 0.83 | 0.83 | yes |
| blink-code-16M-int8 dense docs single | 14.3 | 10.8 | 11.4 | 0.75 | 0.81 | yes |
| blink-multilingual-64M dense queries flat | 49.1 | 48.6 | 59.7 | 0.99 | 1.25 | yes |
| blink-multilingual-64M dense docs flat | 16.0 | 16.1 | 20.2 | 1.01 | 1.30 | yes |
| blink-multilingual-64M dense queries batch | 49.9 | 50.5 | 62.5 | 1.01 | 1.28 | yes |
| blink-multilingual-64M dense docs batch | 15.9 | 16.6 | 20.9 | 1.04 | 1.33 | yes |
| blink-multilingual-64M dense queries single | 54.1 | 53.3 | 64.3 | 0.99 | 1.23 | yes |
| blink-multilingual-64M dense docs single | 21.6 | 22.3 | 27.3 | 1.03 | 1.30 | yes |
| blink-multilingual-64M-int8 dense queries flat | 34.9 | 33.8 | 46.5 | 0.97 | 1.37 | yes |
| blink-multilingual-64M-int8 dense docs flat | 11.4 | 11.9 | 15.9 | 1.04 | 1.42 | yes |
| blink-multilingual-64M-int8 dense queries batch | 36.8 | 37.6 | 50.1 | 1.02 | 1.39 | yes |
| blink-multilingual-64M-int8 dense docs batch | 11.5 | 12.0 | 16.6 | 1.04 | 1.47 | yes |
| blink-multilingual-64M-int8 dense queries single | 42.3 | 40.3 | 52.3 | 0.95 | 1.28 | yes |
| blink-multilingual-64M-int8 dense docs single | 16.3 | 16.3 | 21.4 | 1.00 | 1.35 | yes |
| shimmer query queries batch | 8.1 | 5.2 | 5.1 | 0.65 | 0.61 | no |
| shimmer query docs batch | 7.4 | 5.7 | 5.8 | 0.77 | 0.79 | no |
| shimmer query queries single | 18.1 | 5.5 | 5.4 | 0.30 | 0.31 | no |
| shimmer query docs single | 11.6 | 7.7 | 7.6 | 0.66 | 0.67 | no |
| shimmer document queries batch | 14.2 | 12.2 | 12.1 | 0.86 | 0.79 | no |
| shimmer document docs batch | 11.3 | 11.6 | 11.7 | 1.02 | 1.01 | no |
| shimmer document queries single | 57.5 | 13.5 | 13.2 | 0.23 | 0.24 | no |
| shimmer document docs single | 19.4 | 16.1 | 16.4 | 0.83 | 0.86 | no |
