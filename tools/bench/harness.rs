// h <model dir> <texts file> <dense|query|document> <single|batch> <reps>
use model2vec_rs::{model::StaticModel, sparse::{SparseStaticModel, SparseRows}};
use std::{env, fs, hint::black_box, time::Instant};
const P: u64 = 0x100000001b3;
fn mix(h: u64, x: u64) -> u64 { (h ^ x).wrapping_mul(P) }
fn bench<T>(reps: usize, mut run: impl FnMut() -> T, sum: impl Fn(&T) -> u64) {
    let warm = run();
    println!("CHECKSUM {:016x}", sum(&warm));
    drop(warm);
    for _ in 0..reps {
        let t = Instant::now();
        let out = black_box(run());
        let ns = t.elapsed().as_nanos();
        drop(out);
        println!("SAMPLE {ns}");
    }
}
fn main() {
    let a: Vec<String> = env::args().collect();
    let texts: Vec<String> = fs::read_to_string(&a[2]).unwrap().lines().map(str::to_string).collect();
    let single = a[4] == "single";
    let reps: usize = a[5].parse().unwrap();
    let t = Instant::now();
    if a[3] == "dense" {
        let m = StaticModel::from_pretrained(&a[1], None, None, None).unwrap();
        println!("LOAD {}", t.elapsed().as_nanos());
        if a[4] == "flat" {
            return bench(reps, || m.encode_flat_with_args(&texts, m.max_length(), None),
                |v| { let mut h = 0xcbf29ce484222325; for r in v.chunks(m.dim()) { h = mix(h, r.len() as u64); for x in r { h = mix(h, x.to_bits() as u64); } } h });
        }
        bench(reps, || if single { texts.iter().map(|x| m.encode_single(x)).collect::<Vec<_>>() } else { m.encode(&texts) },
            |v| { let mut h = 0xcbf29ce484222325; for r in v { h = mix(h, r.len() as u64); for x in r { h = mix(h, x.to_bits() as u64); } } h });
    } else {
        let m = SparseStaticModel::from_pretrained(&a[1], None, None).unwrap();
        println!("LOAD {}", t.elapsed().as_nanos());
        let c = *m.config().unwrap();
        let query = a[3] == "query";
        let enc = |s: &[String]| -> SparseRows {
            if query { m.encode_query(s, c.max_length, c.norm_coefficient).unwrap() }
            else { m.encode_document(s, c.max_length, c.k1, c.length_exponent, c.pool_exponent).unwrap() }
        };
        bench(reps, || if single { texts.chunks(1).map(|x| enc(x)).collect::<Vec<_>>() } else { vec![enc(&texts)] },
            |v| { let mut h = 0xcbf29ce484222325; for s in v { for w in s.indptr.windows(2) {
                h = mix(h, (w[1] - w[0]) as u64);
                for k in w[0]..w[1] { h = mix(h, s.indices[k] as u64); h = mix(h, s.data[k].to_bits() as u64); } } } h });
    }
}
