# Benchmarks

`python3 tools/bench/run.py "why this run is needed"` measures the current source and model2vec-rs side by side and compares them with the latest saved run. Older builds are never run again.

Each run gets a directory named after its start time:

- `report.md`: why it was run, the differences from the previous run explained, and all results
- `results.jsonl`: the run's details on the first line, then one result per line

The script lists the differences but cannot know their cause: replace the TODO in `report.md` with the explanation.

- It takes about three minutes. Run nothing heavy meanwhile.
- Commit the directory it writes together with the change they measure.
- Every run times Rust again because the machine is never equally busy. Compare the Blood ÷ Rust ratios between runs, not the milliseconds.

## Encoding modes

- `flat`: all vectors in one buffer, on all threads (`encode_batch`)
- `batch`: one vector per text, on all threads
- `single`: one text at a time, on one thread

## Setup on a new machine

The script reads models, texts and model2vec-rs from `~/.cache/m2v-bd-bench`:

- `rust/`: a clone of https://github.com/MinishLab/model2vec-rs at commit `28900b1`
- `models/`: one folder per model named in `tools/bench/run.py`, each with `tokenizer.json`, `model.safetensors` and `config.json`
- `data/`: put https://norvig.com/big.txt there, then run `tools/bench/prep.py ~/.cache/m2v-bd-bench/data` (needs `pyarrow` and `huggingface_hub`). The code texts come from the local cargo registry, so they differ between machines; a run warns when its texts are not those of the previous one.
