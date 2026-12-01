use std::collections::HashMap;
use std::io::Read;

fn main() {
    let mut s = String::new();
    std::io::stdin().read_to_string(&mut s).unwrap();
    let mut freq: HashMap<i64, usize> = HashMap::new();
    for line in s.lines() {
        let n: i64 = line.trim().parse().unwrap();
        *freq.entry(n).or_insert(0) += 1;
    }
    let mut v: Vec<(i64, usize)> = freq.into_iter().collect();
    // by count desc, then id asc for deterministic tie-breaking
    v.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    for (id, c) in v.iter().take(6) {
        eprintln!("id={} count={}", id, c);
    }
    let top3: i64 = v.iter().take(3).map(|(id, _)| id).product();
    println!("part1={}", top3);

    // part 2: three least common; ascending count, then id desc tie-break (test below)
    let mut w = v.clone();
    w.sort_by(|a, b| a.1.cmp(&b.1).then(a.0.cmp(&b.0)));
    for (id, c) in w.iter().take(6) {
        eprintln!("LOW id={} count={}", id, c);
    }
    let bot3: i64 = w.iter().take(3).map(|(id, _)| id).product();
    println!("part2={}", bot3);
}
