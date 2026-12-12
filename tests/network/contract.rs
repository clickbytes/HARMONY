use harmony_solvers::{Network, RESOLUTIONS};
use serde_json::{Value, json};

const PAIR: &[u8] = include_bytes!("../../knowledge/models/networks/pair.json");
const RAMP: &[u8] = include_bytes!("../../knowledge/models/networks/ramp.json");

fn custom(change: impl FnOnce(&mut Value)) -> Result<Network, String> {
    let mut data: Value = serde_json::from_slice(RAMP).unwrap();
    change(&mut data);
    Network::parse(&serde_json::to_vec(&data).unwrap())
}

#[test]
fn isolated_pair_limit_matches_original_at_every_second() {
    let network = Network::parse(PAIR).unwrap();
    let run = network.simulate(32).unwrap();
    assert_eq!(run.samples.len(), 31);
    for row in run.samples {
        let [a, b] = harmony_core::exchange(1., 0., 0.15, 0.05, row.seconds.into()).unwrap();
        assert!((a - row.stock_mol[0]).abs() <= 5e-10);
        assert!((b - row.stock_mol[1]).abs() <= 5e-10);
        assert_eq!(row.stock_mol[2], 0.);
        assert_eq!(row.inflow_mol, 0.);
        assert_eq!(row.transfer_mol[1], 0.);
    }
}

#[test]
fn variable_input_and_component_balances() {
    let network = Network::parse(RAMP).unwrap();
    for steps in RESOLUTIONS {
        let run = network.simulate(steps).unwrap();
        assert_eq!(run, network.simulate(steps).unwrap());
        assert_eq!(run.evaluations, 120 * steps);
        assert_eq!(run.samples.len(), 31);
        for (i, s) in run.samples.iter().enumerate() {
            let t = i as f64;
            assert_eq!(s.seconds, i as u32);
            assert!((s.inflow_mol - 0.01 * t - 0.0005 * t * t).abs() <= 2e-12);
            assert!(s.residual_mol.abs() <= 2e-12);
            assert!((s.total_mol - (1. + 0.01 * t + 0.0005 * t * t)).abs() <= 2e-12);
            assert!(s.stock_mol.iter().all(|v| *v >= 0.));
            network.check(s).unwrap();
        }
    }
}

#[test]
fn missing_input_or_modified_transfer_is_detected() {
    let model = Network::parse(RAMP).unwrap();
    let run = model.simulate(8).unwrap();
    let row = &run.samples[30];
    for index in 0..2 {
        for factor in [-1., 0., 2., f64::NAN] {
            let mut bad = row.clone();
            bad.transfer_mol[index] *= factor;
            assert!(model.check(&bad).is_err());
        }
    }
    let mut bad = row.clone();
    bad.stock_mol.swap(0, 2);
    assert!(model.check(&bad).is_err());
    let mut hidden = row.clone();
    hidden.inflow_mol = 0.;
    hidden.residual_mol = hidden.total_mol - 1.;
    assert!(model.check(&hidden).is_err());
}

#[test]
fn strict_form_and_ranges() {
    for (key, bad) in [
        ("model", json!("closed_pair/1")),
        ("format", json!("harmony.network/2")),
        ("id", json!("../input")),
        ("unit", json!("J")),
        ("frame", json!("moving")),
        ("provenance", json!("measured")),
        ("initial", json!([1., 0.])),
        ("initial", json!([-1., 0., 0.])),
        ("initial", json!([32.1, 0., 0.])),
        ("sampling", json!([1, 30])),
        ("rates_per_s", json!([0., 0., 0., 0.])),
        ("inflow_a", json!([0., 0.])),
        ("unexpected", json!(true)),
    ] {
        assert!(custom(|v| v[key] = bad).is_err(), "{key}");
    }
    assert!(custom(|v| v["rates_per_s"]["a_to_b"] = json!(0.26)).is_err());
    assert!(custom(|v| v["inflow_a"]["slope_mol_per_s2"] = json!(-0.001)).is_err());
    assert!(custom(|v| v["inflow_a"]["start_mol_per_s"] = json!(0.09)).is_err());
    assert!(custom(|v| v["sampling"]["intervals"] = json!(31)).is_err());
    let text = std::str::from_utf8(RAMP).unwrap();
    for bad in [
        "1e-500",
        "-1e-500",
        "1e500",
        "null",
        "true",
        "{}",
        "0.1, \"a_to_b\":0.2",
    ] {
        assert!(
            Network::parse(text.replacen("0.15", bad, 1).as_bytes()).is_err(),
            "{bad}"
        );
    }
    assert!(Network::parse(&vec![b' '; 65537]).is_err());
    for steps in [0, 3, 33, 64, u32::MAX] {
        assert!(Network::parse(RAMP).unwrap().simulate(steps).is_err());
    }
}

#[test]
fn a_reversed_gradient_can_drive_flow_toward_a() {
    let network = custom(|v| {
        v["initial"] = json!([0., 0., 2.]);
        v["inflow_a"] = json!({"start_mol_per_s":0.,"slope_mol_per_s2":0.});
    })
    .unwrap();
    let r = network.simulate(16).unwrap();
    assert!(r.samples[30].transfer_mol.iter().all(|v| *v < 0.));
    assert!(r.samples[30].stock_mol[0] > 0.);
}

#[test]
fn empty_zero_rate_control_and_decreasing_feed() {
    let network = custom(|v| {
        v["initial"] = json!([0., 0., 0.]);
        v["inflow_a"] = json!({"start_mol_per_s":0.05,"slope_mol_per_s2":-0.001});
        for k in ["a_to_b", "b_to_a", "b_to_c", "c_to_b"] {
            v["rates_per_s"][k] = json!(0.);
        }
    })
    .unwrap();
    let r = network.simulate(8).unwrap();
    assert!((r.samples[30].stock_mol[0] - 1.05).abs() < 2e-12);
    assert_eq!(r.samples[30].transfer_mol, [0., 0.]);
}
