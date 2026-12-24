# Benchmark 2026-12-24 21:19:18

## Why it was run

Step 3.2: mmap weights/tokenizer in CLI, single-pass unigram_vocab + fast serde_f64, prefix-bucketed table_new, histogram median, pre-sized trie

## What was measured

- Build: commit `1224b4c` plus uncommitted changes, source `5d512eee29fa`
- Compared with: the run of 2026-12-24 20:53:17, source `4648db926387`
- Machine load at the start: 3.7

Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.

## Differences explained

Ratios that moved by 10% or more:

- **One text, potion-base-32M**: 0.51 → 0.20 (faster by 61%)
- **One text, multilingual-128M**: 0.31 → 0.17 (faster by 45%)
- **One text, potion-base-8M**: 0.42 → 0.24 (faster by 44%)
- **One text, potion-base-2M**: 0.41 → 0.27 (faster by 33%)
- **blink-8M-int8 dense docs flat**: 0.75 → 0.58 (faster by 23%)
- **4k documents to JSON, 8M**: 0.58 → 0.51 (faster by 12%)
- **potion-base-2M dense docs single**: 0.85 → 0.76 (faster by 11%)
- **blink-8M-int8 dense queries flat**: 0.82 → 0.73 (faster by 11%)
- **4k code documents to JSON, code-16M-v2**: 0.32 → 0.29 (faster by 10%)

- **One text CLI tasks (`potion-base-2M` 0.41 → 0.27, `8M` 0.42 → 0.24, `32M` 0.51 → 0.20, `multilingual-128M` 0.31 → 0.17):** real speedup and RSS reduction from Step 3.2. Mapping `model.safetensors` and `tokenizer.json` with `mmap_ro_os` (and closing the tokenizer map immediately after load) avoids reading and copying up to 512 MB of weights—cutting `multilingual-128M` peak RSS from ~584 MB to 91.1 MB (vs. Rust's 1,988.6 MB) and `32M` peak RSS from ~145 MB to 17.6 MB—while single-pass `unigram_vocab`, `serde_f64_fast`, prefix-bucketed `table_new`, histogram `median_token_length`, and pre-sized `trie_new` cut Unigram tokenizer load time.
- **`4k documents to JSON, 8M` (0.58 → 0.51) and `4k code documents to JSON, code-16M-v2` (0.32 → 0.29):** faster from `mmap_ro_os` model/tokenizer loading (not reading `model.safetensors` into heap).
- **Encoding-only harness ratios (`blink-8M-int8` dense docs/queries flat, `potion-base-2M` dense docs single):** noise on 4–10 ms passes (in `blink-8M-int8` docs flat, Blood was 5.0 → 5.2 ms while Rust was 6.7 → 9.0 ms; `potion-base-2M` docs single was 6.0 → 5.9 ms while Rust was 7.0 → 7.9 ms). The encoding harness does not use `main.blood`, and Unigram/VocabTable load changes are outside the timed `SAMPLE` loop.

## Command line, start to finish (median)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| One text, potion-base-2M | 35.9 | 9.8 | 14.7 | 0.27 | 0.41 | yes |
| One text, potion-base-8M | 41.7 | 9.8 | 17.6 | 0.24 | 0.42 | yes |
| One text, potion-base-32M | 83.0 | 16.7 | 42.4 | 0.20 | 0.51 | yes |
| One text, multilingual-128M | 1227.8 | 210.8 | 381.6 | 0.17 | 0.31 | yes |
| 100k queries to JSON, 2M | 246.4 | 81.2 | 84.7 | 0.33 | 0.34 | yes |
| 4k documents to JSON, 8M | 87.0 | 44.2 | 50.0 | 0.51 | 0.58 | yes |
| 4k code documents to JSON, code-16M-v2 | 420.7 | 122.4 | 134.9 | 0.29 | 0.32 | yes |

## Encoding only (best pass)

| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |
|---|---|---|---|---|---|---|
| potion-base-2M dense queries flat | 5.9 | 5.4 | 5.5 | 0.92 | 0.93 | yes |
| potion-base-2M dense docs flat | 5.1 | 4.5 | 4.5 | 0.88 | 0.88 | yes |
| potion-base-2M dense queries batch | 6.0 | 9.0 | 9.1 | 1.52 | 1.53 | yes |
| potion-base-2M dense docs batch | 5.3 | 4.6 | 4.6 | 0.87 | 0.87 | yes |
| potion-base-2M dense queries single | 6.4 | 6.1 | 6.0 | 0.95 | 1.02 | yes |
| potion-base-2M dense docs single | 7.9 | 5.9 | 6.0 | 0.76 | 0.85 | yes |
| potion-base-8M dense queries flat | 11.0 | 10.1 | 10.1 | 0.91 | 0.92 | yes |
| potion-base-8M dense docs flat | 8.7 | 8.3 | 8.2 | 0.95 | 0.95 | yes |
| potion-base-8M dense queries batch | 13.9 | 19.7 | 20.0 | 1.42 | 1.45 | yes |
| potion-base-8M dense docs batch | 9.4 | 8.7 | 8.6 | 0.93 | 0.93 | yes |
| potion-base-8M dense queries single | 11.5 | 11.8 | 11.6 | 1.03 | 1.05 | yes |
| potion-base-8M dense docs single | 12.0 | 11.0 | 11.0 | 0.92 | 0.97 | yes |
| potion-base-32M dense queries flat | 17.0 | 16.2 | 16.1 | 0.96 | 0.95 | yes |
| potion-base-32M dense docs flat | 13.4 | 13.5 | 13.6 | 1.01 | 1.02 | yes |
| potion-base-32M dense queries batch | 21.4 | 29.7 | 29.2 | 1.39 | 1.38 | yes |
| potion-base-32M dense docs batch | 14.2 | 13.7 | 13.7 | 0.96 | 0.96 | yes |
| potion-base-32M dense queries single | 16.6 | 17.7 | 17.8 | 1.07 | 1.10 | yes |
| potion-base-32M dense docs single | 17.2 | 18.9 | 18.8 | 1.09 | 1.09 | yes |
| blink-8M-int8 dense queries flat | 10.9 | 7.9 | 7.7 | 0.73 | 0.82 | yes |
| blink-8M-int8 dense docs flat | 9.0 | 5.2 | 5.0 | 0.58 | 0.75 | yes |
| blink-8M-int8 dense queries batch | 12.8 | 17.2 | 17.0 | 1.35 | 1.36 | yes |
| blink-8M-int8 dense docs batch | 6.9 | 5.0 | 5.0 | 0.73 | 0.73 | yes |
| blink-8M-int8 dense queries single | 10.3 | 9.4 | 9.2 | 0.91 | 0.90 | yes |
| blink-8M-int8 dense docs single | 10.2 | 6.9 | 6.9 | 0.67 | 0.67 | yes |
| potion-code-16M-v2 dense queries flat | 334.3 | 61.4 | 62.2 | 0.18 | 0.18 | yes |
| potion-code-16M-v2 dense docs flat | 286.4 | 55.5 | 55.0 | 0.19 | 0.19 | yes |
| potion-code-16M-v2 dense queries batch | 326.9 | 70.0 | 69.7 | 0.21 | 0.21 | yes |
| potion-code-16M-v2 dense docs batch | 284.4 | 56.4 | 55.6 | 0.20 | 0.19 | yes |
| potion-code-16M-v2 dense queries single | 314.9 | 70.5 | 69.9 | 0.22 | 0.22 | yes |
| potion-code-16M-v2 dense docs single | 365.2 | 77.3 | 77.3 | 0.21 | 0.21 | yes |
| potion-multilingual-128M dense queries flat | 382.6 | 168.0 | 170.4 | 0.44 | 0.46 | yes |
| potion-multilingual-128M dense docs flat | 142.3 | 64.5 | 64.7 | 0.45 | 0.46 | yes |
| potion-multilingual-128M dense queries batch | 365.8 | 175.2 | 175.0 | 0.48 | 0.48 | yes |
| potion-multilingual-128M dense docs batch | 141.0 | 64.5 | 65.1 | 0.46 | 0.46 | yes |
| potion-multilingual-128M dense queries single | 377.5 | 194.0 | 195.5 | 0.51 | 0.51 | yes |
| potion-multilingual-128M dense docs single | 168.5 | 90.6 | 91.4 | 0.54 | 0.54 | yes |
| shimmer query queries batch | 8.0 | 7.6 | 7.4 | 0.94 | 0.92 | no |
| shimmer query docs batch | 7.2 | 7.5 | 7.4 | 1.03 | 1.02 | no |
| shimmer query queries single | 17.8 | 6.8 | 6.8 | 0.38 | 0.38 | no |
| shimmer query docs single | 11.4 | 10.5 | 10.5 | 0.92 | 0.92 | no |
| shimmer document queries batch | 14.2 | 21.4 | 21.1 | 1.51 | 1.49 | no |
| shimmer document docs batch | 11.4 | 16.4 | 16.8 | 1.44 | 1.46 | no |
| shimmer document queries single | 56.4 | 22.4 | 22.6 | 0.40 | 0.40 | no |
| shimmer document docs single | 19.0 | 23.4 | 23.5 | 1.23 | 1.23 | no |
