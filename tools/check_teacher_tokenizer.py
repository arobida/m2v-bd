#!/usr/bin/env python3
"""Reference check for `Tokenizer.tokenize_teacher` against Python `tokenizers`.

Pinned reference environment (offline wheels in uv cache):
    uv run --offline --with tokenizers==0.22.2 python tools/check_teacher_tokenizer.py

Requires the pinned Hugging Face snapshot fixtures to already be in the local HF
cache (`$HF_HOME/hub` or `~/.cache/huggingface/hub`); nothing is downloaded.
Writes a temporary Blood probe binary and removes it on exit. `--release` builds
the probe with `blood build --release`; `--probe-binary` reuses an existing build.
"""

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

import tokenizers
from tokenizers import Tokenizer

TOKENIZERS_VERSION = "0.22.2"

# Pinned HF model fixtures (repo id, commit, tokenizer.json SHA-256).
CACHED_MODELS = [
    {
        "kind": "unigram",
        "repo": "optimum-intel-internal-testing/tiny-random-xlm-roberta",
        "commit": "6f420d7386861f787448a3ecc1e3ecb8c64ddc90",
        "sha256": "91442440b17efb24b2c9aa4a79431be606ba0a850b0cba1ff408e30707ece947",
        "bos": "<s>",
        "eos": "</s>",
    },
    {
        "kind": "unigram",
        "repo": "optimum-intel-internal-testing/tiny-xlm-roberta",
        "commit": "771f2933e68e28539c4c855bc679336459f8bb3d",
        "sha256": "91442440b17efb24b2c9aa4a79431be606ba0a850b0cba1ff408e30707ece947",
        "bos": "<s>",
        "eos": "</s>",
    },
    {
        "kind": "wordpiece",
        "repo": "sentence-transformers/all-MiniLM-L6-v2",
        "commit": "1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
        "sha256": "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
        "bos": "[CLS]",
        "eos": "[SEP]",
    },
    {
        "kind": "wordpiece",
        "repo": "BAAI/bge-base-en-v1.5",
        "commit": "a5beb1e3e68b9ab74eb54cfd186867f64f240e1a",
        "sha256": "d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66",
        "bos": "[CLS]",
        "eos": "[SEP]",
    },
]


def template_post_processor(bos: str, bos_id: int, eos: str, eos_id: int) -> dict:
    single = [
        {"SpecialToken": {"id": bos, "type_id": 0}},
        {"Sequence": {"id": "A", "type_id": 0}},
        {"SpecialToken": {"id": eos, "type_id": 0}},
    ]
    return {
        "type": "TemplateProcessing",
        "single": single,
        "pair": single + [
            {"Sequence": {"id": "B", "type_id": 1}},
            {"SpecialToken": {"id": eos, "type_id": 1}},
        ],
        "special_tokens": {
            bos: {"id": bos, "ids": [bos_id], "tokens": [bos]},
            eos: {"id": eos, "ids": [eos_id], "tokens": [eos]},
        },
    }


# Synthetic WordPiece (BERT) and Unigram (SentencePiece Metaspace) pipelines also
# exercised by tokenizer_teacher_tests.blood, verified with tokenizers 0.22.2.
SYNTHETIC_MODELS = [
    {
        "kind": "wordpiece",
        "name": "synthetic-bert-wordpiece",
        "bos": "[CLS]",
        "eos": "[SEP]",
        "json": {
            "version": "1.0",
            "truncation": None,
            "padding": None,
            "added_tokens": [
                {
                    "id": i,
                    "content": s,
                    "single_word": False,
                    "lstrip": False,
                    "rstrip": False,
                    "normalized": False,
                    "special": True,
                }
                for i, s in enumerate(["[UNK]", "[CLS]", "[SEP]", "[PAD]", "[MASK]"])
            ],
            "normalizer": {
                "type": "BertNormalizer",
                "clean_text": True,
                "handle_chinese_chars": True,
                "strip_accents": None,
                "lowercase": True,
            },
            "pre_tokenizer": {"type": "BertPreTokenizer"},
            "post_processor": None,
            "decoder": None,
            "model": {
                "type": "WordPiece",
                "unk_token": "[UNK]",
                "continuing_subword_prefix": "##",
                "max_input_chars_per_word": 100,
                "vocab": {
                    "[UNK]": 0, "[CLS]": 1, "[SEP]": 2, "[PAD]": 3, "[MASK]": 4,
                    "hello": 5, "world": 6, "##s": 7, "wor": 8, "##ld": 9, "!": 10,
                    "a": 11, "b": 12, "un": 13, "##known": 14,
                },
            },
        },
        "post_processor": ("[CLS]", 1, "[SEP]", 2),
        "texts": [
            "HELLO worlds!", "zzqq hello", "", "   \t\n",
            "[UNK] [PAD] [CLS] [SEP] [MASK] zzqq", "[UNKNOWN]", "[UNK]zzqq",
            "unaffordable hello", "[UNK]hello[UNK] [PAD][PAD]",
        ],
    },
    {
        "kind": "unigram",
        "name": "synthetic-sentencepiece-unigram",
        "bos": "<s>",
        "eos": "<pad>",
        "json": {
            "version": "1.0",
            "truncation": None,
            "padding": None,
            "added_tokens": [],
            "normalizer": None,
            "pre_tokenizer": {
                "type": "Metaspace",
                "replacement": "▁",
                "prepend_scheme": "always",
                "split": True,
            },
            "post_processor": None,
            "decoder": None,
            "model": {
                "type": "Unigram",
                "unk_id": 0,
                "vocab": [
                    ["<unk>", 0.0], ["▁", -2.0], ["a", -1.0], ["b", -1.0],
                    ["ab", -2.0], ["▁a", -1.5], ["xy", -1.0], ["<pad>", -0.5],
                    ["<s>", -0.5], ["▁xy", -0.8],
                ],
            },
        },
        "post_processor": ("<s>", 8, "<pad>", 7),
        "texts": ["ab", "ab xy", "qqa", "🙂🙂", "", "   ", "<pad> <s>", "abxy"],
    },
]

COMMON_TEXTS = [
    "hello world",
    "Hello, World! This is a test.",
    "",
    "   ",
    "\t\n  \r ",
    "<s> </s> <pad> <unk>",
    "<s><s></s><pad><unk>",
    "[CLS] [SEP] [UNK] [PAD] [MASK]",
    "[UNK] [PAD] [UNK]",
    "[UNK]hello[UNK] [PAD][PAD]",
    "🎉🎉 zzzqxx unknown",
    "zzqqxx 🎉🎉🎉 qwertyuiopasdfghjklzxcvbnm",
    "héllo wörld café naïve 中文字符 こんにちは 안녕하세요",
    "unaffordable indistinguishable anticonstitutionnellement",
    "word " * 300,
    "a" * 250,
    "supercalifragilisticexpialidocious extraordinaire",
]

MAX_LENGTHS = [0, 1, 2, 5, 16, 512]
WRAP_MAX_SEQ_LENGTHS = [2, 3, 4, 8, 16, 128]

PROBE_SOURCE = r'''namespace m2v_bd

pub fn main() -> u8 {
    provide { std.sys.Host } {
        try {
            let a = std.os.args()
            let t = Tokenizer.from_json(std.sys.Fs.read(a[0])?)?
            let input = std.sys.Fs.read_text(a[1])?
            let out = ""
            for line in input.lines() {
                if line.is_empty() { continue }
                let c = std.json.Cursor.new(line)
                let max = c.field("max")?.as_u64()?
                let text = c.field("text")?.as_str()?
                let ids = t.tokenize_teacher(text, max)
                for i in 0..ids.len() {
                    if i > 0 { out.push(",") }
                    out.push(std.text.show(ids[i]))
                }
                out.push("\n")
            }
            std.sys.Stdio.write_out(out)?
            0
        } catch {
            BadTokenizer { message } => { std.sys.Stdio.eprintln("bad tokenizer: $message"); 1 },
            std.sys.IoError { .. } => { std.sys.Stdio.eprintln("io error"); 1 },
            _ => { std.sys.Stdio.eprintln("probe failed"); 1 },
        }
    }
}
'''


def hf_hub_dir() -> pathlib.Path:
    if os.environ.get("HF_HOME"):
        return pathlib.Path(os.environ["HF_HOME"]) / "hub"
    return pathlib.Path.home() / ".cache" / "huggingface" / "hub"


def cached_tokenizer_path(spec: dict) -> pathlib.Path:
    folder = hf_hub_dir() / ("models--" + spec["repo"].replace("/", "--"))
    path = folder / "snapshots" / spec["commit"] / "tokenizer.json"
    if not path.is_file():
        raise SystemExit(f"missing cached fixture: {path} (nothing downloaded)")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != spec["sha256"]:
        raise SystemExit(f"sha256 mismatch for {path}: got {digest}, want {spec['sha256']}")
    return path


def build_probe(repo: pathlib.Path, tmp: pathlib.Path, release: bool) -> pathlib.Path:
    src = tmp / "src"
    src.mkdir()
    for f in repo.glob("[!.]*.blood"):
        if not f.name.endswith("_tests.blood") and f.name != "workspace.blood":
            shutil.copy(f, src)
    shutil.copy(repo / "package.lock", src)
    (src / "teacher_probe_main.blood").write_text(PROBE_SOURCE)
    binary = tmp / "teacher-probe"
    cmd = ["blood", "build", "main", "-o", str(binary)]
    if release:
        cmd.append("--release")
    proc = subprocess.run(cmd, cwd=src, capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"blood build failed:\n{proc.stdout}\n{proc.stderr}")
    return binary


def run_probe(binary: pathlib.Path, tokenizer_path: pathlib.Path, reqs: list, tmp: pathlib.Path) -> list:
    req_file = tmp / "requests.jsonl"
    with req_file.open("w", encoding="utf-8") as f:
        for r in reqs:
            f.write(json.dumps({"max": r["max"], "text": r["text"]}) + "\n")
    proc = subprocess.run([str(binary), str(tokenizer_path), str(req_file)], capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"probe failed on {tokenizer_path}: {proc.stderr}")
    lines = proc.stdout.splitlines()
    if len(lines) != len(reqs):
        raise SystemExit(f"probe returned {len(lines)} lines for {len(reqs)} requests")
    return [[int(x) for x in line.split(",")] if line else [] for line in lines]


def check_model(binary: pathlib.Path, tokenizer_path: pathlib.Path, texts: list, bos_id: int, eos_id: int, tmp: pathlib.Path) -> tuple:
    oracle = Tokenizer.from_file(str(tokenizer_path))
    oracle.no_padding()
    oracle.no_truncation()

    reqs = [{"text": s, "max": m} for s in texts for m in MAX_LENGTHS]
    wrap_budgets = sorted({msl - 2 for msl in WRAP_MAX_SEQ_LENGTHS})
    wrap_reqs = [{"text": s, "max": b} for b in wrap_budgets for s in texts]
    got_reqs = run_probe(binary, tokenizer_path, reqs + wrap_reqs, tmp)
    teacher_got = got_reqs[: len(reqs)]
    n_teacher = len(teacher_got)
    content_by_budget = {
        b: got_reqs[n_teacher + bi * len(texts): n_teacher + (bi + 1) * len(texts)]
        for bi, b in enumerate(wrap_budgets)
    }

    failures = []
    for req, got in zip(reqs, teacher_got):
        want = oracle.encode(req["text"], add_special_tokens=False).ids[: req["max"]]
        if got != want:
            failures.append({"kind": "teacher", "text": req["text"][:60], "max": req["max"], "got": got[:30], "want": want[:30]})

    for msl in WRAP_MAX_SEQ_LENGTHS:
        trunc_tok = Tokenizer.from_file(str(tokenizer_path))
        trunc_tok.no_padding()
        trunc_tok.enable_truncation(max_length=msl)
        budget = msl - 2
        for i, s in enumerate(texts):
            got = [bos_id] + content_by_budget[budget][i] + [eos_id]
            want = trunc_tok.encode(s, add_special_tokens=True).ids
            if got != want:
                failures.append({"kind": "wrap", "text": s[:60], "max_seq_len": msl, "got": got, "want": want})

    return len(reqs), len(WRAP_MAX_SEQ_LENGTHS) * len(texts), failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="build the temporary Blood probe with --release")
    parser.add_argument("--probe-binary", type=pathlib.Path, help="use an already built probe binary")
    parser.add_argument("--json-report", type=pathlib.Path, help="also write the JSON report to this path")
    args = parser.parse_args()

    if tokenizers.__version__ != TOKENIZERS_VERSION:
        raise SystemExit(f"expected tokenizers=={TOKENIZERS_VERSION}, got {tokenizers.__version__}")

    repo = pathlib.Path(__file__).resolve().parent.parent
    report = {
        "api": "Tokenizer.tokenize_teacher(t: Tokenizer, text: str, max_length: u64) -> Vec<u32>",
        "tokenizers_version": tokenizers.__version__,
        "release_probe": args.release,
        "models": [],
        "teacher_checks": 0,
        "wrapping_checks": 0,
        "failures": [],
    }

    with tempfile.TemporaryDirectory(prefix="m2v-teacher-check-") as td:
        tmp = pathlib.Path(td)
        binary = args.probe_binary or build_probe(repo, tmp, args.release)

        specs = []
        for spec in CACHED_MODELS:
            path = cached_tokenizer_path(spec)
            raw_tok = Tokenizer.from_file(str(path))
            specs.append((spec["kind"], spec["repo"], spec, path, raw_tok.token_to_id(spec["bos"]), raw_tok.token_to_id(spec["eos"]), COMMON_TEXTS))
        for spec in SYNTHETIC_MODELS:
            data = dict(spec["json"])
            b, bi, e, ei = spec["post_processor"]
            data["post_processor"] = template_post_processor(b, bi, e, ei)
            path = tmp / f"{spec['name']}.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            specs.append((spec["kind"], spec["name"], spec, path, bi, ei, spec["texts"]))

        for kind, label, spec, path, bos_id, eos_id, texts in specs:
            assert bos_id is not None and eos_id is not None
            tc, wc, fails = check_model(binary, path, texts, bos_id, eos_id, tmp)
            entry = {
                "kind": kind, "teacher_checks": tc, "wrapping_checks": wc, "failures": len(fails),
            }
            if "repo" in spec:
                entry.update({"repo": spec["repo"], "commit": spec["commit"], "tokenizer_json_sha256": spec["sha256"]})
            else:
                entry["name"] = spec["name"]
            report["models"].append(entry)
            report["teacher_checks"] += tc
            report["wrapping_checks"] += wc
            report["failures"].extend([{"model": label, **f} for f in fails[:5]])

    report_text = json.dumps(report, indent=2)
    if args.json_report:
        args.json_report.write_text(report_text + "\n", encoding="utf-8")
    print(report_text)
    return 1 if report["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
