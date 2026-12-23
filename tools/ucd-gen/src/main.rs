use unicode_categories::UnicodeCategories;
use unicode_normalization_alignments::{UnicodeNormalization, char::canonical_combining_class as ccc};

fn chars() -> impl Iterator<Item = char> {
    (0..=0x10FFFFu32).filter_map(char::from_u32)
}

fn ranges(f: impl Fn(char) -> u32) -> Vec<(u32, u32, u32)> {
    let mut out: Vec<(u32, u32, u32)> = vec![];
    for c in chars() {
        let (cp, v) = (c as u32, f(c));
        if v == 0 {
            continue;
        }
        match out.last_mut() {
            Some(r) if r.1 + 1 == cp && r.2 == v => r.1 = cp,
            _ => out.push((cp, cp, v)),
        }
    }
    out
}

fn array(name: &str, v: &[u32]) {
    println!("const {name}: [u32; {}] = [", v.len());
    for line in v.chunks(12) {
        let s: Vec<String> = line.iter().map(|x| x.to_string()).collect();
        println!("    {},", s.join(", "));
    }
    println!("]\n");
}

fn table(name: &str, r: &[(u32, u32, u32)]) {
    array(&format!("{name}_LO"), &r.iter().map(|x| x.0).collect::<Vec<_>>());
    array(&format!("{name}_HI"), &r.iter().map(|x| x.1).collect::<Vec<_>>());
}

fn main() {
    println!("// GENERATED, do not edit. Source: unicode-normalization-alignments 0.1.12 (NFD, NFC, combining class),");
    println!("// unicode_categories 0.1.1 (Mn, Other, Punctuation), regex 1.11.1 (word), rustc 1.100.1 std (to_lowercase, is_whitespace).");
    println!("namespace m2v_bd\n");

    let (mut from, mut at, mut to) = (vec![], vec![], vec![]);
    for c in chars().filter(|&c| !(0xAC00..=0xD7A3).contains(&(c as u32))) {
        let d: Vec<u32> = std::iter::once(c).nfd().map(|(d, _)| d as u32).collect();
        if d != [c as u32] {
            from.push(c as u32);
            at.push(to.len() as u32);
            to.extend(d);
        }
    }
    at.push(to.len() as u32);
    array("DECOMP_FROM", &from);
    array("DECOMP_AT", &at);
    array("DECOMP_TO", &to);

    // Primary composites, sorted by first then second character. Hangul is algorithmic.
    let seconds: std::collections::BTreeSet<char> = chars()
        .filter(|&c| !(0xAC00..=0xD7A3).contains(&(c as u32)))
        .flat_map(|c| std::iter::once(c).nfd().map(|(d, _)| d).skip(1).collect::<Vec<_>>())
        .collect();
    let (mut first, mut second, mut to) = (vec![], vec![], vec![]);
    for a in chars() {
        for &b in &seconds {
            if let Some(c) = unicode_normalization_alignments::char::compose(a, b) {
                first.push(a as u32);
                second.push(b as u32);
                to.push(c as u32);
            }
        }
    }
    array("COMP_FIRST", &first);
    array("COMP_SECOND", &second);
    array("COMP_TO", &to);

    let r = ranges(|c| ccc(c) as u32);
    table("CCC", &r);
    array("CCC_VALUE", &r.iter().map(|x| x.2).collect::<Vec<_>>());
    table("MARK", &ranges(|c| c.is_mark_nonspacing() as u32));
    table("OTHER", &ranges(|c| c.is_other() as u32));
    table("PUNCT", &ranges(|c| c.is_punctuation() as u32));
    let word = regex::Regex::new(r"^\w$").unwrap();
    table("WORD", &ranges(|c| word.is_match(c.encode_utf8(&mut [0; 4])) as u32));
    table("SPACE", &ranges(|c| c.is_whitespace() as u32));

    let (mut from, mut to) = (vec![], vec![]);
    for c in chars() {
        let l: Vec<char> = c.to_lowercase().collect();
        if l == [c] {
            continue;
        }
        if l.len() == 1 {
            from.push(c as u32);
            to.push(l[0] as u32);
        } else {
            // The only multi-char lowercase mapping; unicode_tables_lower handles it by hand.
            assert_eq!((c, &l[..]), ('\u{130}', &['i', '\u{307}'][..]));
        }
    }
    array("LOWER_FROM", &from);
    array("LOWER_TO", &to);

    print!("{}", include_str!("lookup.blood.txt"));
}
