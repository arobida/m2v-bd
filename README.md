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

- Hub downloads need `curl` and are cached in `~/.cache/m2v-bd` (or `$XDG_CACHE_HOME/m2v-bd`). No token is sent, so download private models yourself and pass the folder.
- Loading a `tokenizer.json` of 4 MiB or more with a Unigram model saves the parsed vocab in `vocab/` under that cache directory (about 18 MB for the multilingual model), so later runs start much faster. Each model gets its own file, matched by the content of its `tokenizer.json`, and the four most recently used are kept. The folder is safe to delete.
- Supported tokenizers: WordPiece with BERT normalization, Unigram, and BPE. Unigram and BPE work with Metaspace, ByteLevel, WhitespaceSplit and Split pre-tokenizers, and with SentencePiece `Precompiled` normalizers. Added tokens work with all their flags. Anything else is refused with an error.
- Blood library API: `resolve_model_files` and `Encoder`, documented below. The Rust and Python library APIs are not reproduced.
- Left out on purpose: int8 quantization of a loaded model, which only makes a single run slower. Use a model published as int8, such as `minishlab/blink-8M-int8`.

`unicode_tables.blood` is generated: `cargo run --release --manifest-path tools/ucd-gen/Cargo.toml > unicode_tables.blood`.

See `THIRD_PARTY_LICENSES` for the original project's license.

## Use as a package

m2v_bd can also be a dependency of another Blood program, which calls `resolve_model_files` and `Encoder` directly. Add it to your `package.blood`:

```blood
Package {
    name: "demo"
    entry: "demo.main"
    deps: [Dep { name: "m2v_bd", source: .Git { url: "https://github.com/arobida/m2v-bd.git", tag: "v0.1.0" }, caps: [.Fs, .Env, .Process, .Scheduler] }]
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
