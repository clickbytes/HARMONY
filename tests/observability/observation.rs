use harmony_observe::{
    Comparison, Policy, detector, observe,
    uncertainty::{Breakdown, Propagation, pair_weights, propagate},
};
use harmony_solvers::{Network, Sample};
use serde_json::{Value, json};

fn fixture(a: f64) -> (Network, Vec<Sample>) {
    let mut doc: Value =
        serde_json::from_slice(include_bytes!("../../knowledge/models/networks/pair.json"))
            .unwrap();
    doc["initial"] = json!([a, 1. - a, 0.]);
    let n = Network::parse(&serde_json::to_vec(&doc).unwrap()).unwrap();
    let rows = n.simulate(32).unwrap().samples;
    (n, rows)
}

#[test]
fn same_total_until_a_measurement_distinguishes_preparations() {
    let (a, x) = fixture(1.);
    let (b, y) = fixture(0.);
    for d in 0..=32 {
        let xa = observe(&a, &x, Policy::Total, d).unwrap();
        let ya = observe(&b, &y, Policy::Total, d).unwrap();
        assert_eq!(xa, ya);
        let xb = observe(&a, &x, Policy::WithA, d).unwrap();
        let yb = observe(&b, &y, Policy::WithA, d).unwrap();
        assert_eq!(xa.compare(&xb), Comparison::Incomparable);
        assert_eq!(xa.policy(), Policy::Total);
        assert_eq!(xa.decision_s(), d);
        assert_eq!(
            xa.compare(&ya),
            if d < 2 {
                Comparison::NoReadings
            } else {
                Comparison::Indistinguishable
            }
        );
        assert_eq!(
            xb.compare(&yb),
            match d {
                0..=1 => Comparison::NoReadings,
                2..=6 => Comparison::Indistinguishable,
                _ => Comparison::Distinct {
                    first_available_s: 7
                },
            }
        );
        assert!(
            xa.readings()
                .iter()
                .all(|r| r.total_umol == 1_000_000 && r.a_umol.is_none())
        );
        assert!(
            xb.readings()
                .iter()
                .all(|r| r.available_s <= d && r.a_umol.is_some() == (r.sampled_s > 0))
        );
    }
}

#[test]
fn future_absence_and_corruption_cannot_change_visible_history() {
    let (net, mut rows) = fixture(0.5);
    for policy in [Policy::Total, Policy::WithA] {
        let visible = observe(&net, &rows, policy, 11).unwrap();
        assert_eq!(visible.readings().len(), 2);
        assert_eq!(visible, observe(&net, &rows[..6], policy, 11).unwrap());
        assert!(observe(&net, &rows[..5], policy, 11).is_err());
        let mut future = rows.clone();
        future[10].stock_mol = [f64::NAN; 3];
        future[4].seconds = 400;
        assert_eq!(visible, observe(&net, &future, policy, 11).unwrap());
        assert!(observe(&net, &future, policy, 12).is_err());
        assert!(observe(&net, &rows, policy, 33).is_err());
        assert_eq!(observe(&net, &[], policy, 1).unwrap().readings(), []);
        assert_eq!(
            visible.compare(&observe(&net, &rows, policy, 10).unwrap()),
            Comparison::Incomparable
        );
    }
    rows.swap(5, 6);
    assert!(observe(&net, &rows, Policy::WithA, 7).is_err());
}

#[test]
fn changing_inflow_is_included_in_the_aggregate() {
    let n = Network::parse(include_bytes!("../../knowledge/models/networks/ramp.json")).unwrap();
    let rows = n.simulate(32).unwrap().samples;
    let h = observe(&n, &rows, Policy::Total, 32).unwrap();
    for reading in h.readings() {
        let t = reading.sampled_s;
        assert_eq!(reading.total_umol, 1_000_000 + 10_000 * t + 500 * t * t);
    }
}

#[test]
fn detector_order_and_linear_control() {
    for x in [[1., 0., 0.], [0.5, 0.5, 0.], [0., 0., 1.]] {
        let r = detector(x, 0.6).unwrap();
        assert_eq!(r.pool_first_mol, 0.4);
        assert_eq!(r.threshold_first_mol, if x[0] == 0.5 { 0. } else { 0.4 });
        let control = detector(x, 0.).unwrap();
        assert_eq!(
            (control.pool_first_mol, control.threshold_first_mol),
            (1., 1.)
        );
    }
    for bad in [f64::NAN, f64::INFINITY, -1., 101.] {
        assert!(detector([bad, 0., 0.], 0.).is_err());
        assert!(detector([1., 0., 0.], bad).is_err());
    }
}

fn known(w: [f64; 2], s: [f64; 2], r: Option<f64>) -> f64 {
    let Propagation::Known { standard_mol } = propagate(w, s, r).unwrap() else {
        panic!("missing propagation")
    };
    standard_mol
}

#[test]
fn missing_is_not_uncorrelated() {
    let both = [1., 1.];
    let std = [0.003, 0.004];
    assert_eq!(
        propagate(both, std, None),
        Ok(Propagation::MissingCorrelation)
    );
    for (r, expected) in [(-1., 0.001), (0., 0.005), (1., 0.007)] {
        assert!((known(both, std, Some(r)) - expected).abs() < 1e-14);
        assert!((known([-1., 1.], std, Some(-r)) - expected).abs() < 1e-14);
    }
    assert_eq!(known([1., 0.], std, None), std[0]);
    assert_eq!(known(both, [0., std[1]], None), std[1]);
    assert_eq!(known([1., -1.], std, Some(1.)), 0.001);
    assert_eq!(known([1., 1.], [0.003; 2], Some(-1.)), 0.);
}

#[test]
fn cancellation_and_weight_limits_are_explicit() {
    let ulp = 2f64.powi(-53);
    let r = known([1. - ulp, 1.], [1. - ulp, 1. - 2. * ulp], Some(-1.));
    assert_eq!(r, ulp * ulp);
    for bad in [f64::NAN, f64::INFINITY, -1.1, 1.1] {
        assert!(propagate([1., 1.], [1., 1.], Some(bad)).is_err());
        assert!(propagate([1., bad], [1., 1.], None).is_err());
        assert!(propagate([1., 1.], [1., bad], None).is_err());
    }
    assert!(propagate([1., 1.], [1., -0.1], None).is_err());
    assert!(propagate([1., 1e-14], [1., 1.], None).is_err());
    assert!(propagate([1., 1.], [1., 1e-14], None).is_err());
    assert_eq!(pair_weights(0), Ok([1., 0.]));
    assert!(pair_weights(31).is_err());
    assert!(Breakdown::closed_pair(-0.1, Propagation::MissingCorrelation).is_err());
    assert!(
        Breakdown::closed_pair(
            0.,
            Propagation::Known {
                standard_mol: f64::NAN
            }
        )
        .is_err()
    );
}
