use harmony_transport::{CLOCKS, Error, GRIDS, PROFILES, Plan, Profile};

#[test]
fn admissible_combinations() {
    let mut refused = 0;
    for law in PROFILES {
        for n in GRIDS {
            for hz in CLOCKS {
                let result = Plan::new(law, n, hz);
                if n >= 32 && hz == 20 && !matches!(law, Profile::Static | Profile::Exchange) {
                    assert_eq!(result.unwrap_err(), Error::StepRestriction);
                    refused += 1;
                } else {
                    result.unwrap();
                }
            }
        }
        for n in [0, 1, 3, 6, 128, usize::MAX] {
            assert_eq!(Plan::new(law, n, 20).unwrap_err(), Error::Grid);
        }
        for hz in [0, 1, 10, 19, 21, u32::MAX] {
            assert_eq!(Plan::new(law, 16, hz).unwrap_err(), Error::Clock);
        }
    }
    assert_eq!(refused, 10);
}

#[test]
fn two_ports_and_internal_transfers() {
    let run = Plan::new(Profile::Boundary, 32, 100)
        .unwrap()
        .run()
        .unwrap();
    for frame in &run.frames {
        for (i, &[p, q]) in frame.through_faces_mol.iter().enumerate() {
            let expected = (0.002 - 0.001 * i as f64 / 32.) * frame.elapsed_s;
            assert!((p - expected).abs() < 1e-12);
            assert_eq!(q, 0.);
        }
        assert!((frame.species_mol[0] - 5. / 12. - 0.001 * frame.elapsed_s).abs() < 1e-12);
        assert!(frame.extent_mol.iter().all(|&x| x == 0.));
    }
}

#[test]
fn impulse_does_not_wrap() {
    let run = Plan::new(Profile::Impulse, 64, 100).unwrap().run().unwrap();
    let first = &run.frames[1];
    let row = &first.concentration_mol_m3;
    assert!(row[2][0] > 0.);
    assert!(row[3..].iter().all(|&v| v == [0.; 2]));
    assert_eq!(first.through_faces_mol[64], [0.; 2]);
    assert!(row.iter().all(|&[p, q]| p >= 0. && q == 0.));
}

#[test]
fn fast_exchange_preserves_positive_stocks() {
    let euler_p = 0.5 - 0.01 * (1500. * 0.5 - 500. * 0.5);
    assert!(euler_p < 0.);
    assert_eq!(euler_p + (1. - euler_p), 1.);
    let fast = Plan::new(Profile::Stiff, 64, 100).unwrap().run().unwrap();
    let first = &fast.frames[1].concentration_mol_m3;
    for &[p, q] in first {
        assert!((p - 0.25).abs() < 2e-9);
        assert!((q - 0.75).abs() < 2e-9);
    }
    assert_eq!(fast.pair_evaluations, 12800);
    assert!(fast.peak_species_balance_mol < 1e-11);
}

#[test]
fn a_closed_cell_has_the_same_isomer_as_the_native_example() {
    let model = harmony_chemistry::Case::Isomer
        .definition()
        .compile()
        .unwrap();
    let run = Plan::new(Profile::Exchange, 8, 200).unwrap().run().unwrap();
    for frame in run.frames {
        let reference = model.sample(500000, frame.step * 5).unwrap();
        for row in frame.concentration_mol_m3 {
            for (v, w) in row.into_iter().zip(&reference.concentration_mol_m3) {
                assert!((v - w).abs() < 1e-12);
            }
        }
    }
}
