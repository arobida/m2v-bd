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

### 1.3 How Far to Trust These Numbers

- **Ratios can move without a code change.** Between the last two runs, `potion-base-2M` `queries single` moved from 1.00 to 1.13 and multilingual `docs batch` from 0.44 to 0.61, although the code they time was identical ([run notes](benchmarks/2026-12-24-134622/report.md)). The 1.09–1.13 dense `single` ratios are therefore not established deficits.
- **The dense `queries batch` gap is more credible:** 1.29–1.39 here and 1.35–1.50 in earlier runs.
- **A large ratio can be a small cost.** The Shimmer document gap is about 8 ms per 100k short texts and 5 ms per 4k documents. Multilingual loading dominates a one-text run of about 400 ms, paid each time the CLI uses that model.

---

## 2. Profile Findings

These come from short exploratory profiles, taken separately from the baseline, of the same source. The binaries had no symbols, so time inside Blood code is not split by function.

| Workload | Finding | What it suggests |
|---|---|---|
| 100k queries to JSON, `2M` | 115 ms and 803k allocations, about 8 per query | Rows start with no capacity and grow |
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

- **Format a whole chunk into one buffer.** [`batch_text`](../main.blood#L122) builds one `Bytes` per text, then joins up to 1,024 of them on one thread. Let each worker write its chunk's rows into a single pre-sized buffer. [`json_row`](../main.blood#L84) starts empty; about `dim * 14 + 3` bytes per row is a reasonable estimate, and the buffer can still grow.
- **Then try larger `CHUNK` and `BATCH` values.** They are [8 and 1,024](../main.blood#L79-L82), so 100k texts take 98 rounds that each wait for all workers. Larger batches use more memory.
- **Decide on [`commit_durable(.Stable)`](../main.blood#L167).** It asks for the strongest flush the system has. Weakening it could save up to roughly 19 ms on this output, but a power loss could then lose a file the command reported as written. This is a product decision, not a free optimization.

### 3.2 Multilingual Load Time (404.6 ms, 583.6 MB)

Targets: [`unigram.blood`](../unigram.blood), [`tokenizer.blood`](../tokenizer.blood), [`model.blood`](../model.blood)

First time the stages separately: reading files, JSON, trie construction and weights. The files are 512 MB of weights and 18.6 MB of `tokenizer.json`.

- **Parse each vocab entry once.** [`unigram_vocab`](../unigram.blood#L182) goes through each `[piece, score]` pair with `json_len`, `index(0)` and `index(1)`. Read it in sequence instead, still rejecting entries that do not have exactly two items.
- **Map the weights instead of reading them.** Blood has `std.sys.Fs.mmap_ro_os`. [`Encoder.from_bytes`](../model.blood#L132) takes an owned `Vec<u8>`, so this needs an API change. The mapping is only safe if nobody else writes the file while it is in use.
- **Only if the timings justify it:** avoid the nested [`json_split`](../tokenizer.blood#L149) passes over `vocab`, pre-size the [`trie_new`](../unigram.blood#L33) vectors, and replace [`lengths.sort()`](../tokenizer.blood#L327) with a histogram.

### 3.3 Shimmer Documents (1.24–1.56× Rust, Except Short Texts in `single`)

Target: [`sparse.blood`](../sparse.blood)

- **Replace the [closure sort](../sparse.blood#L147) of every CSR entry.** Add into a dense accumulator per column, track the touched columns, and sort only those. Adding in the existing token order keeps the sums bit-identical. Reuse the accumulator between texts, since clearing a full one per text could cost more than the sort.
- **Store CSR column indices as `u32`,** checked at load. The public [`SparseRow.indices`](../sparse.blood#L24) is `Vec<u64>` and can stay that way.
- **Measure again before going further.** If `pow` then dominates, precomputing `pow(data[k], pool_exponent)` helps columns with one contributor and a count of 1. How common those are has not been measured.

"Bit-identical" here means identical to the current Blood output. Shimmer already differs from Rust by up to 4 ulp because of `pow`.

### 3.4 Dense English `queries batch` (1.29–1.39× Rust)

Target: [`model.blood`](../model.blood)

- **Find the cause first.** `flat` is already as fast as Rust or faster, so tokenizing and pooling are unlikely to explain the gap. What differs is one vector per text, a new `ids` buffer per call, and the harness's chunks of 8 texts against 32 in `encode_batch`. Try the harness with chunks of 32 to separate scheduling from encoding.
- **Then reuse `ids`** between the calls of a worker. [`StaticModel.encode`](../model.blood#L310) allocates it every time. Expect a small gain.
- **Pooling is optional.** [`model_pool`](../model.blood#L275) makes separate passes for the sum, mean, norm and final division. Fusing them would also speed up `flat`, but it is not the cause of this gap.

Callers who can use one buffer should use `encode_batch`, which avoids the problem.

---

## 4. Shelved Until a Profile Points to Them

| Idea | Why it waits |
|---|---|
| Smaller [`PieceTable`](../word_piece.blood#L59) and ASCII lookup tables | A redesign without evidence that lookups are the bottleneck; `flat` already matches or beats Rust. It must keep the probe limit that guards against colliding keys |
| Double-array trie, or direct child tables for [`Trie`](../unigram.blood#L21) | Multilingual encoding already takes 0.45–0.61× Rust's time, and building them could slow loading |
| Hash table for [`Bpe.rank`](../bpe.blood#L93), byte-to-id table, single-symbol fast path in [`bpe_piece`](../bpe.blood#L144) | Code BPE is already about 5× faster than Rust. If it is reopened, start with the fast path, the smallest of the three |
| Reusing buffers in [`viterbi`](../unigram.blood#L270) and [`Charsmap.apply`](../pipeline.blood#L100) | Plausible, but not profiled. An ASCII shortcut in `Charsmap` must still treat `\r\n` as one grapheme |
| Stopping Unigram and BPE at `max_length` | Only helps texts that reach the limit |
| Flat `SparseRows` output | A new public API without a known user |
| One-division BM25 formula | Changes rounding by about 1 ulp for an unmeasured gain |

---

## 5. Corrections to the First Version

- Zeroing the output in `encode_batch` was listed as a cause of the `queries batch` gap. That mode calls `encode` once per text and never runs `encode_batch`.
- Whether Blood supports `mmap` was left open. It does.
- Shimmer came first because of its ratio. The order now follows time saved, evidence and risk.
- Several source links pointed at the wrong lines.

---

## 6. Validation

After each step:

```bash
blood check
blood test
python3 tools/bench/run.py "<why this run is needed>"
```

Then replace the `TODO` in the new `docs/benchmarks/<timestamp>/report.md` with what caused the differences. Compare ratios, not milliseconds, and treat a change as real only if the changed code explains it or it shows up again in a later run. The benchmarks do not time loading on its own; the "One text" rows are the closest measure.
