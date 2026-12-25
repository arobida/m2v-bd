# m2v-bd

[model2vec-rs](https://github.com/MinishLab/model2vec-rs)'s command-line tool, rewritten in [Blood](https://github.com/anomalyco/blood). It turns text into static embeddings.

```sh
blood build
./m2v_bd encode-single "parse command line arguments" minishlab/blink-code-16M
./m2v_bd encode texts.txt ./my-model --output embeddings.json
```

`encode` takes a text, or a file with one text per line. The model is a local folder or a Hugging Face repo ID.

Sparse models such as `minishlab/shimmer` work too. They encode documents, or search queries with `--query`, and the score of a document is the dot product of the two. Each text becomes `{"indices":[...],"values":[...]}`, always as JSON:

```sh
./m2v_bd encode docs.txt minishlab/shimmer --output docs.json
./m2v_bd encode-single --query "how do cats purr" minishlab/shimmer
```

- Hub downloads need `curl` and are cached in `~/.cache/m2v-bd` (or `$XDG_CACHE_HOME/m2v-bd`). No token is sent, so download private models yourself and pass the folder.
- Loading a `tokenizer.json` of 4 MiB or more with a Unigram model saves the parsed vocab in `vocab/` under that cache directory (about 18 MB for the multilingual model), so later runs start much faster. Each model gets its own file, matched by the content of its `tokenizer.json`, and the four most recently used are kept. The folder is safe to delete.
- Supported tokenizers: WordPiece with BERT normalization, Unigram, and BPE. Unigram and BPE work with Metaspace, ByteLevel, WhitespaceSplit and Split pre-tokenizers, and with SentencePiece `Precompiled` normalizers. Added tokens work with all their flags. Anything else is refused with an error.
- Not ported: the Rust and Python library APIs.
- Left out on purpose: int8 quantization of a loaded model, which only makes a single run slower. Use a model published as int8, such as `minishlab/blink-8M-int8`.

`unicode_tables.blood` is generated: `cargo run --release --manifest-path tools/ucd-gen/Cargo.toml > unicode_tables.blood`.

See `THIRD_PARTY_LICENSES` for the original project's license.
