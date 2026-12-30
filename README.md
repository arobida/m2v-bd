# m2v-bd

[model2vec-rs](https://github.com/MinishLab/model2vec-rs)'s command-line tool, rewritten in [Blood](https://github.com/anomalyco/blood). It turns text into static embeddings.

```sh
blood build m2v_bd.main -o m2v_bd
./m2v_bd encode-single "parse command line arguments" minishlab/blink-code-16M
./m2v_bd encode texts.txt ./my-model --output embeddings.json
```

`encode` takes a text, or a file with one text per line. The model is a local folder or a Hugging Face repo ID.

Sparse models such as `minishlab/shimmer` work too. They encode documents, or search queries with `--query`, and the score of a document is the dot product of the two. Each text becomes `{"indices":[...],"values":[...]}`, always as JSON:

```sh
./m2v_bd encode docs.txt minishlab/shimmer --output docs.json
./m2v_bd encode-single --query "how do cats purr" minishlab/shimmer
```

- Hub downloads need `curl` and are cached in `~/.cache/m2v-bd` (or `$XDG_CACHE_HOME/m2v-bd`). Set `HF_TOKEN` or `HUGGING_FACE_HUB_TOKEN` to send a bearer token for private or gated models; `HF_TOKEN` takes precedence.
- Loading a `tokenizer.json` of 4 MiB or more with a Unigram model saves the parsed vocab in `vocab/` under that cache directory (about 18 MB for the multilingual model), so later runs start much faster. Each model gets its own file, matched by the content of its `tokenizer.json`, and the four most recently used are kept. The folder is safe to delete.
- Supported tokenizers: WordPiece with BERT normalization, Unigram, and BPE. Unigram and BPE work with Metaspace, ByteLevel, WhitespaceSplit and Split pre-tokenizers, and with SentencePiece `Precompiled` normalizers. Added tokens work with all their flags. Anything else is refused with an error.
- Blood library API: `resolve_model_files`, `Encoder`, and teacher tokenization on `Tokenizer`, documented below. The Rust and Python library APIs are not reproduced.
- Left out on purpose: int8 quantization of a loaded model, which only makes a single run slower. Use a model published as int8, such as `minishlab/blink-8M-int8`.

`unicode_tables.blood` is generated: `cargo run --release --manifest-path tools/ucd-gen/Cargo.toml > unicode_tables.blood`.

See `THIRD_PARTY_LICENSES` for the original project's license.

## Use as a package

m2v_bd can also be a dependency of another Blood program, which calls `resolve_model_files` and `Encoder` directly. Add it to your `package.blood`:

```blood
Package {
    name: "demo"
    entry: "demo.main"
    deps: [Dep { name: "m2v_bd", source: .Git { url: "https://github.com/arobida/m2v-bd.git", tag: "v0.2.0" }, caps: [.Fs, .Env, .Process, .Scheduler] }]
}
```

Then run `blood pkg lock`.

A minimal program that loads a model and encodes one text:

```blood
namespace demo

pub fn main() -> u8 {
    provide { std.sys.Host, std.tasks.PoolTasks } {
        try {
            let a = std.os.args()
            let files = m2v_bd.resolve_model_files(a[0])?
            let tokenizer = std.sys.Fs.read(files.tokenizer)?
            let model = std.sys.Fs.read(files.model)?
            let config = std.sys.Fs.read(files.config)?
            // true encodes queries with a sparse model; a dense model refuses it.
            let encoder = m2v_bd.Encoder.from_bytes(tokenizer, model, config, false)?
            match encoder {
                .Dense(m) => {
                    let row = m.encode("parse command line arguments")
                    std.sys.Stdio.write_out("dense dim ${row.len()} first ${row[0]}\n")?
                },
                .Query(s) => {
                    let q = s.encode_query("how do cats purr")
                    std.sys.Stdio.write_out("query nonzero ${q.indices.len()}\n")?
                },
                .Document(s) => {
                    let d = s.encode_document("how do cats purr")
                    std.sys.Stdio.write_out("document nonzero ${d.indices.len()}\n")?
                },
            }
            0
        } catch {
            m2v_bd.ModelError { message } => {
                std.sys.Stdio.eprintln("error: $message")
                1
            },
            std.sys.IoError { path, .. } => {
                std.sys.Stdio.eprintln("io error: $path")
                1
            },
        }
    }
}
```

`resolve_model_files` takes a local folder in one of its supported layouts, or a Hugging Face repo ID. A path that does not exist is treated as a repo ID and downloaded with `curl` into the cache (`~/.cache/m2v-bd`), so it may use the network. With a dense model, `Encoder.from_bytes` returns `.Dense`, and passing `true` is an error. With a sparse model, it returns `.Query` for `true` and `.Document` for `false`.

`StaticModel.encode_batch` returns one flat `Vec<f32>` of `texts.len() * dim` values. The vector for `texts[i]` is at `[i * dim .. (i + 1) * dim]`, in input order.

## Teacher tokenization

For teacher distillation and featurization (BERT, XLM-RoBERTa), `Tokenizer` has a second tokenization entry point next to `tokenize`:

```blood
pub fn Tokenizer.tokenize_teacher(t: Tokenizer, text: str, max_length: u64) -> Vec<u32>
```

`Tokenizer.tokenize(text, max_length)` is unchanged for static models: it pre-cuts text by `max_length * median_token_length` characters, cuts to `max_length` ids, and drops `unk_id` tokens.

`tokenize_teacher` instead:

- runs the loaded tokenizer pipeline (added tokens, normalizer, pre-tokenizer, then WordPiece or Unigram/Viterbi), reusing the same implementation as `tokenize`;
- keeps `unk_id` tokens, including unknown words and literal `<unk>`/`[UNK]` tokens;
- returns at most the first `max_length` ids (`0` returns `[]`), with no character-count pre-truncation;
- adds no special tokens or padding and ignores `post_processor`, leaving wrapping to the caller.

Pass the content budget (`max_seq_len - 2`) as `max_length`, then wrap and pad in the caller. BERT uses `[CLS]` and `[SEP]`; XLM-RoBERTa uses `<s>` (id 0) and `</s>` (id 2), whose literal text inside `text` is tokenized by Unigram like any other vocab piece:

```blood
let tokenizer = m2v_bd.Tokenizer.from_json(std.sys.Fs.read(files.tokenizer)?)?
let content = tokenizer.tokenize_teacher(text, max_seq_len - 2)
let seq: Vec<u32> = [bos_id] // 0 for `<s>`, or the BERT `[CLS]` id
seq.append_cloned(content)
seq.push(eos_id) // 2 for `</s>`, or the BERT `[SEP]` id
```

`tokenize_teacher` does not add padding masks, token type ids, or pair sequences, and does not apply `post_processor`.

### Reference checks

`tools/check_teacher_tokenizer.py` checks `tokenize_teacher` and caller-side wrapping against Python `tokenizers==0.22.2` (padding and truncation disabled for content ids, then sliced to `max_length`; `tokenizers` truncation plus `post_processor` for wrapped sequences). It verifies the tokenizer JSON SHA-256 of each cached snapshot and downloads nothing. Pinned fixtures:

- `optimum-intel-internal-testing/tiny-random-xlm-roberta` at `6f420d7386861f787448a3ecc1e3ecb8c64ddc90` (Unigram)
- `optimum-intel-internal-testing/tiny-xlm-roberta` at `771f2933e68e28539c4c855bc679336459f8bb3d` (Unigram)
- `sentence-transformers/all-MiniLM-L6-v2` at `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (WordPiece)
- `BAAI/bge-base-en-v1.5` at `a5beb1e3e68b9ab74eb54cfd186867f64f240e1a` (WordPiece)

It also checks synthetic WordPiece and Unigram tokenizers. Run with the pinned package version:

```sh
uv run --offline --with tokenizers==0.22.2 python tools/check_teacher_tokenizer.py
# release-mode probe:
uv run --offline --with tokenizers==0.22.2 python tools/check_teacher_tokenizer.py --release
```

`blood test -k teacher` runs the Blood teacher tests, including the cached pinned XLM-R fixtures when they are present in `$HF_HOME/hub` or `~/.cache/huggingface/hub`.
