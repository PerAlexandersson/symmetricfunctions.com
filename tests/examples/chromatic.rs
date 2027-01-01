//! Read the coefficients of the printed basis elements in ascending q-degree.
use combinatoric_core::{numeric::binomial_u128, Graph};
use serde_json::json;
use sym_poly_core::{Composition, Partition, UnivariatePolynomial};
use sym_poly_qsym::q_chromatic_quasisymmetric_function;
use sym_poly_sym::{
    graph_mobius_symmetric_function, q_chromatic_symmetric_function,
    unicellular_llt_symmetric_function, SymmetricFunction,
};

type Poly = UnivariatePolynomial<i64>;

fn coeff(f: &SymmetricFunction<Poly>, shape: &[u32]) -> Vec<i64> {
    f.coefficient(&Partition::new(shape.to_vec()))
        .coefficients()
        .to_vec()
}

fn main() {
    let path = q_chromatic_symmetric_function(&Graph::path(3)).unwrap();
    let schur = path.to_schur_basis();
    let e = path.to_elementary_basis();
    let mut cases = vec![json!({"id":"path","input":[0,1,1],"values":{
        "m21":coeff(&path,&[2,1]),"m111":coeff(&path,&[1,1,1]),
        "s21":coeff(&schur,&[2,1]),"s111":coeff(&schur,&[1,1,1]),
        "e21":coeff(&e,&[2,1]),"e3":coeff(&e,&[3])}})];

    let fork = Graph::new(3, &[(0, 1), (0, 2)]);
    assert!(q_chromatic_symmetric_function(&fork).is_none());
    let f = q_chromatic_quasisymmetric_function(&fork);
    cases.push(json!({"id":"fork","input":[[1,2],[1,3]],"values":{
        "M21":f.coefficient(&Composition::new(vec![2,1])).coefficients(),
        "M12":f.coefficient(&Composition::new(vec![1,2])).coefficients()}}));

    for area in [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 2]] {
        let l = unicellular_llt_symmetric_function(&area);
        if area == [0, 1, 1] {
            cases.push(json!({"id":"all","input":area,"values":{
                "m3":coeff(&l,&[3]),"m21":coeff(&l,&[2,1]),"m111":coeff(&l,&[1,1,1])}}));
        }
        let s = l.to_schur_basis();
        let id = format!("llt{}{}{}", area[0], area[1], area[2]);
        cases.push(json!({"id":id,"input":area,"values":{
            "s3":coeff(&s,&[3]),"s21":coeff(&s,&[2,1]),"s111":coeff(&s,&[1,1,1])}}));
    }

    let area = [0, 1, 2, 1];
    let x = q_chromatic_symmetric_function(&Graph::unit_interval(&area)).unwrap();
    let e = x.to_elementary_basis();
    assert_eq!(e.terms().len(), 2);
    // Compare the probabilities with a common denominator [3]_t.
    // Dividing c_31 by [2]_t and c_4 by [2]_t [4]_t gives the numerators.
    // Both divisors have constant term 1. The second quotient is
    // constant by degree. Check both divisions by multiplication.
    let p4 = Poly::new(vec![coeff(&e, &[4])[0]]);
    let p31 = Poly::new(vec![1, 1, 1]) - p4.clone();
    let two = Poly::new(vec![1, 1]);
    let four = Poly::new(vec![1, 1, 1, 1]);
    assert_eq!(
        two.clone() * p31.clone(),
        e.coefficient(&Partition::new(vec![3, 1]))
    );
    assert_eq!(
        two * four * p4.clone(),
        e.coefficient(&Partition::new(vec![4]))
    );
    cases.push(json!({"id":"triangle","input":area,"values":{
        "m211":coeff(&x,&[2,1,1]),"m1111":coeff(&x,&[1,1,1,1]),
        "e31":coeff(&e,&[3,1]),"e4":coeff(&e,&[4]),
        "p31":p31.coefficients(),"p4":p4.coefficients()}}));
    // Only the component containing the center can have positive degree.
    // Obtain its Schur coefficients from the full bond lattice on <=5 vertices.
    let [two, three, four] = [2, 3, 4].map(|r| {
        let edges: Vec<_> = (1..=r).map(|i| (0, i)).collect();
        let star = Graph::new(r + 1, &edges);
        graph_mobius_symmetric_function::<i64>(&star).unwrap()
    });
    let target = Partition::new(vec![3, 3]);
    let square = three.multiply(&three).to_schur_basis().coefficient(&target);
    let cross = two.multiply(&four).to_schur_basis().coefficient(&target);
    let choose = |r| binomial_u128(78, r).unwrap() as i64;
    let defect = choose(3).pow(2) * square - choose(2) * choose(4) * cross;
    cases.push(json!({"id":"star","input":[78,3],"values":{
        "products":[square,cross],"s33":defect}}));
    println!("{}", json!(cases));
}
