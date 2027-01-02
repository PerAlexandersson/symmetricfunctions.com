//! Schur, classical basis and Petrie examples.
use serde_json::json;
use sym_poly_core::{Partition, Tableau};
use sym_poly_sym::{
    kostka::kostka_coefficient, petrie_symmetric_function, SymmetricFunction as Sym,
};

fn coefficients(f: &Sym<i64>) -> Vec<(&[u32], i64)> {
    let mut terms: Vec<_> = f.terms().iter().map(|(p, &c)| (p.parts(), c)).collect();
    terms.sort_unstable();
    terms
}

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
    let repeated = Partition::new(vec![4, 4, 1]);
    let specializations = [
        Sym::<i64>::monomial(repeated.clone()),
        Sym::forgotten(repeated.clone()),
        Sym::power_sum(repeated.clone()),
        Sym::complete_homogeneous(repeated.clone()),
        Sym::elementary(repeated.clone()),
    ]
    .map(|f| f.principal_specialization(4).iter().sum::<i64>());
    let shapes = [Partition::new(vec![4, 4]), Partition::new(vec![5, 2, 1])];
    let denominators = shapes.each_ref().map(|p| {
        Sym::<i64>::complete_homogeneous(p.clone())
            .principal_specialization(3)
            .iter()
            .sum::<i64>()
    });

    // Each row is a Schur function, with columns in the indicated product basis.
    let parts: Vec<_> = [vec![4], vec![3, 1], vec![2, 2], vec![2, 1, 1], vec![1; 4]]
        .into_iter()
        .map(Partition::new)
        .collect();
    let matrix = |convert: fn(&Sym<i64>) -> Sym<i64>| {
        parts
            .iter()
            .map(|p| {
                let row = convert(&Sym::schur(p.clone()));
                parts.iter().map(|q| row.coefficient(q)).collect::<Vec<_>>()
            })
            .collect::<Vec<_>>()
    };
    let g = |k, m| petrie_symmetric_function::<i64>(k, m).to_schur_basis();
    let eight = petrie_symmetric_function::<i64>(4, 8);
    let p3 = Sym::<i64>::power_sum(Partition::new(vec![3])).to_schur_basis();
    let target = Partition::new(vec![2, 2, 2, 1]);
    let modular = g(4, 4).multiply(&g(4, 4)) - g(4, 5).multiply(&g(4, 3));
    let boundary = g(5, 3).multiply(&(g(5, 2).multiply(&g(5, 1)) - g(5, 3)))
        - g(5, 4).multiply(&g(5, 1)).multiply(&g(5, 1))
        + g(5, 5).multiply(&g(5, 1));
    let p5 = Sym::<i64>::power_sum(Partition::new(vec![5])).to_schur_basis();
    assert_eq!(
        boundary,
        Sym::schur(Partition::new(vec![3, 2, 1])) - p5.multiply(&g(5, 1))
    );
    let mono = boundary.to_monomial_basis();
    println!(
        "{}",
        json!([{
            "id": "421", "input": [shape.parts(), weight.parts()],
            "values": {"conjugate": dual.parts(), "tableaux": tableaux,
                       "kostka": kostka, "hall": hall, "indices": indices}
        }, {
            "id": "normalization", "input": [shapes[0].parts(), shapes[1].parts(), 3],
            "values": {"denominators": denominators}
        }, {
            "id": "repeated", "input": [repeated.parts(), 4],
            "values": {"specializations": specializations}
        }, {
            "id": "degree4", "input": parts.iter().map(Partition::parts).collect::<Vec<_>>(),
            "values": {"h": matrix(Sym::to_complete_homogeneous_basis),
                       "e": matrix(Sym::to_elementary_basis)}
        }, {
            "id": "petrie8", "input": [4,8],
            "values": {"monomial": coefficients(&eight), "schur": coefficients(&eight.to_schur_basis())}
        }, {
            "id": "power3", "input": [3,4,3,target.parts()],
            "values": {"schur": coefficients(&g(3,4)), "product": g(3,4).multiply(&p3).coefficient(&target)}
        }, {
            "id": "boundary", "input": [5,[3,2,1]],
            "values": {"monomial": coefficients(&mono).into_iter()
                       .filter(|(p, _)| *p == [6] || *p == [5,1]).collect::<Vec<_>>()}
        }, {
            "id": "modular", "input": [4,[4,4]], "values": {"schur": coefficients(&modular)}
        }])
    );
}
