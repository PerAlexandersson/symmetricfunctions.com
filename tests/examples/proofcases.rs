//! Finite examples from the graph and matroid proofs.
use combinatoric_core::{
    all_permutations_one_indexed_iter, numeric::binomial_u128, Graph, Partition,
};
use serde_json::{json, Value};
use std::collections::BTreeMap;
use sym_poly_sym::{Basis, SymmetricFunction};

fn bit(e: usize) -> usize {
    1 << (e - 1)
}
fn interval(start: usize, end: usize) -> usize {
    (start..=end).map(bit).sum()
}

// Check the nine cyclic-interval bounds defining the rank-five example.
fn balanced() -> Value {
    let left = [0, interval(2, 3), interval(2, 6)];
    let right = [0, interval(10, 12), interval(8, 12)];
    let bases: Vec<usize> = (0usize..1 << 12)
        .filter(|b| {
            b.count_ones() == 5
                && left.iter().enumerate().all(|(i, l)| {
                    right
                        .iter()
                        .enumerate()
                        .all(|(j, r)| (*b & (l | bit(1) | r)).count_ones() as usize <= i + j + 1)
                })
        })
        .collect();
    let mut weights = [vec![0i64; 3], vec![0; 3], vec![0; 2], vec![0; 2]];
    for &b in &bases {
        let i = usize::from(b & bit(1) != 0);
        let j = usize::from(b & bit(7) != 0);
        weights[2 * i + j][(b & right[1]).count_ones() as usize] += 1;
    }
    let mut delta = vec![0i64; 4];
    for i in 0..2 {
        for j in 0..3 {
            delta[i + j] += weights[2][i] * weights[1][j] - weights[3][i] * weights[0][j];
        }
    }
    assert_eq!(delta.pop(), Some(0));
    let eval = |t: i64| delta.iter().rev().fold(0, |x, &v| t * x + v);

    // Every conditioning contracts, deletes or leaves free each other
    // element. Recursively sum the two fixed choices for a free element.
    for p in 1..=12 {
        for q in p + 1..=12 {
            let other: Vec<_> = (1..=12).filter(|&e| e != p && e != q).collect();
            let mut rows = vec![[0i32; 4]; 3usize.pow(10)];
            for &b in &bases {
                let idx = other
                    .iter()
                    .fold(0usize, |x, &e| 3 * x + usize::from(b & bit(e) != 0));
                let cell = 2 * usize::from(b & bit(p) != 0) + usize::from(b & bit(q) != 0);
                rows[idx][cell] += 1;
            }
            let mut step = 1;
            while step < rows.len() {
                for block in rows.chunks_exact_mut(3 * step) {
                    for i in 0..step {
                        for j in 0..4 {
                            block[2 * step + i][j] = block[i][j] + block[step + i][j];
                        }
                    }
                }
                step *= 3;
            }
            assert_eq!(rows.last().unwrap().iter().sum::<i32>(), bases.len() as i32);
            for [a, b, c, d] in rows {
                assert!(b * c >= a * d);
            }
        }
    }
    json!({"id":"balanced","input":[1,7,10,11,12],"values":{"bases":bases.len(),
        "weights":weights,"delta":delta,"values":[eval(1),eval(2)]}})
}

// Place a rook in a successively smaller column, or record the
// unoccupied row. A placement gives a mask of the twelve labels.
fn place(row: usize, end: usize, mask: usize, counts: &mut [[i64; 2]; 2]) {
    if row == 7 {
        counts[usize::from(mask & bit(4) != 0)][usize::from(mask & bit(9) != 0)] += 1;
        return;
    }
    place(row + 1, end, mask | bit(row), counts);
    let first = if row <= 3 { 9 } else { 7 };
    let past = if row <= 4 { 13 } else { 10 };
    for col in first..end.min(past) {
        place(row + 1, col, mask | bit(col), counts);
    }
}

fn rook() -> Value {
    let mut counts = [[0; 2]; 2];
    place(1, 13, 0, &mut counts);
    let [[a, b], [c, d]] = counts;
    let n = a + b + c + d;
    let det = a * d - b * c;
    assert!(det > 0 && n * n % det == 0);
    json!({"id":"rook","input":[4,9],"values":{"bases":n,"counts":counts,"cov":[1,n*n/det]}})
}

// Expand each labeled star and keep one exponent vector (the decreasing
// one) for each monomial orbit. In three variables negate the star.
fn star(n: usize, p: usize) -> Vec<i64> {
    let mut terms = BTreeMap::new();
    for perm in all_permutations_one_indexed_iter(n) {
        for i in 0..=p {
            for j in 0..=p {
                let mut exps = vec![0; n];
                exps[perm[0] - 1] = (2 * p - i - j) as u32;
                exps[perm[1] - 1] = i as u32;
                exps[perm[2] - 1] = j as u32;
                if exps.windows(2).all(|pair| pair[0] >= pair[1]) {
                    exps.retain(|&x| x > 0);
                    let c = binomial_u128(p, i).unwrap() * binomial_u128(p, j).unwrap();
                    let sign = if (p + i + j) % 2 == 0 { 1 } else { -1 };
                    *terms.entry(Partition::new(exps)).or_insert(0i64) += sign * c as i64;
                }
            }
        }
    }
    let f = SymmetricFunction::from_terms(Basis::Monomial, terms).to_forgotten_basis();
    Partition::all_of_size_iter(2 * p as u32)
        .map(|a| f.coefficient(&a))
        .collect()
}

// Separate independent sets according to membership of the negative vertex.
fn signed_path() -> Value {
    let path = Graph::path(7);
    let mut coefficients = path.delete_vertex(3).independence_polynomial();
    let rest = path
        .induced_subgraph(&[0, 1, 5, 6])
        .independence_polynomial();
    for (degree, count) in rest.into_iter().enumerate() {
        coefficients[degree + 1] -= count;
    }
    json!({"id":"signed","input":[7,4],"values":{"coefficients":coefficients}})
}

fn arrays() -> Value {
    use combinatoric_core::balanced_arrays::rank_two_balanced_array_polynomial;
    let counts = |rows| {
        rank_two_balanced_array_polynomial(rows, 3)
            .unwrap()
            .into_iter()
            .map(|c| i64::try_from(c).unwrap())
            .collect::<Vec<_>>()
    };
    let three = counts(3);
    let marked: Vec<_> = three
        .iter()
        .enumerate()
        .map(|(i, a)| i as i64 * a)
        .collect();
    json!({"id":"arrays","input":[3,2],"values":{"two":counts(2),"three":three,"marked":marked}})
}

fn main() {
    let graph = Graph::new(6, &[(0, 1), (1, 2), (2, 0), (0, 3), (1, 4), (2, 5)]);
    println!(
        "{}",
        json!([balanced(),rook(),signed_path(),arrays(),
            {"id":"triangle","input":[4],"values":{"coefficients":graph.matching_polynomial()}},
            {"id":"stars","input":[3,4],"values":{"single":star(3,1),"double":star(4,2)}}
        ])
    );
}
