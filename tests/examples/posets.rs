//! Exact strict order-map counts. Ferroni's two columns and three sets of cross covers
//! come from https://hexagonmath.org/api/v1/works/2612.06502v1/source?path=main.tex
use combinatoric_core::binomial_bigint as bin;
use num_bigint::BigInt as Z;
use serde_json::json;

fn hstar(v: &[Z], n: usize) -> Vec<Z> {
    let b: Vec<_> = (0..v.len())
        .map(|i| bin(n + 1, i) * if i % 2 == 0 { 1 } else { -1 })
        .collect();
    (0..v.len())
        .map(|j| (0..=j).map(|i| &b[i] * &v[j - i]).sum())
        .collect()
}

fn save(z: &[Z], name: &str) {
    std::fs::write(
        name,
        z.iter()
            .map(|x| x.to_string())
            .collect::<Vec<_>>()
            .join("\n"),
    )
    .unwrap()
}

// Strict maps. Adding an antichain of size b above a group of maximum m has
// kernel (j-m)^b - (j-m-1)^b for j>m. k nonempty levels including the last
// give k! S(b,k) binomial(j-m-1,k-1), i.e. k exclusive prefix sums.
fn coeff(b: usize) -> Vec<Z> {
    let mut a = vec![Z::from(0); b + 1];
    a[0] = 1.into();
    for i in 1..=b {
        for k in (1..=i).rev() {
            a[k] = (&a[k] + &a[k - 1]) * k;
        }
        a[0] = 0.into();
    }
    a
}

fn add_level(v: &mut [Z], a: &[Z]) {
    let mut prefix = vec![Z::from(0); a.len()];
    for x in v.iter_mut() {
        let mut new = Z::from(0);
        for k in (1..a.len()).rev() {
            new += &a[k] * &prefix[k];
            if k > 1 {
                let y = prefix[k - 1].clone();
                prefix[k] += y;
            }
        }
        prefix[1] += &*x;
        *x = new;
    }
}

fn transpose(m: &mut [Vec<Z>]) {
    for i in 0..m.len() {
        let (above, below) = m.split_at_mut(i);
        for j in 0..i {
            std::mem::swap(&mut above[j][i], &mut below[0][j]);
        }
    }
}

fn ferroni() -> serde_json::Value {
    let a = [
        1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    ];
    let b = [
        10, 10, 10, 10, 10, 10, 11, 12, 1, 1, 1, 12, 1, 1, 1, 19, 1, 1, 1, 12, 1, 1,
    ];
    let n: usize = a.iter().chain(&b).sum();
    assert_eq!(n, 175);
    // m[r][s] counts assignments with block maxima r and s. At each
    // crossing update the second column before advancing the first.
    let mut m = vec![vec![Z::from(0); n + 1]; n + 1];
    m[0][0] = 1.into();
    for i in 0..a.len() {
        let c = coeff(b[i]);
        for (r, row) in m.iter_mut().enumerate() {
            if [6, 7, 8].contains(&i) {
                let t: Z = row[0..r].iter().sum();
                row[r] += t;
                row[0..r].fill(Z::from(0));
            }
            add_level(row, &c);
        }
        transpose(&mut m);
        let c = coeff(a[i]);
        for row in &mut m {
            add_level(row, &c);
        }
        transpose(&mut m);
    }
    let mut v = vec![Z::from(0); n + 1];
    for (i, row) in m.iter().enumerate() {
        for (j, x) in row.iter().enumerate() {
            v[i.max(j)] += x;
        }
    }
    for i in 1..v.len() {
        let y = v[i - 1].clone();
        v[i] += y;
    }
    // Strict maps give the reversed numerator, starting at the height.
    let mut h = hstar(&v[a.len()..], n);
    h.reverse();
    assert_eq!(h, h.iter().cloned().rev().collect::<Vec<_>>());
    assert_eq!(h[0], Z::from(1));
    let (mut f, mut g, mut t) = (Z::from(0), Z::from(0), Z::from(0));
    for c in h.iter().rev() {
        t = -4600 * t + 2 * &g;
        g = -4600 * g + &f;
        f = -4600 * f + c
    }
    let gap: Z = f * t - &g * &g;
    save(&h, "ferroni.rust");
    json!({"id":"graded","input":[n,-4600],"values":{"violates":gap>Z::from(0)}})
}

fn ulc() -> serde_json::Value {
    // Strict order-preserving maps using the last level of R and the first level of A.
    let mut v = vec![];
    for m in 32..=158 {
        let mut count = Z::from(0);
        for r in 16..=m - 16 {
            let mut inner = Z::from(0);
            for a in r + 1..=m - 15 {
                inner += bin(m - a, 15) * Z::from(a - 1).pow(63);
            }
            count += bin(r - 1, 15) * Z::from(m - r).pow(63) * inner;
        }
        v.push(count);
    }
    let mut w = hstar(&v, 158);
    w.reverse();
    assert_eq!(w[0], Z::from(1));
    for n in [126usize, 127] {
        let fail: Vec<_> = (1..126)
            .filter(|&j| {
                &w[j] * &w[j] * j * (n - j) < &w[j - 1] * &w[j + 1] * (j + 1) * (n - j + 1)
            })
            .collect();
        assert_eq!(fail, if n == 126 { vec![125] } else { vec![] });
    }
    save(&w, "ulc.rust");
    json!({"id":"unweighted","input":[16,63],"values":{"degree":w.len()-1,
   "top":[w[126].to_string(),w[125].to_string(),w[124].to_string()]}})
}

// Forward differences of the order polynomial at zero count surjective
// maps. Compute W separately by the order-ideal recursion.
fn small(name: &str, n: usize, covers: &[(usize, usize)]) -> serde_json::Value {
    let poset = combinatoric_core::poset::Poset::new(n, covers);
    let mut row = poset.order_polynomial_values(n);
    let mut e = Vec::new();
    while !row.is_empty() {
        e.push(row[0]);
        row = row.windows(2).map(|p| p[1] - p[0]).collect();
    }
    let edges: Vec<_> = covers.iter().map(|(i, j)| [i + 1, j + 1]).collect();
    json!({"id":name, "input":[n,edges], "values":{"W":poset.p_eulerian_polynomial(), "E":e}})
}

fn main() {
    println!(
        "{}",
        json!([
            ferroni(),
            ulc(),
            small("parallel2", 2, &[]),
            small("series2", 2, &[(0, 1)]),
            small("parallel4", 4, &[(0, 2), (1, 2)]),
            small("series4", 4, &[(0, 2), (1, 2), (2, 3)])
        ])
    );
}
