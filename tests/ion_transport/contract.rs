use harmony_electrochemistry::{
    Activity, Closure, Drive, Error, LEVELS, Regime, Request, Role, Unit,
};

fn example() -> Request {
    Request::new(Regime::Binary, 250, 1000, Drive::Open, 0)
}

#[test]
fn no_default_ports() {
    let base = example();
    for req in [
        Request { left: None, ..base },
        Request {
            right: None,
            ..base
        },
        Request {
            drive: None,
            ..base
        },
        Request {
            left_mv: None,
            ..base
        },
    ] {
        assert_eq!(req.run().unwrap_err(), Error::MissingBoundary);
    }
    for bad in [0, 1, 126, 999, 1001, u16::MAX] {
        assert_eq!(
            Request {
                left: Some(bad),
                ..base
            }
            .run()
            .unwrap_err(),
            Error::State
        );
        assert_eq!(
            Request {
                right: Some(bad),
                ..base
            }
            .run()
            .unwrap_err(),
            Error::State
        );
    }
    assert_eq!(
        Request {
            left_mv: Some(126),
            ..base
        }
        .run()
        .unwrap_err(),
        Error::State
    );
}

#[test]
fn missing_physics_is_refused() {
    let base = example();
    for req in [
        Request {
            closure: Closure::Poisson,
            ..base
        },
        Request {
            activity: Activity::NonIdeal,
            ..base
        },
        Request {
            concentration_unit: Unit::MolePerCubicMetre,
            ..base
        },
        Request {
            charges: [2, -1],
            ..base
        },
        Request {
            charges: [-1, 1],
            ..base
        },
        Request {
            regime: Regime::Positive,
            ..base
        },
    ] {
        assert!(req.run().is_err());
    }
    for value in [0., -1., 1., f64::NAN, f64::INFINITY, 298.15_f64.next_up()] {
        assert_eq!(
            Request {
                kelvin: value,
                ..base
            }
            .run()
            .unwrap_err(),
            Error::State
        );
        assert_eq!(
            Request {
                standard_mol_m3: value,
                ..base
            }
            .run()
            .unwrap_err(),
            Error::State
        );
        assert_eq!(
            Request {
                diffusivities_m2_s: [1e-9, value],
                ..base
            }
            .run()
            .unwrap_err(),
            Error::Transport
        );
    }
    for (regime, drive) in [
        (Regime::Positive, Drive::StopNegative),
        (Regime::Negative, Drive::StopPositive),
        (Regime::Positive, Drive::Open),
        (Regime::Negative, Drive::Open),
    ] {
        assert_eq!(
            Request::new(regime, 250, 500, drive, 0).run().unwrap_err(),
            Error::UnsupportedDrive
        );
    }
}

#[test]
fn a_nernst_stop_only_applies_to_that_carrier() {
    for l in LEVELS {
        for r in LEVELS {
            for (regime, drive, i) in [
                (Regime::Positive, Drive::StopPositive, 0),
                (Regime::Negative, Drive::StopNegative, 1),
            ] {
                let single = Request::new(regime, l, r, drive, 0).run().unwrap();
                assert!(single.equilibrium);
                assert_eq!(single.species[i].net_mol_m2_s, 0.);
                assert_eq!(single.species[1 - i].role, Role::FixedCountercharge);
                assert!(
                    single
                        .positions
                        .iter()
                        .all(|s| s.chemical_j_mol[1 - i].is_none())
                );
                if l != r {
                    assert_ne!(single.species[i].migration_mol_m2_s, 0.);
                    assert_ne!(single.species[i].diffusion_mol_m2_s, 0.);
                    let both = Request::new(Regime::Binary, l, r, drive, 0).run().unwrap();
                    assert_eq!(both.species[i].net_mol_m2_s, 0.);
                    assert_ne!(both.species[1 - i].net_mol_m2_s, 0.);
                    assert!(!both.equilibrium);
                }
            }
        }
    }
}

#[test]
fn zero_current_can_carry_salt() {
    let out = example().run().unwrap();
    assert!(out.current_a.abs() < 1e-16 && !out.equilibrium);
    for f in out.species {
        assert!((f.net_mol_m2_s + 1e-6).abs() < 1e-18);
        assert!(f.dissipation_j > 0.);
    }
    assert!(out.dissipation_j > 0.);
    assert!(out.electrical_j.abs() < 1e-14);
}

#[test]
fn voltage_reference_does_not_change_total_work() {
    let a = Request::new(Regime::Binary, 500, 500, Drive::Up, 0)
        .run()
        .unwrap();
    let b = Request::new(Regime::Binary, 500, 500, Drive::Up, 125)
        .run()
        .unwrap();
    assert!(a.electrical_j > 0. && a.current_a < 0.);
    assert_eq!(a.current_a, b.current_a);
    assert_ne!(
        a.species[0].ports[0].electrical_j,
        b.species[0].ports[0].electrical_j
    );
    assert!((a.electrical_j - b.electrical_j).abs() < 1e-14);
    assert_eq!(a.dissipation_j, b.dissipation_j);
    assert_eq!(a.chemical_j, 0.);
}
