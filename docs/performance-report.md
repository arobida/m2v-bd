# Performance Analysis & Optimization Report

**Baseline:** [2026-12-24 13:46:22 benchmark run](benchmarks/2026-12-24-134622/report.md) ([results.jsonl](benchmarks/2026-12-24-134622/results.jsonl)), comparing `m2v_bd` against `model2vec-rs` (`28900b1`).  
**Ratio convention:** `Blood ÷ Rust` in the same run (below `1.00` means Blood is faster).

---

## 1. Benchmark Baseline Summary

Blood already outperforms `model2vec-rs` across all 7 end-to-end CLI benchmarks (in both wall-clock time and peak RSS), all dense `flat` (`encode_batch`) benchmarks, code BPE, and multilingual Unigram.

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

#### Code BPE & Multilingual Unigram (High Absolute Runtime)

| Model | `queries flat` (R / B / Ratio) | `docs flat` (R / B / Ratio) | `queries batch` (R / B / Ratio) | `docs batch` (R / B / Ratio) | `queries single` (R / B / Ratio) | `docs single` (R / B / Ratio) |
|---|---:|---:|---:|---:|---:|---:|
| `potion-code-16M-v2` | 364.1 / 67.3 (**0.18**) | 293.0 / 56.8 (**0.19**) | 332.2 / 71.1 (**0.21**) | 286.1 / 57.2 (**0.20**) | 316.2 / 71.1 (**0.22**) | 373.0 / 78.6 (**0.21**) |
| `potion-multilingual-128M` | 381.1 / 172.0 (**0.45**) | 143.6 / 66.6 (**0.46**) | 379.4 / 178.8 (**0.47**) | 150.7 / 91.6 (**0.61**) | 435.0 / 229.8 (**0.53**) | 191.2 / 104.9 (**0.55**) |

---

## 2. Detailed Optimization Recommendations

### 2.1 Shimmer Sparse Documents (Currently 1.24–1.56× Slower Than Rust)

Target: [`sparse.blood`](../sparse.blood)

- **Eliminate `parts.sort_by_key { p => p.0 }` ([`sparse.blood:147`](../sparse.blood#L147)):**
  - `SparseModel.encode_document` currently builds `parts: Vec<(u64, f32)>` of all `total` CSR entries and runs a comparison sort with a closure call per comparison (the same closure-overhead pattern noted in [`unigram.blood:259`](../unigram.blood#L259)).
  - **Batch/worker scratch path:** Use a reusable **epoch-stamped dense accumulator** (`acc: Vec<f32>`, `epoch: Vec<u32>`, `touched: Vec<u32>`, `gen: u32`). Iterating `counts` in increasing token order accumulates each column in **bit-identical floating-point order** to the stable sort, avoids allocating `parts`, and only sorts the smaller `touched: Vec<u32>` with native `sort()` (no closure).
  - **Single-text `encode_document` fallback (no persistent scratch):** Replace `sort_by_key` with a closure-free sort on packed `(column << 32) | part_idx` or a radix sort on `u32` columns (or k-way merge of the already-sorted CSR rows when `total` is small).
- **Use `u32` CSR indices ([`sparse.blood:11-24`](../sparse.blood#L11-L24)):**
  - Store `indices` as `Vec<u32>` instead of `Vec<u64>` (validated against `rows` at load). This halves CSR memory bandwidth and temporary buffer size, and `SparseRow` can be pre-sized to `touched.len()` rather than `total`.
- **Precompute `data_pow[k] = pow(data[k], pool_exponent)` at load:**
  - Most columns in short queries and document tails have a single contributor with `count == 1`. Tracking single-hit entries allows reading `data_pow[k]` directly and skipping `std.f32.pow` with **bit-identical** output.
- **Remove intermediate allocations in `encode_query` ([`sparse.blood:121-132`](../sparse.blood#L121-L132)):**
  - Fold `token_counts` directly into `encode_query` (eliminating the intermediate `Vec<(u64, f32)>`), use a small stack buffer for `ids`, and skip `std.f32.sqrt(1.0)` when `count == 1` (exact same result).
- **Optional algebraic simplification ([`sparse.blood:159`](../sparse.blood#L159)):**
  - `m.saturation / (1.0 + m.k1 / weight)` performs 2 divisions per nonzero output column. Rewriting to `(m.saturation * weight) / (weight + m.k1)` uses 1 division and 1 multiplication (**tradeoff:** may differ by ~1 ULP in float rounding).
- **Add flat CSR batch encoding (`SparseRows`):**
  - Matching `model2vec-rs`'s CSR batch layout (`indptr`, `indices`, `data`) avoids 200k–500k per-text heap allocations and 12,500 dynamic chunk tasks (`CHUNK = 8`) on 100k queries.

---

### 2.2 Dense English `batch` & `single` (1.29–1.39× on `queries batch`, 1.09–1.13× on `single`)

Targets: [`model.blood`](../model.blood), [`word_piece.blood`](../word_piece.blood), [`tokenizer.blood`](../tokenizer.blood)

- **Avoid heap-allocating `ids` in `StaticModel.encode` ([`model.blood:310-314`](../model.blood#L310-L314)):**
  - `encode_batch` reuses one `ids` buffer per 32 rows, whereas `StaticModel.encode` allocates and frees a `Vec<u32>` on every call. Using a small stack buffer (e.g. `[u32; 64]`, spilling to `Vec<u32>` only when exceeded) removes 100k alloc/free pairs in `queries batch` and 20k in `queries single`.
- **Check `StaticModel.encode_batch` zeroing & task granularity ([`model.blood:321`](../model.blood#L321), [`harness.blood.txt:15`](../tools/bench/harness.blood.txt)):**
  - `Vec.filled(texts.len() * m.dim, 0.0)` allocates and zeroes the entire output upfront (204.8 MB for 100k × 512 on `potion-base-32M`). Worth checking whether `Vec.filled` uses lazy OS `calloc` or single-threaded eager zeroing.
  - In `queries batch`, the benchmark harness schedules `par_map_dynamic(texts, 8)` (12,500 tasks) whereas `encode_batch` uses `BATCH_ROWS = 32` (3,125 chunks).
- **Fuse `add_rows` + `divide(count)` + L2 `sq` norm ([`model.blood:177-297`](../model.blood#L177-L297)):**
  - `model_pool` currently makes 4 passes over `sum`: store `acc`, load/divide/store for mean, load for `sq`, load/divide/store for norm.
  - Dividing `acc[k]` by `count`, storing to `sum`, and accumulating `low`/`high` squares while `acc[0..8]` are already in registers eliminates 2 full passes over `sum` with **bit-for-bit identical** rounding.
  - Short-circuit `ids.is_empty()` and skip `divide(_, 1.0)` when `ids.len() == 1`.
- **Specialize `add_rows` and `add_int` ([`model.blood:177-251`](../model.blood#L177-L251)):**
  - When `m.weights is .None`, skip `model_weight`, `splat(1.0)`, and the 8 `f32x8.mul` instructions per block (exact same bits).
  - Hoist `if half`, `m.mapping is .Some(_)`, and `row_stride = m.dim * size` out of the `for id in ids` loop—currently re-checked on every `(block, token)` pair (8× per token for `potion-base-32M` at `dim = 512`).
  - In `add_int`, when `ids.len() <= 256` (all queries and most docs), widen/convert/divide straight from `low[k]` without the extra `acc` and `load_slice(sum)` round-trips.
- **Shrink `PieceTable` & add 1-byte ASCII lookup ([`word_piece.blood:58-282`](../word_piece.blood#L58-L282)):**
  - For a 30k BERT vocab, `PieceTable` allocates `131,072` slots at ≤25% load (`tags` = 128 KB + `slots` = 3.15 MB = **3.28 MB**), causing **two** random memory reads (`tags[i]` then `slots[i]`) per word hit.
  - Splitting into a compact **short table (1–8 bytes, 16-byte inline slot `{ key: u64, len: u8, id: u32 }`, no separate `tags`: `65,536` slots = ~1.0 MB at ~34% load)** plus a tiny **long table (9–16 bytes)** cuts hits from 2 cache misses to 1 and reduces L2/L3 footprint by ~3×.
  - Add **128-entry `[u32; 128]` lookup tables** for 1-byte ASCII tokens (`first` and `cont`) so punctuation ([`word_piece.blood:253`](../word_piece.blood#L253)) and 1-char fallbacks in `split_piece` become a single L1 load instead of a hash probe.
  - In `split_piece` ([`word_piece.blood:191-202`](../word_piece.blood#L191-L202)), start at `len = n - 1` because `word_piece_fast` already checked `len = n`.
  - In `word_piece_fast` ([`word_piece.blood:279`](../word_piece.blood#L279)), fast-skip a trailing `' '` (`i = end + 1`) to avoid an extra loop iteration per word.
- **Skip redundant passes in [`tokenizer.blood`](../tokenizer.blood):**
  - Precompute `lead` for `added_raw` ([`tokenizer.blood:538-545`](../tokenizer.blood#L538-L545)) at load time instead of recomputing per text. When `added_raw` has a single punctuation lead byte like `'['`, check for it inside `word_piece_fast`'s punctuation branch and only fall back to `split_added` if it appears—eliminating an entire pre-scan over every text.
  - Replace `ids.retain { id => id != t.unk_id }` ([`tokenizer.blood:642`](../tokenizer.blood#L642)) with a `saw_unk` flag (or closure-free loop) to avoid a closure call per token on texts without unknowns.

---

### 2.3 CLI JSON Throughput (`100k queries to JSON, 2M`: 117.6 ms)

Target: [`main.blood`](../main.blood)

Encoding 100k 2M queries takes ~5.4–7.9 ms, meaning ~110 ms is spent in task scheduling, buffer allocation, JSON formatting, and file I/O:

- **Chunk-level formatting & buffer reuse ([`main.blood:77-138`](../main.blood#L77-L138)):**
  - `batch_text` currently runs ~98 parallel barriers (`BATCH = 1024`, `CHUNK = 8`), allocates `ids`, `row`, and a zero-capacity `Bytes` per query (~700k reallocs as each ~750 B JSON row grows), then concatenates all 1,024 rows on the main thread while workers sit idle.
  - Have each worker chunk (e.g., `CHUNK = 64`, `BATCH = 4096`) reuse one `ids: Vec<u32>` and one `row: Vec<f32>`, format all rows of the chunk directly into one pre-sized `Bytes` (`with_capacity(chunk_len * (dim * 14 + 3))`), and write chunk buffers directly to `AtomicFile` without single-threaded re-concatenation.
- **Pre-size standalone `json_row` & batch `put_f32` ([`main.blood:82-95`](../main.blood#L82-L95)):**
  - Pre-size `Bytes.with_capacity(row.len() * 14 + 2)` in `json_row` when used standalone.
  - Format into a `[u8; 2048]` stack buffer and flush once per row or chunk, replacing ~6.4M tiny `out.push_bytes` calls with ~100k.
- **Check `Fs.read_text(input)?.lines()` ([`main.blood:164`](../main.blood#L164)):**
  - Verify whether `.lines()` clones each of the 100k lines into a separate heap `str` vs. slicing the read buffer.
- **Evaluate `AtomicFile.commit_durable(..., .Stable)` ([`main.blood:160`](../main.blood#L160)):**
  - On macOS APFS, `.Stable` (`F_FULLFSYNC`) can add 5–30 ms to every CLI `--output` run, whereas `model2vec-rs` writes without fsync. Decide whether full durability is required for `--output` or if a non-fsync commit is acceptable (**durability tradeoff**, not an algorithmic change).

---

### 2.4 Multilingual Unigram Encoding (67–172 ms) & Load Time (404.6 ms)

Targets: [`unigram.blood`](../unigram.blood), [`pipeline.blood`](../pipeline.blood), [`tokenizer.blood`](../tokenizer.blood)

- **Cut per-text / per-word allocation churn:**
  - `Pipeline.normalize` + `Charsmap.apply` + `encode_span` currently convert `str -> Vec<u32> -> str -> Vec<u32> -> str` per text, and `Charsmap.lookup` calls `.clone()` on every replacement ([`pipeline.blood:90`](../pipeline.blood#L90)). Keep UTF-8 `str` through `Charsmap`, return `(from, to)` offsets into `m.normalized`, and fast-path ASCII pairs in `Charsmap.apply` to skip `std.text.next_grapheme`.
  - Replace `replace_all`'s per-character closure ([`pipeline.blood:264-277`](../pipeline.blood#L264-L277)) with inline loops.
  - In `viterbi` ([`unigram.blood:281-311`](../unigram.blood#L281-L311)), reuse a single `best` buffer across words (shrinking `Option<BestPath>` from 32 B to 16 B `{ score: f64, starts_at: u32, id: u32 }` with `-inf` sentinel), and push backtracked tokens into `out[mark..]` and reverse in place instead of allocating `ids: Vec<u32>` per word.
- **Respect `limit` (`max_length`) in `pre_tokenize` and `encode`:**
  - Unlike `word_piece_fast`, Unigram and BPE ignore `limit` and tokenize the entire `max_length * median_token_length` slice even after `out.len() >= limit`.
- **Speed up `Trie` lookups ([`unigram.blood:20-87`](../unigram.blood#L20-L87)):**
  - Pack `(first: u32, id: u32)` together so `first[node]`, `first[node + 1]`, and `id[node]` share one cache line instead of 2 random reads.
  - Add 256-entry direct child tables for high-degree nodes (especially the `▁` node `0xE2 0x96 0x81`, which every Metaspace word traverses and which currently binary-searches ~150+ children).
  - *Further option:* A Double-Array Trie (DAT) reduces each byte transition to 2 array ops, though building it adds load time (relevant to `One text, multilingual-128M`).
- **Speed up 128M model loading (404.6 ms):**
  - `unigram_vocab` ([`unigram.blood:182-186`](../unigram.blood#L182-L186)) parses each of the 250k `[piece, score]` pairs **3 times** (`json_len`, `item.index(0)`, `item.index(1)`). Sequential parsing with `next_elem()` + pre-sizing `entries` and `scores` cuts JSON work by ~3×.
  - `json_split` ([`tokenizer.blood:142-177`](../tokenizer.blood#L142-L177)) walks the 15–20 MB `vocab` blob twice before `unigram_vocab` parses it a third time; streaming `model` in one pass removes 2 full passes.
  - Pre-size `first`, `label`, `id`, and `ranges` in `trie_new` ([`unigram.blood:36-40`](../unigram.blood#L36-L40)) to avoid repeated `Vec` growth during 250k-piece construction.
  - Replace the 250k-element `lengths.sort()` for `median_token_length` ([`tokenizer.blood:393`](../tokenizer.blood#L393)) with a small bucket histogram.
  - If Blood's `std.sys` supports `mmap` or positional reads (`pread`), avoiding reading the entire ~500 MB `model.safetensors` into RAM would significantly reduce both load time and the 583.6 MB RSS on `encode-single`.

---

### 2.5 Code BPE (`potion-code-16M-v2`: 57–71 ms)

Targets: [`bpe.blood`](../bpe.blood), [`pipeline.blood`](../pipeline.blood)

- **Replace `Bpe.rank`'s `partition_point` closure binary search ([`bpe.blood:90-94`](../bpe.blood#L90-L94)):**
  - Use a fallback-guarded open-addressing hash table on `pair: u64 -> rank: u32` for O(1) lookup instead of ~16 closure comparisons per merge check.
  - Also note `bpe_piece`'s staleness check ([`bpe.blood:162-164`](../bpe.blood#L162-L164)) performs an extra `b.rank` call per heap pop.
- **Precompute `[u32; 256]` byte-to-id for `ByteLevel` BPE:**
  - Skips both `push_bytes_spelled` UTF-8 encoding ([`pipeline.blood:345-347`](../pipeline.blood#L345-L347)) and per-character `table_get` binary searches in `bpe_symbols` ([`bpe.blood:97-119`](../bpe.blood#L97-L119)).
- **Fast-path `n <= 1` in `bpe_piece` ([`bpe.blood:145-174`](../bpe.blood#L145-L174)):**
  - Avoids allocating `symbols` and `BinaryHeap` for single-character tokens (spaces, braces, semicolons, newlines).
- **Reuse `PcreMatcher` scratch and stream matches in `find_matches` ([`pipeline.blood:183-201`](../pipeline.blood#L183-L201)):**
  - Eliminates allocating `scratch` and `Vec<Span>` per piece.

---

## 3. Prioritized Implementation Roadmap

| Phase | Scope | Expected Impact | Output Equivalence |
|---|---|---|---|
| **1. Shimmer Sparse** | `u32` CSR indices, precomputed `data_pow`, epoch-stamped accumulator, `encode_query` inline counts, flat `SparseRows` | Closes largest Rust deficit (1.43–1.56× → < 1.00×) | Bit-identical to current Blood (within 4 ulp of Rust `pow`; optional 1-div BM25 formula is ~1 ulp) |
| **2. Dense & WordPiece** | Stack `ids` in `encode`, fused pooling + unweighted/hoisted loops, compact `PieceTable` + 128-entry ASCII table, `added_raw` fast-skip | Closes `queries batch` (1.29–1.39×) and `single` (1.09–1.13×) gaps | Bit-identical to Rust |
| **3. CLI JSON Writer** | Chunk-level reused buffers, `[u8; 2048]` format buffer, larger `CHUNK`/`BATCH`, review `.Stable` fsync | Major reduction to 117.6 ms 100k-query CLI runtime | Bit-identical JSON (`.Stable` is a durability tradeoff) |
| **4. Unigram & BPE** | `viterbi` buffer reuse, `unigram_vocab` single-pass parse, `limit` early exit, BPE rank hash table & byte-to-id | Cuts multilingual load/encode and code BPE | Bit-identical to Rust |

### Validation Workflow

After each phase:
```bash
blood check
blood test
python3 tools/bench/run.py "<why this run is needed>"
```
Then replace the `TODO` in the newly generated `docs/benchmarks/<timestamp>/report.md` with the explanation of what caused any ratio changes.
