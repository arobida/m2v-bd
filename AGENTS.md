This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).
Run benchmarks only with `python3 tools/bench/run.py "why this run is needed"`: it saves each run in its own directory of `docs/benchmarks` and compares it with the previous one. Then replace the TODO in its `report.md` with what caused the differences. Never re-run older builds.
