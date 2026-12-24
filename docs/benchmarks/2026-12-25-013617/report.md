# Benchmark 2026-12-25 01:36:17

## Why it was run

Measure the code WordPiece fast path, fused normalizer steps and faster vocab loading against the previous build

## What was measured

- Build: commit `e007b4d`, source `29527cb6b134`
- Compared with: the run of 2026-12-24 23:12:27, source `153180b6bf56`
- Machine load at the start: 4.3

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **potion-code-16M-v2 dense docs flat**: 0.19 → 0.04 (faster by 81%)
- **potion-code-16M-v2 dense docs batch**: 0.19 → 0.04 (faster by 81%)
- **potion-code-16M-v2 dense docs single**: 0.20 → 0.04 (faster by 80%)
- **potion-code-16M-v2 dense queries single**: 0.21 → 0.05 (faster by 76%)
- **potion-code-16M-v2 dense queries flat**: 0.18 → 0.04 (faster by 76%)
- **potion-code-16M-v2 dense queries batch**: 0.20 → 0.07 (faster by 67%)
- **4k code documents to JSON, code-16M-v2**: 0.29 → 0.19 (faster by 36%)
- **potion-multilingual-128M dense docs batch**: 0.47 → 0.39 (faster by 16%)
- **potion-multilingual-128M dense docs flat**: 0.47 → 0.40 (faster by 14%)
- **potion-multilingual-128M dense docs single**: 0.54 → 0.47 (faster by 13%)
- **potion-multilingual-128M dense queries single**: 0.51 → 0.45 (faster by 13%)
- **potion-multilingual-128M dense queries flat**: 0.46 → 0.41 (faster by 12%)
- **potion-multilingual-128M dense queries batch**: 0.47 → 0.42 (faster by 11%)

Both groups of differences come from the code of `e007b4d`; none of the rows above is noise.

- **Code (`potion-code-16M-v2`): the ASCII WordPiece fast path now runs.** The model has one added token, `[PAD]`, that is matched in normalized text, and its presence alone sent every text down the slow path. `may_match_normalized` now looks for a `[` that could start such a token and only then goes the slow way. `queries batch` gained less (0.07) than `flat` and `single` (0.04–0.05); why was not profiled.
- **`4k code documents to JSON`** gained less for the same change (123.6 → 77.4 ms), as loading, formatting and writing the JSON are unchanged.
- **Multilingual: mostly the normalizer.** About 33 consecutive one-character `Replace` steps are now one pass (`Step.Chars`), and `Charsmap.apply` copies runs of plain ASCII. The 16-byte Viterbi cell adds a little.

Below the 10% mark, `One text, multilingual-128M` went from 204.0 to 188.1 ms (0.16 → 0.15). Best-of-30 load timings of the separate change gave about 4%, from sorting vocab keys by their next 8 bytes and reading trie bytes from the stored prefixes; the rest is not explained. The English and Shimmer ratios moved by 5% or less, which is noise: the change does not touch their pooling, and `potion-base-2M` timed the same in interleaved runs of both builds.

Gains of each change on its own, single-threaded, best pass, same output checksums:

| Change | Queries | Docs |
|---|---:|---:|
| Fast path for code | 64.7 → 15.5 ms | 74.4 → 15.3 ms |
| Fused `Replace` steps + ASCII charsmap, multilingual | 192.4 → 175.0 ms | 93.2 → 82.8 ms |
| 16-byte Viterbi cell, multilingual | about −2% cycles | about −2% cycles |

**Output:** every dense result matches Rust exactly. Shimmer differs in the last digits, as in earlier runs, because Blood's f32 `pow` rounds differently (at most 4 ulp).

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 35.7 | 9.9 | 10.4 | 0.28 | 0.28 | yes |
| One text, potion-base-8M | 41.5 | 9.7 | 10.6 | 0.23 | 0.24 | yes |
| One text, potion-base-32M | 79.6 | 16.5 | 17.8 | 0.21 | 0.21 | yes |
| One text, multilingual-128M | 1233.9 | 188.1 | 204.0 | 0.15 | 0.16 | yes |
| 100k queries to JSON, 2M | 247.5 | 81.0 | 79.1 | 0.33 | 0.32 | yes |
| 4k documents to JSON, 8M | 86.7 | 41.7 | 40.1 | 0.48 | 0.46 | yes |
| 4k code documents to JSON, code-16M-v2 | 415.8 | 77.4 | 123.6 | 0.19 | 0.29 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.8 | 5.3 | 5.5 | 0.91 | 0.94 | yes |
| potion-base-2M dense docs flat | 5.0 | 4.5 | 4.5 | 0.90 | 0.86 | yes |
| potion-base-2M dense queries batch | 5.8 | 5.9 | 5.9 | 1.01 | 0.98 | yes |
| potion-base-2M dense docs batch | 5.2 | 4.6 | 4.7 | 0.88 | 0.88 | yes |
| potion-base-2M dense queries single | 5.9 | 5.2 | 5.2 | 0.88 | 0.87 | yes |
| potion-base-2M dense docs single | 7.0 | 6.0 | 6.0 | 0.86 | 0.86 | yes |
| potion-base-8M dense queries flat | 10.9 | 10.2 | 10.2 | 0.94 | 0.93 | yes |
| potion-base-8M dense docs flat | 8.6 | 8.4 | 8.2 | 0.98 | 0.95 | yes |
| potion-base-8M dense queries batch | 13.8 | 13.9 | 13.7 | 1.00 | 0.99 | yes |
| potion-base-8M dense docs batch | 9.1 | 8.7 | 8.6 | 0.95 | 0.95 | yes |
| potion-base-8M dense queries single | 11.0 | 10.2 | 10.2 | 0.93 | 0.92 | yes |
| potion-base-8M dense docs single | 11.4 | 11.1 | 11.1 | 0.98 | 0.97 | yes |
| potion-base-32M dense queries flat | 16.9 | 16.1 | 15.8 | 0.95 | 0.93 | yes |
| potion-base-32M dense docs flat | 13.2 | 13.5 | 13.5 | 1.02 | 1.02 | yes |
| potion-base-32M dense queries batch | 21.3 | 22.5 | 23.0 | 1.05 | 1.07 | yes |
| potion-base-32M dense docs batch | 14.2 | 13.8 | 14.1 | 0.97 | 0.92 | yes |
| potion-base-32M dense queries single | 16.2 | 15.9 | 16.1 | 0.98 | 0.97 | yes |
| potion-base-32M dense docs single | 17.3 | 18.9 | 19.2 | 1.09 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 9.6 | 7.8 | 7.7 | 0.81 | 0.80 | yes |
| blink-8M-int8 dense docs flat | 6.8 | 5.0 | 5.1 | 0.74 | 0.75 | yes |
| blink-8M-int8 dense queries batch | 12.7 | 12.0 | 11.7 | 0.94 | 0.93 | yes |
| blink-8M-int8 dense docs batch | 7.0 | 5.2 | 5.3 | 0.75 | 0.77 | yes |
| blink-8M-int8 dense queries single | 10.0 | 7.7 | 8.0 | 0.77 | 0.78 | yes |
| blink-8M-int8 dense docs single | 9.6 | 6.9 | 6.9 | 0.71 | 0.71 | yes |
| potion-code-16M-v2 dense queries flat | 330.9 | 14.7 | 60.0 | 0.04 | 0.18 | yes |
| potion-code-16M-v2 dense docs flat | 287.0 | 10.2 | 54.6 | 0.04 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 334.9 | 22.2 | 66.2 | 0.07 | 0.20 | yes |
| potion-code-16M-v2 dense docs batch | 288.3 | 10.5 | 55.3 | 0.04 | 0.19 | yes |
| potion-code-16M-v2 dense queries single | 313.9 | 15.8 | 66.0 | 0.05 | 0.21 | yes |
| potion-code-16M-v2 dense docs single | 365.7 | 14.9 | 73.9 | 0.04 | 0.20 | yes |
| potion-multilingual-128M dense queries flat | 368.4 | 149.6 | 170.2 | 0.41 | 0.46 | yes |
| potion-multilingual-128M dense docs flat | 141.9 | 57.0 | 66.1 | 0.40 | 0.47 | yes |
| potion-multilingual-128M dense queries batch | 368.1 | 155.4 | 174.6 | 0.42 | 0.47 | yes |
| potion-multilingual-128M dense docs batch | 142.5 | 56.1 | 66.6 | 0.39 | 0.47 | yes |
| potion-multilingual-128M dense queries single | 385.4 | 173.0 | 200.8 | 0.45 | 0.51 | yes |
| potion-multilingual-128M dense docs single | 173.5 | 80.9 | 93.6 | 0.47 | 0.54 | yes |
| shimmer query queries batch | 8.2 | 5.1 | 5.2 | 0.62 | 0.65 | no |
| shimmer query docs batch | 7.2 | 5.8 | 5.8 | 0.80 | 0.77 | no |
| shimmer query queries single | 18.2 | 5.5 | 5.5 | 0.30 | 0.31 | no |
| shimmer query docs single | 11.5 | 7.8 | 7.6 | 0.67 | 0.67 | no |
| shimmer document queries batch | 14.8 | 12.2 | 12.0 | 0.82 | 0.78 | no |
| shimmer document docs batch | 11.6 | 11.7 | 11.6 | 1.01 | 1.00 | no |
| shimmer document queries single | 56.5 | 13.2 | 13.4 | 0.23 | 0.23 | no |
| shimmer document docs single | 19.2 | 16.0 | 16.2 | 0.83 | 0.83 | no |
