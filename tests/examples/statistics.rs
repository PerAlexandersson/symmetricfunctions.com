//! Count the two statistics on the same permutation in one-line notation.
use combinatoric_core::Graph;
use combpoly::permutation::{all_permutations_iter, contains_pattern, cycle_type};
use serde_json::json;

fn main() {
    let mut cases = vec![];
    for n in 0..=8 {
        let mut rows = vec![vec![0; n + 1]; 5];
        for word in all_permutations_iter(n as u8) {
            let big = word.windows(2).filter(|p| p[0] > p[1] + 1).count();
            let avoids = !contains_pattern(&word, &[1, 3, 2]);
            if avoids {
                rows[0][big] += 1;
                if !contains_pattern(&word, &[1, 2, 3]) {
                    rows[2][big] += 1;
                }
            }
            if !contains_pattern(&word, &[3, 2, 1]) {
                rows[1][big] += 1;
            }
            if cycle_type(&word).iter().all(|&m| m >= 3) {
                let des = word.windows(2).filter(|p| p[0] > p[1]).count();
                let exc = word
                    .iter()
                    .enumerate()
                    .filter(|(i, v)| **v as usize > i + 1)
                    .count();
                rows[3][des] += 1;
                rows[4][exc] += 1;
            }
        }
        for (tag, mut row) in ["b132", "b321", "pair", "des", "exc"].iter().zip(rows) {
            if (tag.starts_with('b') && n < 3) || (*tag == "pair" && n != 7) {
                continue;
            }
            while row.len() > 1 && row.last() == Some(&0) {
                row.pop();
            }
            cases
                .push(json!({"id":format!("{tag}-{n}"),"input":[n],"values":{"coefficients":row}}));
        }
    }
    let edges: Vec<_> = (0..4)
        .flat_map(|i| (i + 1..4).map(move |j| (i, j + 4)))
        .collect();
    for (tag, n, graph) in [
        ("path", 6, Graph::path(6)),
        ("staircase", 4, Graph::new(8, &edges)),
    ] {
        cases.push(
            json!({"id":tag,"input":[n],"values":{"coefficients":graph.matching_polynomial()}}),
        );
    }
    for n in 1..=4 {
        let row = Graph::ladder(n).acyclic_sink_polynomial();
        cases.push(json!({"id":format!("ladder-{n}"),"input":[n],"values":{"coefficients":row}}));
    }
    println!("{}", json!(cases));
}
