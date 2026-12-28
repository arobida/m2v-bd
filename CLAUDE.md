# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

@AGENTS.md

## Commands

```sh
blood check                       # typecheck and ownership
blood test                        # all tests
blood test -k "part of a name"    # tests whose name contains the text; --list shows names
blood build m2v_bd.main -o m2v_bd  # the CLI (the binary is gitignored)
```

There is no formatter.

`unicode_tables.blood` is generated, so change `tools/ucd-gen` instead of editing it:
`cargo run --release --manifest-path tools/ucd-gen/Cargo.toml > unicode_tables.blood`

## What this is

A Blood port of the [model2vec-rs](https://github.com/MinishLab/model2vec-rs) command-line tool: text in, static embeddings out. The reference for behavior is the Rust tool and the `tokenizers` 0.21 crate it uses, including token ids and output format. Many comments name the Rust behavior a piece of code copies. Tokenizer configs that are not supported must fail with an error, never be approximated.

## Architecture

The library package is in the root and the CLI is its own package in `cli/`, joined by `workspace.blood`. All source files share the namespace `m2v_bd`; tests are in `*_tests.blood`. Programs that depend on the library load every non-test root file, so nothing that needs `std.sys.Host` or `Stdio` can go there.

A run goes through these layers:

1. `cli/main.blood` parses arguments and memory-maps the model, and `output.blood` encodes texts in parallel chunks. Chunks are joined in order, so output does not depend on scheduling. Dense vectors print in Rust's debug format on stdout but as JSON with `--output`; sparse rows are always JSON.
2. `model_files.blood` turns a local folder or a Hugging Face repo ID into file paths, downloading with `curl` into `~/.cache/m2v-bd` (or `$XDG_CACHE_HOME/m2v-bd`).
3. `model.blood` loads the config, tokenizer and tensors (`safetensors.blood`). A file with an `embeddings.indptr` tensor is a sparse model (`sparse.blood`, with separate query and document encoding); anything else is dense.
4. `tokenizer.blood` turns text into ids, and the model pools the rows of those ids.

There are two ways to load a model: the CLI uses `MappedEncoder`, which borrows the mapped weights, while `Encoder.from_bytes` owns them and is what the benchmark harness calls. Changes to loading must cover both.

### Tokenizer

`tokenizer.blood` parses `tokenizer.json`, handles added tokens (raw ones match before normalization, normalized ones after) and dispatches to one of three models:

- `word_piece.blood` has a fast path that normalizes, splits and looks up ASCII words in one pass, plus a slow path (`word_piece_span`) for everything else. `tokenize_word_piece_stack` is a third variant for short texts. All of them must give the same ids.
- `unigram.blood` and `bpe.blood` share the normalizer and pre-tokenizer steps in `pipeline.blood`.

`Tokenizer.tokenize` keeps static-model behavior (character pre-truncation and dropping `unk_id`). `Tokenizer.tokenize_teacher(text, max_length)` returns content ids for teacher encoders (BERT, XLM-R): it keeps `unk_id`, does no character pre-truncation, adds no special tokens, and leaves special-token wrapping to the caller. `tools/check_teacher_tokenizer.py` checks it against Python `tokenizers==0.22.2` on pinned cached fixtures.

`vocab_cache.blood` saves the parsed Unigram vocab of any `tokenizer.json` of 4 MiB or more. Bump the version at the end of `VOCAB_CACHE_MAGIC` when its layout, or the parsing that produces it, changes; otherwise old caches are used.

## Benchmarks

`docs/benchmarks/README.md` describes the setup, which lives outside the repo in `~/.cache/m2v-bd-bench`. The runner builds the current source with `tools/bench/harness.blood.txt` as its `main.blood`, so keep that file compiling when the `Encoder` API changes; `blood check` does not cover it. `docs/performance-report.md` holds the latest profiling findings.
