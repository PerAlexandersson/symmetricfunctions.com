//! The story gives the recurrence. The underlying graph family is unspecified.
use combpoly::permutation::all_stirling_permutations;
use serde_json::json;
use sym_poly_core::UnivariatePolynomial as Poly;

// At fixed dilation m, the state is y_i in [0,m]. Sum over y_{i-1} <= y_i,
// then choose x_i in [y_i,m]. Extract the linear coefficient of L(m)
// by expanding in binomial(m,j), using [m] binomial(m,j) = (-1)^(j-1)/j.
fn comb_linear(n: usize) -> [i64; 2] {
    use num_bigint::BigInt;
    use num_rational::BigRational;
    let mut values: Vec<BigInt> = (0..=2 * n)
        .map(|m| {
            let mut row = vec![BigInt::from(0); m + 1];
            row[0] = BigInt::from(1);
            for _ in 0..n {
                let mut prefix = BigInt::from(0);
                for (i, v) in row.iter_mut().enumerate() {
                    prefix += &*v;
                    *v = &prefix * (m + 1 - i);
                }
            }
            row.into_iter().sum()
        })
        .collect();
    let mut linear = BigRational::from_integer(BigInt::from(0));
    for j in 1..=2 * n {
        values = values.windows(2).map(|pair| &pair[1] - &pair[0]).collect();
        let term = BigRational::new(values[0].clone(), BigInt::from(j));
        if j % 2 == 1 {
            linear += term;
        } else {
            linear -= term;
        }
    }
    [
        linear.numer().try_into().unwrap(),
        linear.denom().try_into().unwrap(),
    ]
}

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
    assert_eq!(comb_linear(1), [3, 2]);
    cases.push(json!({"id":"comb20","input":[20],"values":{"linear":comb_linear(20)}}));
    // Each bit chooses a rising step. Its weight depends either on
    // the number of earlier rises or on the number of earlier steps.
    let mut height = [0; 3];
    let mut column = [0; 3];
    for mask in 0..4 {
        let (mut h, mut a, mut b) = (0, 1, 1);
        for x in 0..2 {
            if mask & (1 << x) != 0 {
                if h == 1 {
                    a *= 5;
                }
                if x == 1 {
                    b *= 5;
                }
                h += 1;
            }
        }
        height[h] += a;
        column[h] += b;
    }
    let minor = height[1] * height[1] - height[0] * height[2];
    cases.push(json!({"id":"paths","input":[2,1,5],
        "values":{"height":height,"column":column,"minor":minor}}));
    println!("{}", json!(cases));
}
