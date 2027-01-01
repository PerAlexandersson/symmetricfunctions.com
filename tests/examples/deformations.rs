//! Two horizontal-strip weights for the same tableaux as the classical example.
use serde_json::json;
use std::collections::BTreeMap;
use sym_poly_core::{Partition, Tableau, UnivariatePolynomial};
use sym_poly_sym::{
    haglund_haiman_loehr_statistics, hall_littlewood_p_symmetric_function,
    kostka_foulkes_polynomial, modified_qt_kostka_polynomial, SymmetricFunction,
};

type Poly = UnivariatePolynomial<i64>;
type BoxData = [usize; 2];
type Weight = [Vec<BoxData>; 2];

fn arm_leg(rows: &[usize], i: usize, j: usize) -> BoxData {
    [
        rows[i] - j - 1,
        rows[i + 1..].iter().filter(|&&r| r > j).count(),
    ]
}

// In each row meeting the strip, ignore the columns that meet it.
// Record b_{arm,leg} upstairs for the old shape and downstairs for the new.
fn factors(t: &Tableau) -> Weight {
    let mut powers = BTreeMap::<BoxData, i32>::new();
    let mut old = vec![0; t.rows().len()];
    for entry in 1..=3 {
        let new: Vec<_> = t
            .rows()
            .iter()
            .map(|row| row.partition_point(|&x| x <= entry))
            .collect();
        for i in 0..old.len() {
            if old[i] == new[i] {
                continue;
            }
            for j in 0..old[i] {
                if (0..old.len()).any(|r| (old[r]..new[r]).contains(&j)) {
                    continue;
                }
                *powers.entry(arm_leg(&old, i, j)).or_default() += 1;
                *powers.entry(arm_leg(&new, i, j)).or_default() -= 1;
            }
        }
        old = new;
    }
    let mut result = [vec![], vec![]];
    for (pair, n) in powers {
        for _ in 0..n.unsigned_abs() {
            result[usize::from(n < 0)].push(pair);
        }
    }
    result
}

fn lower([i, j]: BoxData) -> Poly {
    Poly::new(vec![j as i64 + 1, i as i64])
}

// Take the Jack limit factor by factor. We compare in Z[a] by clearing denominators.
fn limit(weight: &Weight) -> (Poly, Poly) {
    let mut pair = [Poly::constant(1), Poly::constant(1)];
    for (side, factors) in weight.iter().enumerate() {
        for &[i, j] in factors {
            pair[side] = pair[side].clone() * lower([i, j]);
            pair[1 - side] = pair[1 - side].clone() * Poly::new(vec![j as i64, i as i64 + 1]);
        }
    }
    let [n, d] = pair;
    (n, d)
}

fn main() {
    let shape = Partition::new(vec![4, 2, 1]);
    let mu = Partition::new(vec![3, 2, 2]);
    let input = [shape.parts(), mu.parts()];
    let mut weights: Vec<_> = Tableau::semistandard_tableaux_iter(&shape, 3)
        .filter(|t| t.weight().parts() == mu.parts())
        .map(|t| factors(&t))
        .collect();
    weights.sort();
    assert_eq!(weights.len(), 2);
    let hp = hall_littlewood_p_symmetric_function::<i64>(&shape)
        .to_monomial_basis()
        .coefficient(&mu);
    let hq = shape
        .parts()
        .iter()
        .enumerate()
        .fold(hp.clone(), |p, (i, x)| {
            let k = shape.parts()[..=i].iter().filter(|&y| y == x).count();
            p * (Poly::constant(1) - Poly::monomial(k, 1))
        });
    let rows: Vec<_> = shape.parts().iter().map(|&x| x as usize).collect();
    let mut hook = Poly::constant(1);
    let mut filling: Vec<_> = rows.iter().map(|&r| vec![1; r]).collect();
    let mut cells = Vec::new();
    for (i, &r) in rows.iter().enumerate() {
        for j in 0..r {
            hook = hook * lower(arm_leg(&rows, i, j));
            filling[i][j] = 2;
            let stat = haglund_haiman_loehr_statistics(&shape, &filling);
            cells.push([stat.inversion_statistic, stat.major_index]);
            filling[i][j] = 1;
        }
    }
    let (a, b) = limit(&weights[0]);
    let (c, d) = limit(&weights[1]);
    let num = a * d.clone() + c * b.clone();
    let den = b * d;
    let reduced = Poly::new(vec![1, 2, 1]);
    let linear = Poly::new(vec![5, 3]);
    assert_eq!(num * reduced.clone(), den * linear.clone());
    let integral = Poly::new(vec![6, 6]) * Poly::new(vec![2, 1]) * linear.clone();
    assert_eq!(
        integral.clone() * reduced.clone(),
        hook.clone() * linear.clone()
    );

    let target = Partition::new(vec![6, 1]);
    let modified = modified_qt_kostka_polynomial::<i64>(&target, &shape);
    let qt: Vec<_> = modified
        .coefficients()
        .iter()
        .map(Poly::coefficients)
        .collect();
    let at_zero: Vec<_> = modified
        .coefficients()
        .iter()
        .map(|p| p.coefficient(0))
        .collect();
    let small = Partition::new(vec![2, 1]);
    let row = Partition::new(vec![3]);
    let transformed = kostka_foulkes_polynomial::<i64>(&row, &small);
    let at_q_zero = modified_qt_kostka_polynomial::<i64>(&row, &small);
    let reversed = Poly::new(
        at_q_zero
            .coefficients()
            .iter()
            .map(|p| p.coefficient(0))
            .collect(),
    );
    // At q=0 the transform is Q'. In degree two for k=1 this is
    // the unique k-Schur function, with just one allowed transfer.
    let column = Partition::new(vec![1, 1]);
    let targets = [&column, &Partition::new(vec![2])];
    let graded = targets.map(|target| {
        kostka_foulkes_polynomial::<i64>(target, &column)
            .coefficients()
            .to_vec()
    });
    let modified_column = targets.map(|target| {
        let qt = modified_qt_kostka_polynomial::<i64>(target, &column);
        assert!(qt
            .coefficients()
            .iter()
            .all(|q| q.coefficients().len() <= 1));
        qt.coefficients()
            .iter()
            .map(|q| q.coefficient(0))
            .collect::<Vec<_>>()
    });
    // At one box the monic coefficient is one. The sole arm and leg vanish.
    let one = Partition::new(vec![1]);
    // Compare the unnormalized Schur cumulant with the normalized
    // hook coefficient of the modified Macdonald cumulant.
    let staircase = Partition::new(vec![3, 2, 1]);
    let schur = SymmetricFunction::<i64>::schur;
    let difference = schur(shape.clone()) - schur(staircase.clone()).multiply(&schur(one.clone()));
    let mut support: Vec<_> = difference
        .terms()
        .iter()
        .map(|(p, c)| (p.parts(), *c))
        .collect();
    support.sort();
    // Pieri leaves exactly two removable corners of (6,1).
    let raw = modified.clone()
        - modified_qt_kostka_polynomial::<i64>(&Partition::new(vec![6]), &staircase)
        - modified_qt_kostka_polynomial::<i64>(&Partition::new(vec![5, 1]), &staircase);
    assert_eq!(raw.coefficients().len(), 1);
    let numerator = raw.coefficient(0);
    let quotient = Poly::new(
        numerator
            .coefficients()
            .iter()
            .scan(0, |sum, c| {
                *sum -= c;
                Some(*sum)
            })
            .collect(),
    );
    assert_eq!(quotient.clone() * Poly::new(vec![-1, 1]), numerator);

    let monic = hall_littlewood_p_symmetric_function::<i64>(&one)
        .to_monomial_basis()
        .coefficient(&one);
    let integral_one =
        monic.clone() * (Poly::constant(1) - Poly::monomial(arm_leg(&[1], 0, 0)[1] + 1, 1));
    println!(
        "{}",
        json!([
           {"id":"cumulant","input":[staircase.parts(),one.parts()],"values":{"schur":support,
             "raw":numerator.coefficients(),"normalized":quotient.coefficients()}},
           {"id":"hall","input":input,"values":{"P":hp.coefficients(),"Q":hq.coefficients(),"schur":hp.evaluate(&0)}},
           {"id":"monic","input":input,"values":{"factors":weights}},
           {"id":"jack","input":input,"values":{"P":[linear.coefficients(),reduced.coefficients()],
             "hook":hook.coefficients(),"J":integral.coefficients(),
             "atOne":[linear.evaluate(&1)/reduced.evaluate(&1),hook.evaluate(&1),integral.evaluate(&1)]}},
           {"id":"modified","input":[shape.parts(),target.parts()],"values":{"n":rows.iter().enumerate().map(|(i,r)|i*r).sum::<usize>(),
             "cells":cells,"schur":qt,"atZero":at_zero}},
           {"id":"reversal","input":[[2,1],[3]],"values":{"transformed":transformed.coefficients(),
             "modified":reversed.coefficients()}},
           {"id":"graded","input":[[1,1],1],"values":{"transformed":graded,"modified":modified_column}},
           {"id":"one","input":[[1]],"values":{"P":monic.coefficients(),"J":integral_one.coefficients()}}
        ])
    );
}
