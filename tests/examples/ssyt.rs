//! Count semistandard fillings with the same upper flag in every row.
use serde_json::{json, Value};
use sym_poly_core::{
    crystal::{bender_knuth_involution, tableau_as_skew},
    Partition, SkewTableau, Tableau,
};
use sym_poly_multipoly::flagged_skew_tableaux;
use sym_poly_sym::hall_littlewood::kostka_foulkes_polynomial;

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

// Compare the two statistics directly, without using the shift between them.
fn rectangle(shape: &[u32]) -> Value {
    let partition = Partition::new(shape.to_vec());
    let mut lower = vec![0; partition.size() as usize];
    let mut higher = lower.clone();
    for tableau in Tableau::standard_tableaux_iter(&partition) {
        lower[tableau.descent_set().len()] += 1;
        let mut row = vec![0; lower.len()];
        for (i, entries) in tableau.rows().iter().enumerate() {
            for &entry in entries {
                row[entry as usize - 1] = i;
            }
        }
        higher[row.windows(2).filter(|pair| pair[0] > pair[1]).count()] += 1;
    }
    for counts in [&mut lower, &mut higher] {
        while counts.last() == Some(&0) {
            counts.pop();
        }
    }
    json!({"id":"rectangle", "input":[shape,[]], "values":{"W":lower,"h":higher}})
}

fn promotion() -> Value {
    let shape = Partition::new(vec![3, 3, 3]);
    let content = [2, 1, 2, 1, 2, 1];
    let mut sorted = content;
    sorted.sort_unstable_by(|a, b| b.cmp(a));
    let k = kostka_foulkes_polynomial::<i64>(&shape, &Partition::new(sorted.to_vec()));
    let mut fixed = [0; 3];
    let mut orbit = Vec::new();
    for tableau in
        Tableau::semistandard_tableaux_iter(&shape, 6).filter(|t| t.weight().parts() == content)
    {
        let start = tableau_as_skew(&tableau);
        let mut current = start.clone();
        for count in &mut fixed {
            if tableau.rows()[0] == [1, 1, 4] {
                orbit.push(current.rows().to_vec());
            }
            if current == start {
                *count += 1;
            }
            for _ in 0..2 {
                for i in 1..6 {
                    current = bender_knuth_involution(&current, i);
                }
            }
        }
        assert_eq!(current, start);
    }
    let d = (3 * 3 * 3 - content.iter().map(|i| i * i).sum::<u32>()) / 2;
    json!({"id":"promotion","input":[shape.parts(),content,2],
           "values":{"K":k.coefficients(),"shift":d,"fixed":fixed,"orbit":orbit}})
}

// In the (4,3) recursion both inner diagrams have just one row.
fn recurrence() -> Value {
    let shape = Partition::new(vec![4, 3]);
    let ones = Partition::new(vec![1; 7]);
    let tail = Partition::new(vec![1; 6]);
    let lhs = kostka_foulkes_polynomial::<i64>(&shape, &ones);
    let mut rhs = vec![0; 22];
    let mut rows = vec![];
    for (i, &length) in shape.parts().iter().enumerate() {
        let r = length - 1 - i as u32;
        let base = 6 - r;
        let mut sum = 0;
        let mut strips = vec![];
        for p in Partition::all_of_size(6) {
            let t = p.parts();
            if t.len() > 2 || t[0] < base || t.get(1).copied().unwrap_or(0) > base {
                continue;
            }
            strips.push(t.to_vec());
            let k = kostka_foulkes_polynomial::<i64>(&p, &tail);
            for (j, &c) in k.coefficients().iter().enumerate() {
                rhs[j + r as usize] += if i == 0 { c } else { -c };
                sum += c;
            }
        }
        strips.sort_by(|x, y| y.cmp(x));
        rows.push(json!([r, strips, sum]));
    }
    while rhs.last() == Some(&0) {
        rhs.pop();
    }
    assert_eq!(lhs.coefficients(), rhs);
    json!({"id":"recurrence","input":[shape.parts(),7],
           "values":{"K":rhs,"rows":rows}})
}

fn fillings(outer: &[u32], inner: &[u32], content: &[u32]) -> Vec<Vec<Vec<u32>>> {
    let flags = vec![content.len() as u32; outer.len()];
    let mut rows = Vec::new();
    for tableau in flagged_skew_tableaux(outer, inner, &flags) {
        let mut weight = vec![0; content.len()];
        for &entry in tableau.rows().iter().flatten() {
            weight[entry as usize - 1] += 1;
        }
        if weight == content {
            rows.push(tableau.rows().to_vec());
        }
    }
    rows.sort();
    rows
}

fn swaps(id: &str, outer: &[u32], inner: &[u32], content: &[u32]) -> Value {
    let rows = fillings(outer, inner, content);
    json!({"id":id, "input":[outer,inner,content], "values":{"tableaux":rows}})
}

fn stretched_kostka() -> Value {
    let mut counts = vec![1];
    for k in 1..=4 {
        let shape = Partition::new(vec![2 * k; 3]);
        let weight = Partition::new(vec![k; 6]);
        counts.push(sym_poly_sym::kostka::kostka_coefficient(&shape, &weight));
    }
    let h = numerator(counts.clone());
    // Add GT patterns by taking the multiset union in each row.
    let ones = fillings(&[2; 3], &[], &[1; 6]);
    let mut twos = fillings(&[4; 3], &[], &[2; 6]);
    for (i, a) in ones.iter().enumerate() {
        for b in &ones[i..] {
            let sum: Vec<_> = a
                .iter()
                .zip(b)
                .map(|(x, y)| {
                    let mut row = x.clone();
                    row.extend(y);
                    row.sort();
                    row
                })
                .collect();
            twos.retain(|t| t != &sum);
        }
    }
    json!({"id":"hstar","input":[[2,2,2],[1,1,1,1,1,1]],
           "values":{"counts":counts,"h":h,"ones":ones,"exceptions":twos}})
}

fn sieving() -> Value {
    let mut cycles = vec![];
    let mut residues = vec![];
    for d in [1, 2, 4] {
        let (outer, inner) = if d == 4 {
            (vec![4, 4], vec![])
        } else {
            (vec![2 * d, d], vec![d])
        };
        residues = vec![0; d as usize];
        let shape = Partition::new(outer);
        let hole = Partition::new(inner);
        for t in SkewTableau::standard_tableaux_iter(&shape, &hole) {
            let major = t.descent_set().iter().sum::<u32>();
            residues[(major % d) as usize] += 1;
        }
        cycles.push(residues[(1 % d) as usize]);
    }
    json!({"id":"sieving","input":[[1,1],4],"values":{"cycles":cycles,"residues":residues}})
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
            rectangle(&[4,4,4]),
            promotion(),
            recurrence(),
            swaps("straightSwap", &[2,2,1], &[], &[1,1,2,1]),
            swaps("skewSwap", &[3,3,2], &[2], &[2,3,1]),
            swaps("sortedSwap", &[3,3,2], &[2], &[3,2,1]),
            stretched_kostka(),
            sieving(),
            alphabet("32", &[3,2], &[]),
            alphabet("skew", &[5,3], &[2]),
            {"id":"stretch","input":[[3,2],[1],3],"values":{"counts":v,"h":h}},
        ])
    );
}
