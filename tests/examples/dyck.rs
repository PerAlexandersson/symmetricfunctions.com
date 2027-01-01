//! Exact values for the fourteen small boards and the running example.
use combinatoric_core::{matroid::lpm::PrefixLpm, poset::Poset, Graph};
use combpoly::{
    catalan::{
        all_area_sequences, area_sequence_to_hessenberg_function,
        area_sequence_unit_interval_edges, peak_cliques,
    },
    order::bruhat_lower_ideal,
    statistics::{compute, Stat},
};
use serde_json::{json, Value};

fn polynomial(mut coefficients: Vec<i64>) -> Vec<i64> {
    while coefficients.len() > 1 && coefficients.last() == Some(&0) {
        coefficients.pop();
    }
    coefficients
}
fn case(a: &[u8]) -> Value {
    let n = a.len();
    let board = area_sequence_to_hessenberg_function(a).unwrap();
    let cliques = peak_cliques(a);
    let mut used = vec![false; n + 1];
    let top: Vec<u8> = board
        .iter()
        .map(|&row_end| {
            let column = (1..=row_end).rev().find(|&j| !used[j]).unwrap();
            used[column] = true;
            column as u8
        })
        .collect();
    let interval = bruhat_lower_ideal(&top);
    let mut ascents = vec![0; n];
    let mut peaks = vec![0; n];
    for perm in &interval {
        ascents[compute(perm, Stat::Asc)] += 1;
        peaks[compute(perm, Stat::Peak)] += 1;
    }
    let edges = area_sequence_unit_interval_edges(a).unwrap();
    let graph = Graph::new(n, &edges);
    let sinks = graph.acyclic_sink_polynomial();
    let chromatic = graph.chromatic_polynomial();
    // Multiply the chromatic series by (1-t)^(n+1), through degree n.
    let mut w_coefficients: Vec<_> = (0..=n)
        .map(|colors| {
            chromatic
                .iter()
                .rev()
                .fold(0, |acc, &coef| acc * colors as i64 + coef)
        })
        .collect();
    for _ in 0..=n {
        for j in (1..=n).rev() {
            w_coefficients[j] -= w_coefficients[j - 1];
        }
    }

    // The top row comes from the last clique. Keep empty rows.
    let outer: Vec<_> = cliques
        .iter()
        .enumerate()
        .rev()
        .map(|(i, &(_, right))| right - i - 1)
        .collect();
    let inner: Vec<_> = cliques
        .iter()
        .enumerate()
        .rev()
        .map(|(i, &(left, _))| left - i - 1)
        .collect();
    let cells: Vec<_> = inner
        .iter()
        .zip(&outer)
        .enumerate()
        .flat_map(|(row, (&left, &right))| ((left + 1)..=right).map(move |col| (row, col)))
        .collect();
    let mut ordered_pairs = Vec::new();
    for (i, &(row, col)) in cells.iter().enumerate() {
        for (j, &(next_row, next_col)) in cells.iter().enumerate().skip(i + 1) {
            if row <= next_row && col <= next_col {
                ordered_pairs.push((i, j));
            }
        }
    }
    let covers: Vec<_> = ordered_pairs
        .iter()
        .copied()
        .filter(|&(i, j)| {
            let ((row, col), (next_row, next_col)) = (cells[i], cells[j]);
            next_row - row + next_col - col == 1
        })
        .collect();
    let poset = Poset::new(cells.len(), &covers);
    let natural_descents = poset.p_eulerian_polynomial();
    let rooks = Graph::new(cells.len(), &ordered_pairs).independence_polynomial();
    // PrefixLpm uses zero-based closed intervals. The page uses [1,n].
    let intervals: Vec<_> = cliques.iter().map(|&(l, r)| (l - 1, r - 1)).collect();
    let lpm = PrefixLpm::from_intervals(n, &intervals).unwrap();
    assert_eq!(
        rooks.iter().sum::<i64>().to_string(),
        lpm.basis_count().to_string()
    );
    let matroid = lpm.to_matroid();
    let z: Vec<i64> = matroid
        .z_polynomial()
        .into_iter()
        .map(|c| i64::try_from(c).unwrap())
        .collect();
    let mut values = json!({
        "board": board, "permutation": top, "cliques": cliques, "shape": [outer,inner],
        "Q": polynomial(ascents), "P": polynomial(peaks), "S": polynomial(sinks),
        "w": polynomial(w_coefficients), "N": polynomial(natural_descents),
        "R": polynomial(rooks), "Z": z
    });
    if n == 5 {
        let mut flats: Vec<Vec<usize>> = matroid.flats_by_rank()[1]
            .iter()
            .map(|flat| flat.iter().map(|v| v + 1).collect())
            .collect();
        flats.sort();
        values["flats"] = json!(flats);
        let pairs: Vec<_> = (0..n)
            .flat_map(|i| (i + 1..n).map(move |j| (i, j)))
            .filter(|&(i, j)| matroid.rank_of(&[i, j]).unwrap() < 2)
            .map(|(i, j)| [i + 1, j + 1])
            .collect();
        values["dependent"] = json!(pairs);
    }
    let id: String = a.iter().map(u8::to_string).collect();
    json!({"id": id, "input": a, "values": values})
}

fn main() {
    let mut cases: Vec<_> = all_area_sequences(4).iter().map(|a| case(a)).collect();
    cases.push(case(&[0, 1, 2, 2, 3]));
    println!("{}", json!(cases));
}
