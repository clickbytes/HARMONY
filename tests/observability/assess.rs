//! Separate reviewer binary. Uses fixed synthetic controls only, no controller inputs.
use harmony_observe::{
    Policy, detector, observe,
    uncertainty::{Breakdown, pair_weights, propagate},
};
use harmony_solvers::Network;
use serde_json::{Value, json};
use std::path::Path;

fn assess(root: &Path) -> Result<Value, String> {
    let baseline = harmony_registry::resolve(root, "exchange", &["unit=mol".to_string()])
        .map_err(|e| e.error)?;
    let endpoint = |key: &str| {
        baseline
            .values
            .iter()
            .find(|x| x.name == key && x.unit == "mol")
            .map(|x| x.value)
            .ok_or("missing resolver output")
    };
    let resolved = [endpoint("a")?, endpoint("b")?];
    let mut cases = Vec::new();
    let mut total = Vec::new();
    let mut expanded = Vec::new();
    let mut peak = 0.0_f64;
    let mut balance = 0.0_f64;
    for (name, a0) in [("left", 1.), ("right", 0.), ("mixed", 0.5)] {
        let mut scenario: Value =
            serde_json::from_slice(include_bytes!("../../knowledge/models/networks/pair.json"))
                .unwrap();
        scenario["id"] = json!(name);
        scenario["initial"] = json!([a0, 1. - a0, 0.]);
        let net = Network::parse(&serde_json::to_vec(&scenario).unwrap())?;
        let rows = net.simulate(32)?.samples;
        let mut states = Vec::new();
        for row in &rows {
            let a = 0.25 + (a0 - 0.25) * (-0.2 * f64::from(row.seconds)).exp();
            for (x, y) in row.stock_mol.into_iter().zip([a, 1. - a, 0.]) {
                peak = peak.max((x - y).abs());
            }
            balance = balance.max((row.total_mol - 1.).abs());
            states.push(row.stock_mol);
        }
        total.push(observe(&net, &rows, Policy::Total, 32)?);
        expanded.push(observe(&net, &rows, Policy::WithA, 32)?);
        cases.push(
            json!({"case":name,"states_mol":states,"nonlinear":detector(rows[0].stock_mol,0.6)?,
                          "linear":detector(rows[0].stock_mol,0.)?}),
        );
    }
    let std = [0.003, 0.004];
    let weights = pair_weights(5)?;
    let mut covariance = Vec::new();
    for rho in [Some(-1.), Some(-0.5), Some(0.), Some(0.5), Some(1.), None] {
        covariance.push(json!({"rho":rho,"total":propagate([1.,1.],std,rho)?,
                                "a_at_5s":propagate(weights,std,rho)?}));
    }
    let unknown = propagate(weights, std, None)?;
    let comparisons = [(0, 1), (0, 2), (1, 2)].map(|(i, j)| {
        json!({
            "pair":[i,j],"total":total[i].compare(&total[j]),
            "with_a":expanded[i].compare(&expanded[j])
        })
    });
    Ok(json!({
        "format":"harmony.observation-review/1","audience":"reviewer_only",
        "cases":cases,"resolver_endpoint_mol":resolved,"lock_sha256_lf":baseline.lock_sha256_lf,
        "max_balance_mol":balance,"comparisons":comparisons,
        "standard_inputs_mol":std,"a_weights_at_5s":weights,"covariance":covariance,
        "decomposition":Breakdown::closed_pair(peak,unknown)?
    }))
}

fn main() {
    match assess(Path::new(".")) {
        Ok(data) => println!("{data}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2)
        }
    }
}
