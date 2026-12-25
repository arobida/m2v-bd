# Benchmark 2026-12-25 03:19:14

## Why it was run

Replace every potion model in the suite with blink models, including blink-multilingual-64M.

## What was measured

- Build: commit `eaa94fb` plus uncommitted changes, source `bb595dbb743a`
- Compared with: the run of 2026-12-25 03:12:41, source `bb595dbb743a`
- Machine load at the start: 3.8

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **shimmer query docs batch**: 0.33 → 0.81 (slower by 146%)
- **shimmer document queries batch**: 0.45 → 0.81 (slower by 79%)
- **4k code documents to JSON, blink-code-16M**: 0.44 → 0.62 (slower by 41%)
- **shimmer query queries batch**: 0.48 → 0.63 (slower by 33%)
- **shimmer document docs batch**: 0.86 → 1.02 (slower by 19%)
- **blink-code-16M dense docs batch**: 0.94 → 1.06 (slower by 12%)
- **blink-code-16M dense queries batch**: 0.98 → 1.09 (slower by 12%)

Blood's code did not change since the previous run, so none of these ratios moved because of it:

- **`shimmer`:** Rust was slow in the previous run and is back to normal, for example 17.3 to 7.1 ms in `query docs batch`. Blood took 1–5% less time in those four rows.
- **`4k code documents to JSON, blink-code-16M`: a one-off.** Blood took 71.8 ms, against 50–52 in the three runs before. Repeating it 25 times with the same build right after this run gave a median of 48.0 ms.
- **`blink-code-16M` `queries batch` and `docs batch`:** Rust was faster (17.1 to 15.1 and 13.1 to 11.4 ms); Blood moved by 2% or less.

**New rows, with no earlier run to compare with:**

- **`blink-multilingual-64M`: Blood is 2.7–3.3 times slower than Rust at encoding, and 3.4–4.1 times slower with the int8 model.** This is real and in every mode. In a profile of `docs single`, over half the time went to binary searches and under a tenth to adding vectors. Text that is not ASCII leaves the hash tables of `word_piece_fast` for `word_to_ids` in `word_piece.blood`, which searches the sorted vocab of 220,000 pieces. The potion suite missed it because its multilingual model uses Unigram.
- **`blink-8M`:** encoding is level with Rust or up to 8% faster, and the command line is faster in all three tasks.

**No longer measured:** no blink model uses a Unigram tokenizer or F16 weights, so the suite does not cover `unigram.blood`, the vocab cache or `widen_half` any more. Those were covered by `potion-multilingual-128M` and `potion-code-16M-v2`.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, blink-8M | 41.9 | 10.2 | – | 0.24 | – | yes |
| One text, blink-code-16M | 68.0 | 17.2 | – | 0.25 | – | yes |
| One text, blink-multilingual-64M | 205.9 | 152.3 | – | 0.74 | – | yes |
| 100k queries to JSON, blink-8M | 869.9 | 210.0 | – | 0.24 | – | yes |
| 4k documents to JSON, blink-8M | 91.6 | 64.7 | – | 0.71 | – | yes |
| 4k code documents to JSON, blink-code-16M | 116.4 | 71.8 | 51.9 | 0.62 | 0.44 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| blink-8M dense queries flat | 11.0 | 10.1 | – | 0.92 | – | yes |
| blink-8M dense docs flat | 8.8 | 8.5 | – | 0.97 | – | yes |
| blink-8M dense queries batch | 13.8 | 13.8 | – | 1.00 | – | yes |
| blink-8M dense docs batch | 9.2 | 8.8 | – | 0.95 | – | yes |
| blink-8M dense queries single | 11.2 | 10.3 | – | 0.92 | – | yes |
| blink-8M dense docs single | 11.7 | 11.5 | – | 0.98 | – | yes |
| blink-8M-int8 dense queries flat | 9.4 | 7.8 | 7.8 | 0.83 | 0.82 | yes |
| blink-8M-int8 dense docs flat | 6.7 | 4.9 | 5.0 | 0.73 | 0.73 | yes |
| blink-8M-int8 dense queries batch | 12.8 | 11.9 | 11.9 | 0.93 | 0.94 | yes |
| blink-8M-int8 dense docs batch | 6.7 | 5.2 | 5.2 | 0.78 | 0.76 | yes |
| blink-8M-int8 dense queries single | 10.2 | 7.8 | 7.8 | 0.76 | 0.76 | yes |
| blink-8M-int8 dense docs single | 9.7 | 6.9 | 7.0 | 0.71 | 0.71 | yes |
| blink-code-16M dense queries flat | 12.6 | 13.4 | 13.3 | 1.07 | 1.06 | yes |
| blink-code-16M dense docs flat | 10.8 | 11.8 | 12.0 | 1.09 | 1.11 | yes |
| blink-code-16M dense queries batch | 15.1 | 16.5 | 16.7 | 1.09 | 0.98 | yes |
| blink-code-16M dense docs batch | 11.4 | 12.1 | 12.3 | 1.06 | 0.94 | yes |
| blink-code-16M dense queries single | 13.7 | 14.3 | 16.0 | 1.05 | 1.11 | yes |
| blink-code-16M dense docs single | 15.4 | 16.6 | 16.8 | 1.08 | 1.08 | yes |
| blink-code-16M-int8 dense queries flat | 11.8 | 10.6 | 10.4 | 0.91 | 0.87 | yes |
| blink-code-16M-int8 dense docs flat | 9.7 | 7.9 | 7.8 | 0.81 | 0.79 | yes |
| blink-code-16M-int8 dense queries batch | 14.4 | 14.2 | 14.2 | 0.98 | 0.97 | yes |
| blink-code-16M-int8 dense docs batch | 9.9 | 8.2 | 8.2 | 0.83 | 0.83 | yes |
| blink-code-16M-int8 dense queries single | 13.0 | 11.1 | 11.3 | 0.86 | 0.86 | yes |
| blink-code-16M-int8 dense docs single | 14.1 | 11.1 | 11.4 | 0.79 | 0.76 | yes |
| blink-multilingual-64M dense queries flat | 47.5 | 128.4 | – | 2.70 | – | yes |
| blink-multilingual-64M dense docs flat | 15.4 | 48.0 | – | 3.12 | – | yes |
| blink-multilingual-64M dense queries batch | 48.1 | 130.9 | – | 2.72 | – | yes |
| blink-multilingual-64M dense docs batch | 15.6 | 48.5 | – | 3.11 | – | yes |
| blink-multilingual-64M dense queries single | 51.8 | 155.5 | – | 3.00 | – | yes |
| blink-multilingual-64M dense docs single | 20.7 | 69.2 | – | 3.34 | – | yes |
| blink-multilingual-64M-int8 dense queries flat | 34.4 | 119.7 | – | 3.48 | – | yes |
| blink-multilingual-64M-int8 dense docs flat | 11.0 | 44.0 | – | 4.00 | – | yes |
| blink-multilingual-64M-int8 dense queries batch | 35.5 | 122.1 | – | 3.44 | – | yes |
| blink-multilingual-64M-int8 dense docs batch | 11.1 | 44.5 | – | 4.01 | – | yes |
| blink-multilingual-64M-int8 dense queries single | 40.5 | 145.0 | – | 3.58 | – | yes |
| blink-multilingual-64M-int8 dense docs single | 15.8 | 64.4 | – | 4.08 | – | yes |
| shimmer query queries batch | 8.1 | 5.1 | 5.2 | 0.63 | 0.48 | no |
| shimmer query docs batch | 7.1 | 5.8 | 5.7 | 0.81 | 0.33 | no |
| shimmer query queries single | 18.0 | 5.4 | 5.8 | 0.30 | 0.30 | no |
| shimmer query docs single | 11.5 | 7.6 | 7.9 | 0.66 | 0.65 | no |
| shimmer document queries batch | 15.2 | 12.2 | 12.8 | 0.81 | 0.45 | no |
| shimmer document docs batch | 11.4 | 11.6 | 11.8 | 1.02 | 0.86 | no |
| shimmer document queries single | 56.2 | 13.2 | 13.7 | 0.23 | 0.23 | no |
| shimmer document docs single | 19.1 | 15.9 | 17.0 | 0.83 | 0.83 | no |
