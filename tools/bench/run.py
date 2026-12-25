"""run.py "WHY": benchmarks this build against model2vec-rs, saves the run in its own
directory of docs/benchmarks and compares it with the latest saved run.
Setup: docs/benchmarks/README.md."""
import datetime, hashlib, json, os, pathlib, shutil, statistics as st, subprocess, sys, tempfile, time

REPO = pathlib.Path(__file__).resolve().parents[2]
HERE, OUT = REPO / "tools/bench", REPO / "docs/benchmarks"
WORK = pathlib.Path.home() / ".cache/m2v-bd-bench"
DATA, MODELS, RUST = WORK / "data", WORK / "models", WORK / "rust"
CLI = [
    ("One text, potion-base-2M", "potion-base-2M", None),
    ("One text, potion-base-8M", "potion-base-8M", None),
    ("One text, potion-base-32M", "potion-base-32M", None),
    ("One text, multilingual-128M", "potion-multilingual-128M", None),
    ("100k queries to JSON, 2M", "potion-base-2M", "english-queries-batch"),
    ("4k documents to JSON, 8M", "potion-base-8M", "english-docs-batch"),
    ("4k code documents to JSON, code-16M-v2", "potion-code-16M-v2", "code-docs-batch"),
    ("4k code documents to JSON, blink-code-16M", "blink-code-16M", "code-docs-batch"),
]
# model, kind, corpus, passes per process
ENCODE = [
    ("potion-base-2M", "dense", "english", 7),
    ("potion-base-8M", "dense", "english", 7),
    ("potion-base-32M", "dense", "english", 7),
    ("blink-8M-int8", "dense", "english", 7),
    ("potion-code-16M-v2", "dense", "code", 2),
    ("blink-code-16M", "dense", "code", 2),
    ("blink-code-16M-int8", "dense", "code", 2),
    ("potion-multilingual-128M", "dense", "multi", 2),
    ("shimmer", "query", "english", 7),
    ("shimmer", "document", "english", 7),
]

EXPLAIN = "TODO: say what in the code caused each difference, and which are only noise."


def sh(*cmd, cwd=REPO):
    return subprocess.run([str(c) for c in cmd], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def digest(files):
    h = hashlib.sha256()
    for f in sorted(files):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()[:12]


def sources():
    return [f for f in REPO.glob("[!.]*.blood") if not f.name.endswith("_tests.blood")] + [REPO / "package.lock"]


def build(tmp):
    """Builds both tools and both encoding harnesses: {name: {rust, blood}}."""
    (RUST / "examples").mkdir(exist_ok=True)
    shutil.copy(HERE / "harness.rs", RUST / "examples/harness.rs")
    sh("cargo", "build", "--release", "--features", "cli", "--bins", "--example", "harness", cwd=RUST)
    sh("blood", "build", "main", "-o", tmp / "tool")
    src = tmp / "src"
    src.mkdir()
    for f in sources():
        shutil.copy(f, src)
    shutil.copy(HERE / "harness.blood.txt", src / "main.blood")
    sh("blood", "build", "main", "-o", tmp / "harness", cwd=src)
    rel = RUST / "target/release"
    return {"tool": {"rust": rel / "model2vec-rs", "blood": tmp / "tool"},
            "harness": {"rust": rel / "examples/harness", "blood": tmp / "harness"}}


def order(i):
    return ("rust", "blood") if i % 2 else ("blood", "rust")


def bench_cli(bins, tmp):
    ms = {n: {"rust": [], "blood": []} for n, _, _ in CLI}
    mb = {n: {"rust": [], "blood": []} for n, _, _ in CLI}
    same = {}
    for r in range(11):
        for i, (n, model, texts) in enumerate(CLI):
            for who in order(r + i):
                out = tmp / f"{who}.out"
                cmd = [bins[who], "encode", DATA / f"{texts}.txt", MODELS / model, "--output", out] if texts else [bins[who], "encode-single", "hello world", MODELS / model]
                with open(os.devnull if texts else out, "w") as stdout:
                    t = time.perf_counter()
                    p = subprocess.Popen(cmd, stdout=stdout)
                    _, status, usage = os.wait4(p.pid, 0)
                    ms[n][who].append((time.perf_counter() - t) * 1e3)
                assert status == 0, (who, n)
                mb[n][who].append(usage.ru_maxrss / 1e6)  # bytes on macOS
            if r == 0:
                same[n] = (tmp / "rust.out").read_bytes() == (tmp / "blood.out").read_bytes()
    return {n: {**{f"{w}_ms": round(st.median(ms[n][w]), 2) for w in ms[n]},
                **{f"{w}_mb": round(st.median(mb[n][w]), 1) for w in mb[n]}, "same_output": same[n]} for n in ms}


def bench_encode(bins):
    res = {}
    for model, kind, corpus, reps in ENCODE:
        for mode in ("flat", "batch", "single"):
            if mode == "flat" and kind != "dense":
                continue
            for work in ("queries", "docs"):
                texts = DATA / f"{corpus}-{work}-{'single' if mode == 'single' else 'batch'}.txt"
                ns, check = {"rust": [], "blood": []}, {}
                for r in range(3):
                    for who in order(r):
                        for line in sh(bins[who], MODELS / model, texts, kind, mode, reps).split("\n"):
                            f = line.split()
                            if f[0] == "SAMPLE": ns[who].append(int(f[1]))
                            if f[0] == "CHECKSUM": check[who] = int(f[1], 16 if who == "rust" else 10)
                res[f"{model} {kind} {work} {mode}"] = {
                    **{f"{w}_ms": round(min(ns[w]) / 1e6, 2) for w in ns}, "same_output": check["rust"] == check["blood"]}
    return res


def ratio(c):
    return c["blood_ms"] / c["rust_ms"]


def changes(run, old):
    """The tasks whose ratio to Rust moved by 10% or more, largest first."""
    moved = [(ratio(c) / ratio(old[part][n]) - 1, n, ratio(old[part][n]), ratio(c))
             for part in ("cli", "encode") for n, c in run[part].items() if n in old[part]]
    return [f"- **{n}**: {was:.2f} → {now:.2f} ({'slower' if d > 0 else 'faster'} by {abs(d):.0%})"
            for d, n, was, now in sorted(moved, key=lambda m: -abs(m[0])) if abs(d) >= 0.1]


def report(run, old):
    lines = [f"# Benchmark {run['date']}", "", "## Why it was run", "", run["why"], "",
             "## What was measured", "",
             f"- Build: commit `{run['commit']}`{' plus uncommitted changes' if run['dirty'] else ''}, source `{run['source']}`",
             f"- Compared with: {'the run of ' + old['date'] + ', source `' + old['source'] + '`' if old else 'Rust only, as no earlier run is saved'}",
             f"- Machine load at the start: {run['load']}", "",
             "Ratio is Blood time ÷ Rust time in the same run; below 1 means Blood is faster. Compare ratios between runs, not ms: the machine is never equally busy.", "",
             "## Differences explained", ""]
    if old:
        if old["data"] != run["data"]:
            lines += ["**The benchmark texts changed since the previous run, so the two do not compare.**", ""]
        moved = changes(run, old)
        lines += ["Ratios that moved by 10% or more:", "", *moved] if moved else ["No ratio moved by 10% or more."]
        lines += [""]
    lines += [EXPLAIN]
    for part, title in (("cli", "Command line, start to finish (median)"), ("encode", "Encoding only (best pass)")):
        lines += ["", f"## {title}", "", "| Task | Rust ms | Blood ms | Previous Blood ms | Ratio | Previous ratio | Same output as Rust |", "|---|---|---|---|---|---|---|"]
        for n, c in run[part].items():
            o = old[part].get(n) if old else None
            was, before = (f"{o['blood_ms']:.1f}", f"{ratio(o):.2f}") if o else ("–", "–")
            lines.append(f"| {n} | {c['rust_ms']:.1f} | {c['blood_ms']:.1f} | {was} | {ratio(c):.2f} | {before} | {'yes' if c['same_output'] else 'no'} |")
    return "\n".join(lines) + "\n"


def load(path):
    run, *rows = [json.loads(line) for line in path.read_text().splitlines()]
    run |= {"cli": {}, "encode": {}}
    for row in rows:
        run[row.pop("part")][row.pop("task")] = row
    return run


def save(run):
    saved = sorted(OUT.glob("*/results.jsonl"))
    old = load(saved[-1]) if saved else None
    out = OUT / run["date"].replace(" ", "-").replace(":", "")
    out.mkdir(parents=True)
    rows = [{k: v for k, v in run.items() if k not in ("cli", "encode")}]
    rows += [{"part": part, "task": n, **c} for part in ("cli", "encode") for n, c in run[part].items()]
    (out / "results.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    text = report(run, old)
    (out / "report.md").write_text(text)
    print(f"{text}\nSaved {out.relative_to(REPO)}. Now replace the TODO in its report.md.")


def main():
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        sys.exit('usage: python3 tools/bench/run.py "why this run is needed"')
    run = {"why": sys.argv[1].strip(), "date": f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}", "commit": sh("git", "rev-parse", "--short", "HEAD"),
           "dirty": bool(sh("git", "status", "--porcelain", "--", "*.blood", "package.lock")),
           "source": digest(sources()), "data": digest(DATA.glob("*-*.txt")), "load": round(os.getloadavg()[0], 1)}
    with tempfile.TemporaryDirectory() as tmp:
        bins = build(pathlib.Path(tmp))
        run["cli"] = bench_cli(bins["tool"], pathlib.Path(tmp))
        run["encode"] = bench_encode(bins["harness"])
    save(run)


if __name__ == "__main__":
    main()
