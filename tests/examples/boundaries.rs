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
            {"id":"domino","input":[3,3],"values":{"inversions":inversions,"spin":spins}},
            {"id":"larson","input":[1,26,26,26],"values":{"whitney":whitney()}},
            {"id":"almkvist","input":[2,2],"values":{"counts":counts}},
            {"id":"flag","input":[2,2],"values":{"key":coords}},
            {"id":"skew","input":[[4,2,1],[1]],"values":{"support":shapes}}
        ])
    );
}
