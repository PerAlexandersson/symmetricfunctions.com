//! Read tableaux by rows, from the top. Use the alphabet bound for evacuation.
use combinatoric_core::permutation::all_permutations_one_indexed_iter;
use serde_json::json;
use sym_poly_core::{
    crystal::{bender_knuth_involution, tableau_as_skew},
    Tableau,
};

fn sweep(t: &Tableau, bound: u32, dual: bool) -> Tableau {
    let mut s = tableau_as_skew(t);
    for last in (1..bound).rev() {
        for i in 1..=last {
            s = bender_knuth_involution(&s, if dual { bound - i } else { i });
        }
    }
    Tableau::new(s.rows().to_vec())
}

fn transpose(t: &Tableau) -> Vec<Vec<u32>> {
    (0..t.rows()[0].len())
        .map(|j| {
            t.rows()
                .iter()
                .filter_map(|row| row.get(j).copied())
                .collect()
        })
        .collect()
}

fn hook(i: u32) -> Tableau {
    Tableau::new(vec![(1..=4).filter(|&j| j != i).collect(), vec![i]])
}

fn second(t: &Tableau) -> u32 {
    t.rows()[1][0]
}

fn main() {
    // Additional checks of the permutation identity in the RSK discussion.
    for n in 1..=6 {
        for perm in all_permutations_one_indexed_iter(n) {
            let w: Vec<_> = perm.iter().map(|&x| x as u32).collect();
            let rc: Vec<_> = w.iter().rev().map(|x| n as u32 + 1 - x).collect();
            let (p, q) = Tableau::rsk(&w);
            assert_eq!(Tableau::rsk(&rc), (p.evacuation(), q.evacuation()));
        }
    }
    let inputs = [2, 3, 4];
    let promotion = inputs.map(|i| second(&hook(i).promotion()));
    let evacuation = inputs.map(|i| second(&hook(i).evacuation()));
    let dual = inputs.map(|i| second(&sweep(&hook(i), 4, true)));
    let t = hook(2);
    let promoted = (0..4).fold(t.clone(), |a, _| a.promotion());
    assert_eq!(promoted, sweep(&t.evacuation(), 4, true));
    let opposite = sweep(&t, 4, true).evacuation();

    let (u, v) = ([1, 1, 2, 2, 3], [1, 3, 1, 3, 2]);
    let m = 3;
    let (p, q) = Tableau::biword_rsk(&u, &v);
    let top: Vec<_> = u.iter().rev().map(|x| m + 1 - x).collect();
    let bottom: Vec<_> = v.iter().rev().copied().collect();
    // Predict the dual pair from the evacuation identity. The Wolfram
    // driver constructs it by dual insertion instead.
    println!(
        "{}",
        json!([
            {"id":"31", "input":[[3,1],2], "values":{
                "promotion":promotion, "evacuation":evacuation, "dual":dual,
                "four":second(&promoted), "opposite":second(&opposite)}},
            {"id":"biword", "input":[m,u,v], "values":{
                "ordinary":[p.rows(),q.rows()], "transformed":[top,bottom],
                "dual":[transpose(&p),transpose(&sweep(&q,m,false))]}}
        ])
    );
}
