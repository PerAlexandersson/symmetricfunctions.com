//! Small cases that distinguish the conventions used in the articles.
use combinatoric_core::{numeric::binomial_u128, Partition};
use serde_json::json;
use sym_poly_multipoly::key_polynomial;
use sym_poly_sym::SymmetricFunction;

// Count cyclic subsets of the dual by sizes in its four parallel classes.
// The rank is min(3, number of nonempty classes). Removing any single
// element has to preserve this rank, so sets meeting fewer than four
// classes cannot have a singleton intersection.
fn whitney() -> [u128; 3] {
    let mut result = [0; 3];
    for a in 0..=1 {
        for b in 0..=6 {
            for c in 0..=6 {
                for d in 0..=6 {
                    let sizes = [a, b, c, d];
                    let support = sizes.iter().filter(|&&s| s > 0).count();
                    if support < 4 && sizes.contains(&1) {
                        continue;
                    }
                    // Nullities 1 through 3 suffice. Size is at most 3 + 3.
                    let j = a + b + c + d - support.min(3);
                    if (1..=3).contains(&j) {
                        result[3 - j] += [b, c, d]
                            .iter()
                            .map(|&s| binomial_u128(26, s).unwrap())
                            .product::<u128>();
                    }
                }
            }
        }
    }
    result
}

// Chan, Lemma 2.2. Use D = lcm(1,...,14) to avoid rational roundoff.
// The first two Ehrhart coefficients have scales D and D^2, respectively.
fn parking_magic(sixth: i128, tenth: i128) -> [i128; 2] {
    const D: i128 = 360360;
    let choose = |n, k| binomial_u128(n, k).unwrap() as i128;
    let mut b = [1; 14];
    b[5] = sixth;
    b[9] = tenth;
    let mut w = [0; 15];
    w[1] = b[0] - 1;
    for k in 2..=14 {
        for j in 0..=k - 2 {
            w[k] += (-1i128).pow(j as u32) * choose(k - 2, j) * b[k - j - 1];
        }
    }
    let mut h = [0; 15];
    for i in 1..=14 {
        h[i] = h[i - 1] + D / i as i128;
    }
    let mut first = 0;
    let mut second = 0;
    for k in 1..=14 {
        let term = choose(14, k) * w[k];
        first += term * h[k];
        for a in 1..=k {
            second += term * w[k] * h[a - 1] * (D / a as i128);
        }
        // Two distinct subsets of sizes k and l and union size u.
        // Count unordered pairs using k <= l and halve only for k = l.
        for l in k..=14 {
            for u in l..=14.min(k + l) {
                if k == u {
                    continue;
                }
                let mut pairs = choose(14, k) * choose(k, k + l - u) * choose(14 - k, u - k);
                if k == l {
                    assert_eq!(pairs % 2, 0);
                    pairs /= 2;
                }
                for a in 1..=k {
                    second += pairs * w[k] * w[l] * h[l.min(u - a)] * (D / a as i128);
                }
            }
        }
    }
    let num = second - 13 * first * D + choose(14, 2) * D * D;
    let den = D * D;
    let (mut a, mut b) = (num.abs(), den);
    while b != 0 {
        (a, b) = (b, a % b);
    }
    [num / a, den / a]
}

// Translate the lower bounds to zero. Test the singleton, pair and
// full-set inequalities of the convex hull, then multiply by (1-t)^4.
fn parking_three() -> [i64; 4] {
    let mut result = [0; 4];
    for m in 0..=3 {
        let mut count = 0;
        for i in 0..=6 * m {
            for j in 0..=6 * m {
                for k in 0..=6 * m {
                    count += i64::from(
                        i + j <= 10 * m
                            && i + k <= 10 * m
                            && j + k <= 10 * m
                            && i + j + k <= 12 * m,
                    );
                }
            }
        }
        for r in 0..=3 - m {
            result[m + r] += count * [1, -4, 6, -4][r];
        }
    }
    result
}

fn main() {
    // Enumerate the quotient fillings with a <= c. In reading order
    // the two comparisons a > b and b > c cannot both hold.
    let mut inversions = Vec::new();
    let mut spins = Vec::new();
    for weight in [[1, 1, 1], [1, 1, 2], [1, 2, 3]] {
        let mut inv = vec![0; 2];
        let mut spin = vec![0; 4];
        for a in 1..=3 {
            for b in 1..=3 {
                for c in a..=3 {
                    let mut letters = [a, b, c];
                    letters.sort();
                    if letters == weight {
                        let j = usize::from(a > b) + usize::from(b > c);
                        inv[j] += 1;
                        spin[3 - 2 * j] += 1;
                    }
                }
            }
        }
        if inv[1] == 0 {
            inv.pop();
        }
        inversions.push(inv);
        spins.push(spin);
    }
    let counts: Vec<_> = (0..=6)
        .map(|size| {
            Partition::all_of_size_bounded_iter(size, 4, 2)
                .filter(|p| p.partition_part_count().iter().all(|&m| m <= 2))
                .count()
        })
        .collect();
    let f = SymmetricFunction::<i64>::skew_schur_function(
        &Partition::new(vec![4, 2, 1]),
        &Partition::new(vec![1]),
    );
    let schur = f.to_schur_basis();
    assert!(schur.terms().values().all(|&c| c == 1));
    let mut support: Vec<_> = schur.terms().keys().cloned().collect();
    support.sort();
    for p in &support {
        assert!(support[0].is_dominated_by(p));
        assert!(p.is_dominated_by(support.last().unwrap()));
    }
    let shapes: Vec<_> = support.iter().map(Partition::parts).collect();

    // Solve the two triangular equations in descending x2-degree.
    let a = key_polynomial::<i64>(&[0, 1]);
    let b = key_polynomial::<i64>(&[1, 0]);
    assert_eq!(a.coefficient(&[0, 1]), 1);
    assert_eq!(b.coefficient(&[0, 1]), 0);
    assert_eq!(b.coefficient(&[1, 0]), 1);
    let coords = [1, -a.coefficient(&[1, 0])];

    println!(
        "{}",
        json!([
            {"id":"parking3","input":[3,2,2],"values":{"hStar":parking_three()}},
            {"id":"chan","input":[287,287],"values":{"magic2":parking_magic(287,287)}},
            {"id":"schubr","input":[188,228],"values":{"magic2":parking_magic(188,228)}},
            {"id":"domino","input":[3,3],"values":{"inversions":inversions,"spin":spins}},
            {"id":"larson","input":[1,26,26,26],"values":{"whitney":whitney()}},
            {"id":"almkvist","input":[2,2],"values":{"counts":counts}},
            {"id":"flag","input":[2,2],"values":{"key":coords}},
            {"id":"skew","input":[[4,2,1],[1]],"values":{"support":shapes}}
        ])
    );
}
