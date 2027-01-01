//! Count semistandard fillings with the same upper flag in every row.
use serde_json::{json, Value};
use sym_poly_multipoly::flagged_skew_tableaux;

fn count(outer: &[u32], inner: &[u32], bound: u32) -> i64 {
    let flags = vec![bound; outer.len()];
    flagged_skew_tableaux(outer, inner, &flags).len() as i64
}

// Multiply the series by (1-z)^(d+1), retaining terms through degree d.
fn numerator(mut values: Vec<i64>) -> Vec<i64> {
    for _ in 0..values.len() {
        for j in (1..values.len()).rev() {
            values[j] -= values[j - 1];
        }
    }
    while values.last() == Some(&0) {
        values.pop();
    }
    values
}

fn alphabet(id: &str, outer: &[u32], inner: &[u32]) -> Value {
    let size = outer.iter().sum::<u32>() - inner.iter().sum::<u32>();
    let counts: Vec<_> = (1..=size + 1).map(|r| count(outer, inner, r)).collect();
    let mut values = json!({"W": numerator(counts.clone())});
    if !inner.is_empty() {
        values["counts"] = json!(counts);
    }
    json!({"id": id, "input":[outer,inner], "values":values})
}

fn main() {
    // Stretch zero gives the empty filling. The displayed polynomial
    // has degree four. Keep a sixth value as an independent check.
    let mut v = vec![1];
    for n in 1..=5 {
        v.push(count(&[3 * n, 2 * n], &[n], 3));
    }
    let h = numerator(v[..5].to_vec());
    let mut differences = v.clone();
    for _ in 0..5 {
        differences = differences.windows(2).map(|p| p[1] - p[0]).collect();
    }
    assert_eq!(differences, [0]);
    println!(
        "{}",
        json!([
            alphabet("22", &[2,2], &[]),
            alphabet("32", &[3,2], &[]),
            alphabet("skew", &[5,3], &[2]),
            {"id":"stretch","input":[[3,2],[1],3],"values":{"counts":v,"h":h}},
        ])
    );
}
