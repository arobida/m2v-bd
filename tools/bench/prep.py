import pathlib, sys
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download
D = pathlib.Path(sys.argv[1]); REV = "ea97b8cca4e0e0e19910c43e7f3ee9a60fef3a74"; R = "hakari-bench/NanoMIRACL"
W = {("queries","batch"):(8,100_000),("queries","single"):(8,20_000),("docs","batch"):(256,4_000),("docs","single"):(256,1_000)}
def words(name, text):
    w = text.split()
    for (wl, mode), (n, k) in W.items():
        c = [" ".join(w[i:i+n]) for i in range(0, len(w), n)]
        (D/f"{name}-{wl}-{mode}.txt").write_text("\n".join((c * (k//len(c)+1))[:k]) + "\n")
words("english", (D/"big.txt").read_text())
src = sorted(pathlib.Path.home().glob(".cargo/registry/src/*/*/src/**/*.rs"))
buf, size = [], 0
for f in src:
    t = f.read_text(errors="ignore"); buf.append(t); size += len(t)
    if size > 6_500_000: break
words("code", "\n".join(buf))
langs = ["de","ru","ar","hi","zh","ja","ko","th"]
files = [f for f in HfApi().list_repo_files(R, repo_type="dataset", revision=REV) if f.startswith("corpus/") and f.endswith(".parquet")]
def get(l):
    f = next(f for f in files if pathlib.Path(f).name[:2] == l)
    t = pq.read_table(hf_hub_download(R, f, repo_type="dataset", revision=REV, cache_dir=str(D/"mir")))
    cols = [t.column(c).to_pylist() for c in t.column_names if c in ("title","text")]
    return [" ".join(" ".join(x or "" for x in r).split()) for r in zip(*cols)]
with ThreadPoolExecutor(8) as ex: per = list(ex.map(get, langs))
mixed = [r for rows in zip(*per) for r in rows if r]
print("multilingual passages", len(mixed))
for (wl, mode), (n, k) in W.items():
    c = [r[:40].strip() for r in mixed] if wl == "queries" else mixed
    c = [x for x in c if x]
    (D/f"multi-{wl}-{mode}.txt").write_text("\n".join((c * (k//len(c)+1))[:k]) + "\n")
