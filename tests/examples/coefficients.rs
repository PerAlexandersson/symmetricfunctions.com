//! Evaluate shifted Jack polynomials on the containment interval and solve
//! the triangular system for their product. All divisions are exact in Q.
use num_rational::BigRational as Q;
use serde_json::json;
use sym_poly_core::Partition as P;
use sym_poly_core::WeakComposition;
use sym_poly_sym::SymmetricFunction;
fn q(x: u32) -> Q {
    Q::from_integer(x.into())
}
fn hook(p: &P, a: u32, off: u32) -> Q {
    let mut ans = q(1);
    for (i, &r) in p.parts().iter().enumerate() {
        for j in 0..r {
            ans *= q(
                (r - 1 - j) * a + p.conjugate_partition().part(j as usize) - (i as u32 + 1) + off,
            );
        }
    }
    ans
}
// Sum one-box Pieri weights along saturated chains.
fn chains(p: &P, r: &P, a: u32) -> Q {
    if p == r {
        return q(1);
    }
    let mut sum = q(0);
    for i in 0..r.part_count() {
        let c = r.part(i);
        if c <= r.part(i + 1) || c <= p.part(i) {
            continue;
        }
        let mut v = r.parts().to_vec();
        v[i] -= 1;
        v.retain(|&x| x > 0);
        let mut t = chains(p, &P::new(v), a);
        for j in 0..i {
            let u = a * (r.part(j) - c) + (i - j - 1) as u32;
            t = t * q(u + 2) * q(u + a) / q(u + 1) / q(u + 1 + a);
        }
        sum += t;
    }
    sum
}
// Evaluate P* using the weighted chain count, the upper hook product
// and the factorial of the difference of the sizes.
fn val(p: &P, r: &P, a: u32) -> Q {
    if !p.is_contained_in(r) {
        return q(0);
    }
    chains(p, r, a) * hook(r, a, a)
        / (1..=r.size() - p.size()).map(q).product::<Q>()
        / q(a).pow(r.size() as i32)
}

// In degree two, project onto m_11 = P_11 and use orthogonality for P_2.
fn pieri(a: u32) -> (String, String) {
    type F = SymmetricFunction<Q>;
    let product = F::power_sum(P::new(vec![1, 1]));
    let col = F::monomial(P::new(vec![1, 1])).to_power_sum_basis();
    let inner = |f: &F, g: &F| -> Q {
        f.terms()
            .iter()
            .map(|(p, c)| {
                c * g.coefficient(p) * q(p.z_coefficient() as u32) * q(a).pow(p.part_count() as i32)
            })
            .sum()
    };
    let vertical = inner(&product, &col) / inner(&col, &col);
    let row = (product.clone() - col.scale(&vertical)).scale(&hook(&P::new(vec![2]), a, 1));
    (inner(&product, &row).to_string(), vertical.to_string())
}

fn main() {
    let mut values = vec![];
    let mut horizontal = vec![];
    let mut vertical = vec![];

    let m = P::new(vec![3, 1, 1]);
    let n = P::new(vec![2, 2, 2]);
    let l = P::new(vec![4, 2, 2, 1, 1]);
    for a in 1..=16 {
        let mut terms = Vec::<(P, Q)>::new();
        for r in (7..=10)
            .flat_map(P::all_of_size)
            .filter(|r| m.is_contained_in(r) && n.is_contained_in(r) && r.is_contained_in(&l))
        {
            let c = (val(&m, &r, a) * val(&n, &r, a)
                - terms.iter().map(|(p, v)| v * val(p, &r, a)).sum::<Q>())
                / val(&r, &r, a);
            if r == l {
                values.push((&c * hook(&m, a, 1) * hook(&n, a, 1) * hook(&l, a, a)).to_string());
                let (h, v) = pieri(a);
                horizontal.push(h);
                vertical.push(v);
            }
            terms.push((r, c));
        }
    }

    // Fundamental parallelepiped heights from the five residues and the
    // coefficient of the last ray. Convert h* to the Ehrhart linear term.
    let det = 14u64.pow(5);
    let mut h = [0u32; 6];
    for t in 0..det {
        let v = t + (0..5).map(|j| (13 * t * 14u64.pow(j)) % det).sum::<u64>();
        assert_eq!(v % det, 0);
        h[(v / det) as usize] += 1;
    }
    let mut linear = q(0);
    for (i, v) in h.iter().enumerate() {
        let mut p = vec![q(1)];
        for j in 1..=5 {
            let k = q(j) - q(i as u32);
            p = (0..=p.len())
                .map(|r| {
                    p.get(r).cloned().unwrap_or(q(0)) * &k
                        + if r > 0 { p[r - 1].clone() } else { q(0) }
                })
                .collect();
        }
        linear += &p[1] * q(*v) / q(120);
    }

    let heights = h;
    // Count products on the exposed face by choosing the two remaining terms.
    let mut counts = vec![];
    let mut m: Vec<_> = WeakComposition::all_weak_compositions(4, 5)
        .into_iter()
        .map(|p| p.parts().to_vec())
        .collect();
    let weight = |p: &Vec<u32>| {
        p.iter()
            .zip([9, 5, 3, 2, 0])
            .map(|(x, y)| x * y)
            .sum::<u32>()
    };
    m.sort_by_key(|x| std::cmp::Reverse(weight(x)));
    let cut = weight(&m[22]);
    let h = m.iter().filter(|p| weight(p) > cut).count();
    let tied: Vec<_> = m.iter().filter(|p| weight(p) == cut).collect();
    let high: Vec<u32> = (0..5).map(|i| m[..h].iter().map(|x| x[i]).sum()).collect();

    assert_eq!((h, tied.len()), (21, 4));
    for p in [[41, 24, 14, 8, 5], [42, 23, 12, 9, 6], [43, 22, 10, 10, 7]] {
        assert_eq!(weight(&p.to_vec()), m[..23].iter().map(weight).sum::<u32>());
        let mut count = 0;
        for i in 0..tied.len() {
            for j in 0..i {
                if (0..5).all(|a| high[a] + tied[i][a] + tied[j][a] == p[a]) {
                    count += 1;
                }
            }
        }
        counts.push(count);
    }

    let cases = json!([
    {"id":"shifted","input":[[3,1,1],[2,2,2],[4,2,2,1,1]],"values":{"samples":values}},
    {"id":"pieri","input":[[1],1],"values":{"horizontal":horizontal,"vertical":vertical}},
    {"id":"base","input":[14,5],"values":{"heights":heights,"linear":linear.to_string()}},
    {"id":"face","input":[23,4,5],"values":{"counts":counts,"high":high,"tie":tied.len()}}
    ]);
    println!("{}", cases);
}
