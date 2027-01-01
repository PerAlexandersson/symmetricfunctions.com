//! The story gives the recurrence. The underlying graph family is unspecified.
use combpoly::permutation::all_stirling_permutations;
use serde_json::json;
use sym_poly_core::UnivariatePolynomial as Poly;

fn main() {
    let mut cases = vec![];
    let mut rows = vec![
        Poly::new(vec![1i64, 1]),
        Poly::new(vec![1, 3]),
        Poly::new(vec![1, 4, 3]),
    ];
    for n in 3..10 {
        let p = rows[n - 1].clone() + Poly::monomial(1, 3) * rows[n - 2].clone()
            - Poly::monomial(1, 2) * rows[n - 3].clone();
        rows.push(p);
    }
    for (n, p) in rows.iter().enumerate() {
        cases.push(json!({"id":format!("story{n}"),"input":[n],"values":{"coefficients":p.coefficients()}}));
    }
    for n in 1..=6 {
        let mut row = vec![0; n + 1];
        for word in all_stirling_permutations(n as u8) {
            let internal = word.windows(2).filter(|pair| pair[0] > pair[1]).count();
            row[internal + 1] += 1;
        }
        cases.push(json!({"id":format!("stirling{n}"),"input":[n],
        "values":{"coefficients":row[1..],"withFinal":row}}));
    }
    println!("{}", json!(cases));
}
