//! Check all six summands in rank three, in variables x1,x2,y1,y2,q1.
use combinatoric_core::{all_permutations_one_indexed_iter, compose_permutations, WeakComposition};
use serde_json::{json, Value};
use sym_poly_core::{Ssaf, UnivariatePolynomial};
use sym_poly_multipoly::{
    atom_polynomial, fundamental_slide_polynomial, key_polynomial, lascoux_polynomial_by_operators,
    lock_polynomial, schubert_polynomial, MultiPoly, MultiPolyFunction,
};

type Poly = MultiPoly<i64>;

fn variable(i: usize) -> Poly {
    Poly::variable(5, i)
}

// The classical staircase monomials become polynomials in the
// elementary generators e_i(j), then e_2(2) gains q_1.
fn first_factor(w: &[usize], quantum: bool) -> Poly {
    let (a, b) = (variable(0), variable(1));
    let mut result = Poly::zero(5);
    for (powers, &c) in schubert_polynomial::<i64>(w).terms() {
        let term = if quantum && powers == &[2, 0, 0] {
            // x1^2 = e1(1)e1(2) - e2(2).
            a.clone() * (a.clone() + b.clone()) - (a.clone() * b.clone() + variable(4))
        } else {
            let mut term = Poly::monomial(5, vec![powers[0], powers[1], 0, 0, 0], 1);
            if quantum && powers[0] > 0 && powers[1] == 1 {
                term.add_term(vec![powers[0] - 1, 0, 0, 0, 1], &1);
            }
            term
        };
        result.add_scaled(&term, &c);
    }
    result
}

fn cauchy(quantum: bool) -> Value {
    let mut sum = Poly::zero(5);
    let mut sample = None;
    for w in all_permutations_one_indexed_iter(3) {
        let v = compose_permutations(&w, &[3, 2, 1]);
        let mut second = Poly::zero(5);
        for (powers, &c) in schubert_polynomial::<i64>(&v).terms() {
            let sign = if !quantum && (powers[0] + powers[1]) % 2 == 1 {
                -1
            } else {
                1
            };
            second.add_term(vec![0, 0, powers[0], powers[1], 0], &(sign * c));
        }
        let term = first_factor(&w, quantum) * second;
        sum.add_assign_ref(&term);
        if w == [2, 3, 1] {
            let terms: Vec<_> = term.terms().iter().collect();
            sample = Some(json!({
                "id": if quantum { "quantum" } else { "ordinary" },
                "input": w, "values": {"second":v, "terms":terms}
            }));
        }
    }
    let y = |i| if quantum { variable(i) } else { -variable(i) };
    let q = if quantum { variable(4) } else { Poly::zero(5) };
    let kernel = (variable(0) + y(3)) * ((variable(0) + y(2)) * (variable(1) + y(2)) + q);
    assert_eq!(sum, kernel);
    sample.unwrap()
}

fn support(p: Poly) -> Vec<Vec<u32>> {
    assert!(p.terms().values().all(|c| *c == 1));
    p.terms().keys().cloned().collect()
}

// The site uses English rows. Compute the two columns of coefficients
// independently by non-attacking fillings and compare in Q(q,t).
fn basements() -> Value {
    use sym_poly_core::{qt_constant, qt_unit_monomial, QtRationalFunction};
    use sym_poly_multipoly::permuted_basement_macdonald_filling_formula as macdonald;
    let q = qt_unit_monomial::<i64>(1, 0);
    let t = qt_unit_monomial::<i64>(0, 1);
    let one = qt_constant(1);
    let den = one.clone() - q.clone() * t.clone();
    let a = one.clone() - t;
    let names = [
        ("1", QtRationalFunction::new(one.clone(), one)),
        ("A", QtRationalFunction::new(a.clone(), den.clone())),
        ("qA", QtRationalFunction::new(q * a, den)),
    ];
    let rows = [[1, 2], [2, 1]].map(|basement| {
        let single = macdonald::<i64>(&[1, 0], &basement);
        let shifted = macdonald::<i64>(&[2, 1], &basement);
        assert_eq!(single.terms().len(), 2);
        assert_eq!(shifted.terms().len(), 2);
        [[1, 0], [0, 1]].map(|[i, j]| {
            let c = single.coefficient(&[i, j]);
            assert_eq!(c, shifted.coefficient(&[i + 1, j + 1]));
            names.iter().find(|(_, v)| v == &c).unwrap().0
        })
    });
    json!({"id":"basements","input":[[1,0],[2,1]],"values":{"rows":rows}})
}

// Compare the two faces and their intersection with the key operator.
fn faces() -> Value {
    let tabs = sym_poly_multipoly::flagged_skew_tableaux(&[2, 1], &[], &[3, 3]);
    assert_eq!(tabs.len(), 8);
    let mut counts = [0; 4];
    let mut weights = Vec::new();
    for t in tabs {
        let rows = t.rows();
        let a = rows[0].iter().filter(|&&x| x <= 2).count() as u32;
        let b = u32::from(rows[1][0] <= 2);
        let c = rows[0].iter().filter(|&&x| x == 1).count() as u32;
        let inside = [b == 1, c == a, b == 1 && c == a, b == 1 || c == a];
        for (total, yes) in counts.iter_mut().zip(inside) {
            *total += i32::from(yes);
        }
        if inside[3] {
            weights.push(vec![c, a + b - c, 3 - a - b]);
        }
    }
    weights.sort();
    assert_eq!(weights, support(key_polynomial(&[1, 0, 2])));
    json!({"id":"faces","input":[2,1,0],"values":{"counts":counts}})
}

// Enumerate nonempty subsets for the three boxes of shape (2,1).
// Check the full weight sum before specializing all x variables to one.
fn set_valued_faces() -> Value {
    let alpha = [1, 0, 2];
    let beta = UnivariatePolynomial::<i64>::monomial(1, 1);
    let mut sum = MultiPoly::zero(3);
    let mut counts = [[0; 3]; 4];
    let subsets: Vec<Vec<u32>> = (1..8)
        .map(|mask| (1..=3).filter(|i| mask & (1 << (i - 1)) != 0).collect())
        .collect();
    for a in &subsets {
        for b in &subsets {
            for c in &subsets {
                let max_a = *a.last().unwrap();
                if max_a > b[0] || max_a >= c[0] {
                    continue;
                }
                let triangle = !c.contains(&3);
                let square = !a.contains(&2) && !b.contains(&2);
                if !(triangle || square) {
                    continue;
                }
                let extra = a.len() + b.len() + c.len() - 3;
                let mut exps = vec![0; 3];
                for &i in a.iter().chain(b).chain(c) {
                    exps[i as usize - 1] += 1;
                }
                sum.add_term(exps, &UnivariatePolynomial::monomial(extra, 1));
                for (row, yes) in
                    counts
                        .iter_mut()
                        .zip([triangle, square, triangle && square, true])
                {
                    row[extra] += u32::from(yes);
                }
            }
        }
    }
    assert_eq!(sum, lascoux_polynomial_by_operators(&alpha, &beta));
    json!({"id":"setfaces","input":alpha,"values":{"rows":counts}})
}

fn skyline() -> Value {
    let alpha = [1, 0, 2];
    let key = support(key_polynomial(&alpha));
    let mut fillings = Ssaf::key_fillings(&alpha);
    fillings.sort_by_key(Ssaf::weight_vector);
    let shape = fillings[0].shape();
    let basement = fillings[0].basement();
    let mut order = [0, 1, 2];
    order.sort_by_key(|&i| std::cmp::Reverse(shape[i]));
    let partition = order.map(|i| shape[i]);
    let labels = order.map(|i| basement[i]);
    let sorted = Ssaf::generate(&partition, &labels);
    let mut other: Vec<_> = sorted.iter().map(Ssaf::weight_vector).collect();
    other.sort();
    assert_eq!(key, other);
    assert_eq!(
        key,
        fillings.iter().map(Ssaf::weight_vector).collect::<Vec<_>>()
    );
    let second = [2, 0, 1];
    let slides = [&alpha, &second].map(|a| support(fundamental_slide_polynomial(a)));
    let mut combined = slides.concat();
    combined.sort();
    assert_eq!(combined, key);
    json!({"id":"skyline", "input":alpha, "values":{
        "shape":shape, "basement":basement, "partition":partition, "labels":labels,
        "terms":key, "slides":slides}})
}

fn strips() -> Value {
    let alpha = [0, 2, 3, 5];
    let beta = [3, 4, 1, 2];
    let keys = MultiPolyFunction::<i64>::monomial(&alpha).to_key_basis();
    let coefficient = keys.coefficient(&WeakComposition::from_slice(&beta));
    json!({"id":"strips","input":[alpha,beta],"values":{"coefficient":coefficient}})
}

fn main() {
    let a = [0, 2, 3];
    let b = [1, 2];
    let slide = fundamental_slide_polynomial::<i64>(&a);
    let beta = UnivariatePolynomial::<i64>::monomial(1, 1);
    let mut counts = vec![];
    for c in lascoux_polynomial_by_operators(&[0, 2, 1], &beta)
        .terms()
        .values()
    {
        let coefficients = c.coefficients();
        counts.resize(counts.len().max(coefficients.len()), 0_i64);
        for (total, coefficient) in counts.iter_mut().zip(coefficients) {
            *total += coefficient;
        }
    }
    let lascoux = lascoux_polynomial_by_operators(&b, &beta);
    let mut terms = Vec::new();
    for (powers, c) in lascoux.terms() {
        for (i, &v) in c.coefficients().iter().enumerate() {
            if v != 0 {
                assert_eq!(v, 1);
                terms.push([powers[0], powers[1], i as u32]);
            }
        }
    }
    println!(
        "{}",
        json!([
            cauchy(false), cauchy(true), basements(), faces(), set_valued_faces(), skyline(), strips(),
            {"id":"extras","input":[0,2,1],"values":{"counts":counts}},
            {"id":"lock", "input":a, "values":{"terms":support(lock_polynomial(&a)),
                "slide122":slide.coefficient(&[1,2,2])}},
            {"id":"key", "input":b, "values":{"terms":support(key_polynomial(&b)),
                "atom":support(atom_polynomial(&b))}},
            {"id":"lascoux", "input":b, "values":{"terms":terms}}
        ])
    );
}
