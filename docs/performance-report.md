# Performance Analysis & Optimization Report

**Baseline:** [2026-12-24 13:46:22 benchmark run](benchmarks/2026-12-24-134622/report.md) ([results.jsonl](benchmarks/2026-12-24-134622/results.jsonl)), comparing `m2v_bd` against `model2vec-rs` (`28900b1`).  
**Models:** since [2026-12-25 03:19](benchmarks/2026-12-25-031914/report.md) the suite measures only blink and shimmer models. The potion rows below are from earlier runs. Unigram, the vocab cache and F16 weights are no longer measured.  
**Ratio convention:** `Blood ÷ Rust` in the same run (below `1.00` means Blood is faster).

---

## 1. Benchmark Baseline Summary

Blood already outperforms `model2vec-rs` across all 7 end-to-end CLI benchmarks (in both wall-clock time and peak RSS), all dense `flat` (`encode_batch`) benchmarks, code WordPiece, and multilingual Unigram.

### 1.1 Command Line, Start to Finish (Median)

| Task | Rust ms | Blood ms | Ratio | Rust MB | Blood MB |
|---|---:|---:|---:|---:|---:|
| One text, `potion-base-2M` | 37.4 | 15.7 | **0.42** | 31.8 | 17.5 |
| One text, `potion-base-8M` | 43.7 | 18.5 | **0.42** | 76.5 | 40.2 |
| One text, `potion-base-32M` | 86.0 | 44.4 | **0.52** | 288.2 | 145.3 |
| One text, `multilingual-128M` | 1360.6 | 404.6 | **0.30** | 1989.6 | 583.6 |
| 100k queries to JSON, `2M` | 250.9 | 117.6 | **0.47** | 71.8 | 35.3 |
| 4k documents to JSON, `8M` | 89.2 | 54.6 | **0.61** | 91.2 | 67.3 |
| 4k code documents to JSON, `code-16M-v2` | 451.4 | 113.5 | **0.25** | 170.8 | 77.7 |

### 1.2 Key Encoding-Only Results (Best Pass)

#### Shimmer Sparse (Largest Relative Deficit)

| Task | Rust ms | Blood ms | Ratio |
|---|---:|---:|---:|
| `shimmer` query queries `batch` | 8.4 | 8.2 | **0.97** |
| `shimmer` query docs `batch` | 7.7 | 8.4 | **1.10** |
| `shimmer` query queries `single` | 18.9 | 7.1 | **0.37** |
| `shimmer` query docs `single` | 11.9 | 11.2 | **0.94** |
| `shimmer` document queries `batch` | 14.6 | 22.7 | **1.56** |
| `shimmer` document docs `batch` | 11.7 | 16.7 | **1.43** |
| `shimmer` document queries `single` | 60.1 | 24.8 | **0.41** |
| `shimmer` document docs `single` | 20.2 | 25.0 | **1.24** |

#### Dense English (`flat` vs. `batch` vs. `single`)

| Model | `queries flat` (R / B / Ratio) | `docs flat` (R / B / Ratio) | `queries batch` (R / B / Ratio) | `docs batch` (R / B / Ratio) | `queries single` (R / B / Ratio) | `docs single` (R / B / Ratio) |
|---|---:|---:|---:|---:|---:|---:|
| `potion-base-2M` | 5.9 / 5.4 (**0.92**) | 5.1 / 4.5 (**0.88**) | 6.0 / 7.9 (**1.32**) | 7.6 / 5.3 (**0.69**) | 6.3 / 7.1 (**1.13**) | 7.1 / 6.2 (**0.87**) |
| `potion-base-8M` | 11.9 / 10.3 (**0.87**) | 11.6 / 11.4 (**0.98**) | 15.9 / 22.1 (**1.39**) | 10.4 / 9.2 (**0.89**) | 12.0 / 13.3 (**1.11**) | 11.9 / 11.4 (**0.96**) |
| `potion-base-32M` | 18.3 / 17.1 (**0.94**) | 14.0 / 13.9 (**1.00**) | 22.7 / 30.0 (**1.32**) | 14.9 / 14.1 (**0.94**) | 17.0 / 18.9 (**1.11**) | 18.2 / 19.9 (**1.09**) |
| `blink-8M-int8` | 9.8 / 7.9 (**0.81**) | 7.0 / 5.1 (**0.73**) | 14.2 / 18.2 (**1.29**) | 9.5 / 6.0 (**0.63**) | 11.2 / 10.7 (**0.95**) | 10.3 / 7.0 (**0.68**) |

#### Code WordPiece & Multilingual Unigram (High Absolute Runtime)

| Model | `queries flat` (R / B / Ratio) | `docs flat` (R / B / Ratio) | `queries batch` (R / B / Ratio) | `docs batch` (R / B / Ratio) | `queries single` (R / B / Ratio) | `docs single` (R / B / Ratio) |
|---|---:|---:|---:|---:|---:|---:|
| `potion-code-16M-v2` | 364.1 / 67.3 (**0.18**) | 293.0 / 56.8 (**0.19**) | 332.2 / 71.1 (**0.21**) | 286.1 / 57.2 (**0.20**) | 316.2 / 71.1 (**0.22**) | 373.0 / 78.6 (**0.21**) |
| `potion-multilingual-128M` | 381.1 / 172.0 (**0.45**) | 143.6 / 66.6 (**0.46**) | 379.4 / 178.8 (**0.47**) | 150.7 / 91.6 (**0.61**) | 435.0 / 229.8 (**0.53**) | 191.2 / 104.9 (**0.55**) |

### 1.3 How Far to Trust These Numbers

- **Ratios can move without a code change.** Between the last two runs, `potion-base-2M` `queries single` moved from 1.00 to 1.13 and multilingual `docs batch` from 0.44 to 0.61, although the code they time was identical ([run notes](benchmarks/2026-12-24-134622/report.md)). The 1.09–1.13 dense `single` ratios are therefore not established deficits.
- **The dense `queries batch` gap was mostly a harness error:** 1.29–1.39 here and 1.35–1.50 in earlier runs, but 0.90–1.07 once the harness was fixed (see 3.4).
- **A large ratio can be a small cost.** The Shimmer document gap is about 8 ms per 100k short texts and 5 ms per 4k documents. Multilingual loading dominates a one-text run of about 400 ms, paid each time the CLI uses that model.

---

## 2. Profile Findings

These come from short exploratory profiles, taken separately from the baseline, of the same source. Those binaries had no symbols, so time inside Blood code was not split by function; Blood supports `blood profile ENTRY [--alloc] [--heap-live]` and `blood run --release --symbols` (plus `std.perf.heap_allocs()`, `heap_bytes()`, and `buffer_copies()` deltas) to get function-level CPU and allocation breakdowns before editing. If adding allocation ratchets in tests, place `@budget(max_heap_allocs: 0)` only on outer test wrappers, never on hot inner leaves (cross-unit leaves pay TLS deadline frames and lose auto-inlining).

| Workload | Finding | What it suggests |
|---|---|---|
| 100k queries to JSON, `2M` | 115 ms and 803k allocations, about 8 per query | `.lines()`, `ids`, `row`, and zero-capacity `json_row` buffers all allocate per query |
| The same queries repeated 25 times | `memmove` was the busiest named function while running; after setting aside one waiting main thread, workers waited in about half of their samples | Copying and the serial steps between batches matter |
| Dense `queries batch`, `8M` | Named allocator functions were about 5% of non-waiting samples; workers waited in roughly a quarter of theirs | Removing the `ids` allocation cannot close a 30–40% gap alone |
| Shimmer documents, `single` | About 99% of samples in Blood code, almost none in the allocator | Saving allocations will not help here; computation must get cheaper |
| Shimmer short texts, `single` | About 10% in the allocator and thread-local lookups | Allocation is a secondary cost |

Waiting shares are rough: the samples can include file reading in the CLI and untimed work between passes in the harness.

**File flush:** in a standalone script, `F_FULLFSYNC` on a 75 MB file, about the size of the 100k-query JSON, took about 19 ms (median of 9). This was not measured in the CLI itself.

---

## 3. Recommended Work, in Order

No speedup below has been tested. Do one step at a time and measure before starting the next.

### 3.1 CLI JSON Output (117.6 ms for 100k Queries)

Target: [`main.blood`](../main.blood)

Encoding these queries takes about 5–8 ms, so most of the time goes elsewhere.

- **Format a whole chunk into one buffer and write chunks directly.** [`batch_text`](../main.blood#L122) builds one `Bytes` per text, then joins up to 1,024 of them on one thread. Let each worker write its chunk's rows into a single pre-sized `Bytes` (about `dim * 14 + 3` bytes per row) while reusing `ids` and `row` across the chunk, and pass each chunk buffer straight to `AtomicFile.write_all` / `StdoutWriter.write_bytes` instead of re-concatenating them on the main thread (eliminating the ~75 MB `memmove`). [`json_row`](../main.blood#L84) also starts empty and can pre-size to `row.len() * 14 + 2`.
- **Avoid per-line `str` heap allocations from `.lines()`.** In Blood, `str` stores up to 23 bytes inline and heap-allocates anything longer. [`std.sys.Fs.read_text(input)?.lines()`](../main.blood#L171) therefore allocates ~100k heap strings for 8-word queries. Keep the file text in one `str` and pass line offsets or `: view str` slices (keeping the `: view str` annotation so `byte_slice_with` does not allocate via `str_slice_v2`).
- **Then try larger `CHUNK` and `BATCH` values.** They are [8 and 1,024](../main.blood#L79-L82), so 100k texts take 98 rounds that each wait for all workers. Larger batches use more memory.
- **Decide on [`commit_durable(.Stable)`](../main.blood#L167).** It asks for the strongest flush the system has. Weakening it could save up to roughly 19 ms on this output, but a power loss could then lose a file the command reported as written. This is a product decision, not a free optimization.

**Measured result ([`2026-12-24-205317`](benchmarks/2026-12-24-205317/report.md)):**
- `100k queries to JSON, 2M`: **117.6 → 84.7 ms** (ratio **0.47 → 0.34**, −27%) from zero-copy `lines_views`, per-chunk `Bytes` formatting (`push_json_row` + `model_encode_into`), direct `AtomicFile.write_all` chunks, and `CHUNK = 32` / `BATCH = 4096`.
- `4k documents to JSON, 8M`: **54.6 → 50.0 ms** (ratio **0.61 → 0.58**).
- `4k code documents to JSON, code-16M-v2`: **113.5 → 134.9 ms** (ratio **0.25 → 0.32**, +29%), likely from coarser dynamic chunking (`CHUNK = 32` vs. `8`) creating stragglers on uneven, long code documents.
- `commit_durable(.Stable)` was kept unchanged for durability.

### 3.2 Multilingual Load Time (404.6 ms, 583.6 MB)

Targets: [`unigram.blood`](../unigram.blood), [`tokenizer.blood`](../tokenizer.blood), [`model.blood`](../model.blood)

First time the stages separately (e.g. with `blood profile`): reading files, JSON, trie construction and weights. The files are 512 MB of weights and 18.6 MB of `tokenizer.json`.

- **Parse each vocab entry once.** [`unigram_vocab`](../unigram.blood#L182) goes through each `[piece, score]` pair with `json_len`, `index(0)` and `index(1)`. Read it in sequence instead, still rejecting entries that do not have exactly two items.
- **Map the weights instead of reading them.** Blood has `std.sys.Fs.mmap_ro_os`, which returns a **`linear` (`?Discard`) `std.ReadMap`**. Storing `ReadMap` inside `StaticModel` would make `StaticModel` and `Encoder` `linear` as well (no implicit drop, no `Clone`, requiring `<T: ?Discard>` in generics and explicit `defer` release everywhere). To keep the library API affine, either expose a scoped helper (`Encoder.with_mmap(path) { m => ... }`) or hold the `ReadMap` in [`main.blood`](../main.blood) with `defer` outside `StaticModel`. The mapping is only safe if nobody else writes the file while it is in use.
- **Only if the timings justify it:** avoid the nested [`json_split`](../tokenizer.blood#L149) passes over `vocab`, pre-size the [`trie_new`](../unigram.blood#L33) vectors, and replace [`lengths.sort()`](../tokenizer.blood#L327) with a histogram.

**Measured result ([`2026-12-24-211918`](benchmarks/2026-12-24-211918/report.md)):**
- Profiling `potion-multilingual-128M` (`391 ms` wall, `555 MiB` RSS) showed `table_new`'s `std.text.cmp` sort (`37.2%` CPU), `serde_f64` (`17.8%`), `unigram_vocab` JSON scans (`5.2%+`), and `lengths.sort()` (`4.7%`), alongside reading 512 MB of weights.
- `One text, multilingual-128M`: **381.6 → 210.8 ms** (ratio **0.31 → 0.17**, −45%) and peak RSS **583.6 → 91.1 MB** (vs. Rust's 1,988.6 MB) using `mmap_ro_os` in `main.blood` (keeping `StaticModel` and `Encoder` affine via `DenseCore`/`MappedEncoder`), single-pass `unigram_vocab`, `serde_f64_fast`, prefix-bucketed `table_new`, histogram `median_token_length`, and pre-sized `trie_new`.
- `One text, potion-base-32M`: **42.4 → 16.7 ms** (ratio **0.51 → 0.20**, −61%), peak RSS **17.6 MB**; `8M`: **17.6 → 9.8 ms** (ratio **0.42 → 0.24**); `2M`: **14.7 → 9.8 ms** (ratio **0.41 → 0.27**).

### 3.3 Shimmer Documents (1.24–1.56× Rust, Except Short Texts in `single`)

Target: [`sparse.blood`](../sparse.blood)

In Blood, user packages cannot use `@interior_mut`, so [`SparseModel.encode_document`](../sparse.blood#L135) (which takes an immutable `SparseModel`) cannot hide a reusable accumulator across calls; meanwhile, non-`@inline` trailing-brace callees like [`sort_by_key`](../sparse.blood#L147) use normal closure lowering rather than forced splicing.

- **Start with a closure-free packed sort.** Pack `(col.to_u64() << 32) | part_idx` into a `Vec<u64>` and sort with native `Vec<u64>.sort()` (no closure, half the element size of `(u64, f32)`, and `part_idx` preserves token order for bit-identical sums). This helps both `single` and `batch` without changing the public API.
- **Add a reusable dense accumulator if `batch` still needs more.** For batch/CLI callers, add an internal `mut scratch` or chunked batch helper using an epoch-stamped dense accumulator (`acc: Vec<f32>`, `epoch: Vec<u32>`, `touched: Vec<u32>`), sorting only `touched` with native `sort()`.
- **Store CSR column indices as `u32`,** checked at load. The public [`SparseRow.indices`](../sparse.blood#L24) is `Vec<u64>` and can stay that way.
- **Measure again before going further.** If `pow` then dominates, precomputing `pow(data[k], pool_exponent)` helps columns with one contributor and a count of 1. How common those are has not been measured.

"Bit-identical" here means identical to the current Blood output. Shimmer already differs from Rust by up to 4 ulp because of `pow`.

**Measured result ([`2026-12-24-212248`](benchmarks/2026-12-24-212248/report.md)):**
- Every Shimmer benchmark is now faster than Rust (`0.24`–`0.98×`): `shimmer document queries batch` **21.4 → 13.4 ms** (ratio **1.51 → 0.95**, −37%), `document docs batch` **16.4 → 11.1 ms** (ratio **1.44 → 0.98**, −32%), `document docs single` **23.4 → 16.1 ms** (ratio **1.23 → 0.83**, −32%), `document queries single` **22.4 → 13.5 ms** (ratio **0.40 → 0.24**, −40%), and `query` tasks **0.31`–`0.83×**.
- Implemented with `u32` CSR indices, in-place `sort_u32()` (removing `token_counts` allocation), closure-free packed `sort_u64()`, and precomputed `data_pow` for `count == 1` single-contributor columns.

### 3.4 Dense English `queries batch` (1.29–1.39× Rust; 0.90–1.07× with the harness fixed)

**Correction ([`2026-12-24-221357`](benchmarks/2026-12-24-221357/report.md), repeated in [`2026-12-24-231227`](benchmarks/2026-12-24-231227/report.md)):** most of this gap came from the Blood benchmark harness, not the encoder. It kept each run's 100,000 result vectors alive while timing the next run; the Rust harness frees them first. With that fixed and the encoder unchanged, the ratios are:

| Model | Before the fix | After the fix | Repeat |
|---|---:|---:|---:|
| `potion-base-2M` | 1.39 | **0.97** | **0.98** |
| `potion-base-8M` | 1.39 | **1.02** | **0.99** |
| `potion-base-32M` | 1.32 | **1.05** | **1.07** |
| `blink-8M-int8` | 1.12 | **0.90** | **0.93** |

Allocating one vector per text still costs time that `encode_batch` avoids, but it does not put Blood far behind Rust. Blood encoding times from earlier runs, including those below, were measured with the old harness. The plan below is kept as it was written.

Target: [`model.blood`](../model.blood)

- **Find the cause first.** `flat` is already as fast as Rust or faster, so tokenizing and pooling are unlikely to explain the gap. What differs is one vector per text, a new `ids` buffer per call, and the harness's dynamic chunks of 8 texts against 32 in `encode_batch`. In [`harness.blood.txt`](../tools/bench/harness.blood.txt#L15), test both larger `par_map_dynamic` chunks (`32` / `64`) and static `std.tasks.par_map` (one contiguous run per pool thread) to separate scheduling contention from encoding.
- **Avoid heap-allocating `ids` in [`StaticModel.encode`](../model.blood#L310).** Use a stack-allocated `mut [u32; 64]` (which coerces directly to `mut [u32]`), or `provide { std.mem.Arena }`, spilling to `Vec<u32>` only if a text exceeds 64 tokens. Expect a small gain given the ~5% allocator share in the profile.
- **Pooling is optional.** [`model_pool`](../model.blood#L275) makes separate passes for the sum, mean, norm and final division. Fusing them would also speed up `flat`, but it is not the cause of this gap.

Callers who can use one buffer should use `encode_batch`, which avoids the problem.

**Measured result ([`2026-12-24-212606`](benchmarks/2026-12-24-212606/report.md)):**
- `potion-base-2M dense queries batch`: **9.1 → 6.7 ms** (ratio **1.51 → 1.11**, −26%) and `queries single`: **6.0 → 5.5 ms** (ratio **1.01 → 0.84**, −17%) using the stack `[u32; 64]` `tokenize_word_piece_stack` fast path in `StaticModel.encode` and `par_map_dynamic(texts, 64)` in `harness.blood.txt`.
- `potion-base-8M` / `32M` / `blink-8M-int8` `queries batch` improved modestly (**1.38 → 1.31–1.37**); the remaining gap was mostly the harness error described above, not per-text `Vec<f32>` allocation alone. Documents got slower (`blink-8M-int8 docs batch` **0.74 → 0.86**) because they overflow the 64-id stack buffer and were tokenized twice; skipping the buffer for texts over 300 bytes fixed that ([`2026-12-24-215323`](benchmarks/2026-12-24-215323/report.md), **0.77**).

---

### Summary of Completed Steps (Baseline [`2026-12-24-134622`](benchmarks/2026-12-24-134622/report.md) → Final [`2026-12-24-212606`](benchmarks/2026-12-24-212606/report.md))

| Task | Baseline Blood | Final Blood | Baseline Ratio | Final Ratio |
|---|---:|---:|---:|---:|
| One text, `potion-base-2M` | 15.7 ms / 17.5 MB | **9.9 ms / 10.8 MB** | 0.42 | **0.27** |
| One text, `potion-base-8M` | 18.5 ms / 40.2 MB | **9.7 ms / 10.8 MB** | 0.42 | **0.23** |
| One text, `potion-base-32M` | 44.4 ms / 145.3 MB | **16.5 ms / 17.6 MB** | 0.52 | **0.20** |
| One text, `multilingual-128M` | 404.6 ms / 583.6 MB | **198.2 ms / 91.0 MB** | 0.30 | **0.16** |
| 100k queries to JSON, `2M` | 117.6 ms / 35.3 MB | **79.0 ms / 32.6 MB** | 0.47 | **0.32** |
| 4k documents to JSON, `8M` | 54.6 ms / 67.3 MB | **42.0 ms / 61.6 MB** | 0.61 | **0.49** |
| 4k code documents to JSON, `code-16M-v2` | 113.5 ms / 77.7 MB | **122.2 ms / 68.7 MB** | 0.25 | **0.29** |
| `shimmer` document queries `batch` | 22.7 ms | **13.1 ms** | 1.56 | **0.92** |
| `shimmer` document docs `batch` | 16.7 ms | **11.7 ms** | 1.43 | **1.02** |
| `shimmer` document docs `single` | 25.0 ms | **16.2 ms** | 1.24 | **0.83** |
| `potion-base-2M` dense queries `batch` | 7.9 ms | **6.7 ms** | 1.32 | **1.11** |

### 3.5 Code and Multilingual Encoding ([`2026-12-25-013617`](benchmarks/2026-12-25-013617/report.md))

| Task | Before | After | Ratio before | Ratio after |
|---|---:|---:|---:|---:|
| `code-16M-v2` queries `flat` | 60.0 ms | **14.7 ms** | 0.18 | **0.04** |
| `code-16M-v2` docs `single` | 73.9 ms | **14.9 ms** | 0.20 | **0.04** |
| 4k code documents to JSON | 123.6 ms | **77.4 ms** | 0.29 | **0.19** |
| `multilingual-128M` queries `single` | 200.9 ms | **173.0 ms** | 0.51 | **0.45** |
| `multilingual-128M` docs `flat` | 66.1 ms | **57.0 ms** | 0.47 | **0.40** |
| One text, `multilingual-128M` | 204.0 ms | **188.1 ms** | 0.16 | **0.15** |

- **Fast path for code.** One added token matched in normalized text (`[PAD]`) turned the ASCII WordPiece path off for every text. [`may_match_normalized`](../tokenizer.blood) now only does so where the token could occur. It relies on no other character normalizing to `[`, which a test checks for all of Unicode.
- **Normalizer.** Consecutive one-character `Replace` steps are composed into one map when the model loads, and `Charsmap.apply` copies runs of plain ASCII. Tests compare both with the step-by-step versions on generated texts.
- **Loading.** Vocab keys that share their first 8 bytes are sorted by the next 8 before whole keys are compared, and the trie is built from the stored prefixes.

### 3.6 Vocab Cache, F16 Inlining and Joined Writes ([`2026-12-25-021418`](benchmarks/2026-12-25-021418/report.md))

"Before" is the [01:36 run](benchmarks/2026-12-25-013617/report.md).

| Task | Before | After | Ratio before | Ratio after |
|---|---:|---:|---:|---:|
| One text, `multilingual-128M` | 188.1 ms / 91.1 MB | **13.4 ms / 40.6 MB** | 0.15 | **0.01** |
| 4k code documents to JSON | 77.4 ms | **52.0 ms** | 0.19 | **0.12** |
| 100k queries to JSON, `2M` | 81.0 ms | **64.9 ms** | 0.33 | **0.25** |

- **Vocab cache.** [`load_tokenizer`](../vocab_cache.blood) saves the parsed vocab of a Unigram `tokenizer.json` of 4 MiB or more, keyed by the hash of its content. The first run with a model still takes about 190 ms. A damaged, outdated or unwritable cache falls back to the full parse. Bump `VOCAB_CACHE_MAGIC` whenever the parsing in front of it or the layout changes. A test fails if the file format changes without that bump. The four most recently used files are kept. The library API does no file I/O.
- **F16 weights.** In the command-line build `f16x8.to_f32` was a call per 8 columns; `widen_half` in [`model.blood`](../model.blood) is always inlined, which cut the CPU cycles of the code run to about a third.
- **Writes.** `write_json` joins chunks into writes of about 1 MB. Overlapping writes with encoding gained nothing without the joining, and parallel `pwrite` was slower.
- **Open question.** Multilingual `queries batch` and `docs single` encoding measured about 10% slower in two runs, possibly from the flat trie; the other four modes did not.
- **`blink-code-16M`.** Measured since [2026-12-25 02:43](benchmarks/2026-12-25-024302/report.md). Encoding 4k code documents to JSON takes 50.9 ms, against 117.1 in Rust. The large `queries batch` gap in the first runs (1.21–1.26) was a measuring error: with 7 passes per process instead of 2 it is 0.98 ([2026-12-25 03:12](benchmarks/2026-12-25-031241/report.md)). Encoding alone in that run, the F32 model is 6–11% slower than Rust in four of six modes, and the int8 model is faster in all six.
- **`blink-multilingual-64M`.** Encoding was 2.7–4.1 times slower than Rust ([2026-12-25 03:19](benchmarks/2026-12-25-031914/report.md)). Hashing non-ASCII words and added tokens, and classifying characters by table, cut Blood's time by 50–63% ([2026-12-25 03:30](benchmarks/2026-12-25-033010/report.md)). It is still about 1.3–1.7 times slower than Rust's times from the earlier, quieter run.

---

## 4. Shelved Until a Profile Points to Them

Note that Blood keeps checked arithmetic (`+`, `-`, `*`, shifts, bounds) enabled in release builds (`blood build`), and calling `str.clear()` (as in [`word_piece.blood:326`](../word_piece.blood#L326) and [`pipeline.blood:362`](../pipeline.blood#L362)) invokes `std.rt.str_clear` and taints `Pure` tests to uncacheable `HostEffectful`—if any of the text paths below are reopened, prefer `std.bytes.Bytes.clear()` or a fresh `""` (inline SSO `<= 23` B).

| Idea | Why it waits |
|---|---|
| Smaller [`PieceTable`](../word_piece.blood#L59) and ASCII lookup tables | A redesign without evidence that lookups are the bottleneck; `flat` already matches or beats Rust. It must keep the probe limit that guards against colliding keys |
| Double-array trie, or direct child tables for [`Trie`](../unigram.blood#L21) | Multilingual encoding takes 0.39–0.47× Rust's time, and building them could slow loading. A cheaper variant was tried and dropped: one 16-byte node with score, first child and id, plus an 8-bytes-at-once child search, gained nothing (0.3–2% more cycles) |
| Adding rows in groups of 4, 8 or 16 in [`add_rows`](../model.blood#L222) | Tried and dropped: slower in most cases (4 rows: up to 17%). Only 16 rows on `potion-base-32M` documents gained, about 7%. Tried again with one lookup per row in the [2026-12-25 03:03 run](benchmarks/2026-12-25-030357/report.md): 4–12% on those documents, but no proven gain against Rust on `blink-code-16M`, so reverted |
| Hash table for [`Bpe.rank`](../bpe.blood#L93), byte-to-id table, single-symbol fast path in [`bpe_piece`](../bpe.blood#L144) | No benchmarked model uses BPE (`potion-code-16M-v2` is WordPiece), so there is nothing to measure a gain with. If it is reopened, start with the fast path, the smallest of the three |
| Reusing buffers in `viterbi` and `Charsmap.apply` | Plausible, but not profiled |
| Stopping Unigram and BPE at `max_length` | Only helps texts that reach the limit |
| Flat `SparseRows` output | A new public API without a known user |
| One-division BM25 formula | Changes rounding by about 1 ulp for an unmeasured gain |

---

## 5. Validation

Inner loop: `blood test`. Finish gate after each step:

```bash
blood check
blood lint
blood test
blood build
python3 tools/bench/run.py "<why this run is needed>"
```

Then replace the `TODO` in the new `docs/benchmarks/<timestamp>/report.md` with what caused the differences. Compare ratios, not milliseconds, and treat a change as real only if the changed code explains it or it shows up again in a later run. Both [`harness.blood.txt`](../tools/bench/harness.blood.txt#L54) and [`harness.rs`](../tools/bench/harness.rs#L26) already print `LOAD <ns>` on stdout (`run.py` currently ignores it), so load-time changes can also be measured directly from the harness without process-startup noise.
