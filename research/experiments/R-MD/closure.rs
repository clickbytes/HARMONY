use harmony_dimer_closure::{Closure, Domain, Error, PILOT, RECORD};
#[test]
fn rejects_another_regime() {
    for d in [
        Domain {
            bath_k: 300.0_f64.next_up(),
            ..PILOT
        },
        Domain {
            composition: "mixed",
            ..PILOT
        },
        Domain {
            interactions: "fluid",
            ..PILOT
        },
        Domain {
            particles_per_dimer: 1,
            ..PILOT
        },
        Domain {
            particle_da: 10.,
            ..PILOT
        },
        Domain {
            friction_per_ps: 0.,
            ..PILOT
        },
        Domain {
            spring_kj_mol_nm2: 100.,
            ..PILOT
        },
        Domain {
            rest_nm: 0.1,
            ..PILOT
        },
        Domain {
            period_nm: f64::NAN,
            ..PILOT
        },
        Domain {
            observable: "bead",
            ..PILOT
        },
    ] {
        assert_eq!(Closure::load(RECORD, d).unwrap_err(), Error::Domain);
    }
}
#[test]
fn every_record_byte_is_bound() {
    for i in 0..RECORD.len() {
        let mut bytes = RECORD.as_bytes().to_vec();
        bytes[i] ^= 1;
        assert_eq!(
            Closure::load(std::str::from_utf8(&bytes).unwrap(), PILOT).unwrap_err(),
            Error::Record
        );
    }
    let windows = RECORD.replace("\r\n", "\n").replace('\n', "\r\n");
    Closure::load(&windows, PILOT).unwrap();
}
#[test]
fn selected_times_only() {
    let c = Closure::load(RECORD, PILOT).unwrap();
    let mut previous = 1.;
    for t in (0..=20).chain([u32::MAX]) {
        let f = c.predict(t);
        if matches!(t, 4 | 8 | 16) {
            let view = f.unwrap();
            assert!(view.attenuation < previous && view.attenuation > 0.);
            assert!(
                view.sampling_95[0] < view.attenuation && view.sampling_95[1] > view.attenuation
            );
            assert!((view.persistence - 1.).abs() <= 1e-12);
            previous = view.attenuation;
        } else {
            assert_eq!(f.unwrap_err(), Error::Time);
        }
    }
}
