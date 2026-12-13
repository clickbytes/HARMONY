use harmony_passive_interface::{Condition, Error, Marker, Profile, Request};

#[test]
fn check_the_complete_token_before_binary64_rounding() {
    for (profile, raw) in [
        (
            Profile::Slab,
            include_str!("../../../knowledge/packages/transport/slab.json"),
        ),
        (
            Profile::Compartment,
            include_str!("../../../knowledge/packages/transport/compartment.json"),
        ),
    ] {
        let text = raw.replace("\r\n", "\n");
        assert_eq!(profile.checked_parameters(&text), profile.parameters());
        assert_eq!(
            profile.checked_parameters(&text.replace('\n', "\r\n")),
            profile.parameters()
        );
        for mutation in [
            text.replace("\"flow_m3_s\": 0,", "\"flow_m3_s\": 1e-360,"),
            text.replace("298.15", "298.15000000000000000000000000001"),
            text.replace("\"ideal\": true", "\"ideal\": 1"),
        ] {
            assert_ne!(mutation, text);
            assert_eq!(
                profile.checked_parameters(&mutation).unwrap_err(),
                Error::Source
            );
        }
    }
}

fn inputs() -> [Request; 2] {
    [
        Request::new(Profile::Slab, 250, 1000, Marker::Absent).unwrap(),
        Request::new(Profile::Compartment, 250, 1000, Marker::Left).unwrap(),
    ]
}

#[test]
fn the_molecular_fit_does_not_transfer() {
    let record: serde_json::Value = serde_json::from_str(harmony_dimer_closure::RECORD).unwrap();
    let d = record["diffusion_m2_s"].as_f64().unwrap();
    for mut q in inputs() {
        q.parameters.diffusivities_m2_s[0] = d;
        assert_eq!(q.run().unwrap_err(), Error::Unsupported);
    }
}

#[test]
fn outside_the_frozen_ports() {
    for request in inputs() {
        for value in [
            Condition::VoltageClamp,
            Condition::AppliedCurrent,
            Condition::Sorbing,
        ] {
            let mut q = request.clone();
            q.parameters.condition = value;
            assert_eq!(q.run().unwrap_err(), Error::Unsupported);
        }
        for i in 0..15 {
            let mut q = request.clone();
            let p = &mut q.parameters;
            match i {
                0 => p.volumes_m3.swap(0, 1),
                1 => p.area_m2 = p.area_m2.next_up(),
                2 => p.length_m = 0.,
                3 => p.input_unit = "mol/L".into(),
                4 => p.times_s[2] += 1,
                5 => p.flow_m3_s = 1e-16,
                6 => p.ideal = false,
                7 => p.temperature_k = 300.,
                8 => p.diffusivities_m2_s[1] = 1e-8,
                9 => p.roles.swap(0, 1),
                10 => p.charges[0] = 2,
                11 => p.volumes_m3[0] = f64::NAN,
                12 => p.diffusivities_m2_s[0] = f64::INFINITY,
                13 => p.levels[0] = 99,
                _ => {
                    p.profile = if p.profile == Profile::Slab {
                        Profile::Compartment
                    } else {
                        Profile::Slab
                    }
                }
            }
            assert_eq!(q.run().unwrap_err(), Error::Unsupported);
        }
    }
}

#[test]
fn absent_and_retained_are_distinct() {
    assert_eq!(
        Request::new(Profile::Slab, 250, 500, Marker::Left)
            .unwrap()
            .run()
            .unwrap_err(),
        Error::Marker
    );
    assert_eq!(
        Request::new(Profile::Compartment, 250, 500, Marker::Absent)
            .unwrap()
            .run()
            .unwrap_err(),
        Error::Marker
    );
    assert_eq!(
        Request::new(Profile::Slab, 0, 500, Marker::Absent)
            .unwrap()
            .run()
            .unwrap_err(),
        Error::Endpoints
    );
    let r = Request::new(Profile::Compartment, 0, 0, Marker::Right)
        .unwrap()
        .run()
        .unwrap();
    for f in r.samples {
        assert_eq!(f.channels[0].amounts_mol, [0.; 2]);
        assert_eq!(f.channels[1].amounts_mol, [0., r.law.volumes_m3[1] * 0.001]);
        assert_eq!(f.loss_j, 0.);
    }
}

#[test]
fn both_regimes_use_the_identical_operator() {
    let [a, b] = inputs().map(|q| q.run().unwrap());
    assert_eq!(a.package, b.package);
    assert_eq!(a.law_sha256_lf, b.law_sha256_lf);
    assert_eq!(a.exchange_sha256_lf, b.exchange_sha256_lf);
    assert_ne!(a.parameters_sha256_lf, b.parameters_sha256_lf);
    for f in a.samples {
        assert_eq!(f.channels[0].transfer_mol, f.channels[1].transfer_mol);
        assert!(f.channels[0].rate_mol_s < 0.);
        assert_eq!(f.current_a, 0.);
    }
    for f in b.samples {
        assert_eq!(f.channels[1].transfer_mol, 0.);
        assert!(f.channels[0].rate_mol_s < 0.);
    }
}
