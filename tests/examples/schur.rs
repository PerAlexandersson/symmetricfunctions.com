//! The shared shape example in the Schur and classical-basis articles.
use serde_json::json;
use sym_poly_core::{Partition, Tableau};
use sym_poly_sym::{kostka::kostka_coefficient, SymmetricFunction as Sym};

fn main() {
    let shape = Partition::new(vec![4, 2, 1]);
    let weight = Partition::new(vec![3, 2, 2]);
    let dual = shape.conjugate_partition();
    let mut tableaux: Vec<_> = Tableau::semistandard_tableaux_iter(&shape, 3)
        .filter(|t| t.weight().parts() == weight.parts())
        .map(|t| t.rows().to_vec())
        .collect();
    tableaux.sort();

    let s = Sym::<i64>::schur(shape.clone());
    let omega = s.omega_involution();
    let h = Sym::complete_homogeneous(weight.clone());
    let e = Sym::elementary(weight.clone());
    assert_eq!(omega, Sym::schur(dual.clone()));
    assert_eq!(h.omega_involution(), e);
    let kostka = [&shape, &dual].map(|p| kostka_coefficient(p, &weight));
    assert_eq!(kostka[0] as usize, tableaux.len());
    assert_eq!(kostka[0], s.to_monomial_basis().coefficient(&weight));
    assert_eq!(kostka[1], omega.to_monomial_basis().coefficient(&weight));
    let hall = [
        h.hall_inner_product(&s),
        e.hall_inner_product(&omega),
        e.hall_inner_product(&s),
    ];

    // Record a negative index as -1 for the zero entry, and 0 for the unit.
    let indices: Vec<Vec<i32>> = shape
        .parts()
        .iter()
        .enumerate()
        .map(|(i, &length)| {
            (0..shape.parts().len())
                .map(|j| (length as i32 - i as i32 + j as i32).max(-1))
                .collect()
        })
        .collect();
    println!(
        "{}",
        json!([{
            "id": "421", "input": [shape.parts(), weight.parts()],
            "values": {"conjugate": dual.parts(), "tableaux": tableaux,
                       "kostka": kostka, "hall": hall, "indices": indices}
        }])
    );
}
