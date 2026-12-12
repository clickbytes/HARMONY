use harmony_reduction_pair::{
    Decision::{PointExcluded, PointWithinLimit},
    Experiment, Information, LIMIT_FMOL, PPM, Rates, Reading,
};

#[test]
fn pooled_negative_and_equal_positive() {
    let original = Experiment::new(Rates::Unequal).assess(Information::Pooled);
    assert_eq!(original.slow_fraction_ppm, [0, PPM]);
    assert_eq!(original.decision, PointExcluded);
    assert!(original.minimax_error_fmol[0] > LIMIT_FMOL);
    assert_eq!(original.supported_point_fmol, None);
    let control = Experiment::new(Rates::Equal).assess(Information::Pooled);
    assert_eq!(control.decision, PointWithinLimit);
    assert_eq!(control.minimax_error_fmol, [0, 1]);
    assert!(control.supported_point_fmol.is_some());
    assert_eq!(control.remaining_a_fmol[1], original.remaining_a_fmol[1]);
}

#[test]
fn readings_are_limited_and_clipped() {
    let experiment = Experiment::new(Rates::Unequal);
    let with = |center, radius| {
        experiment.assess(Information::Additional(
            Reading::new(center, radius).unwrap(),
        ))
    };
    assert_eq!(with(1, 30_000).slow_fraction_ppm, [0, 30_001]);
    assert_eq!(with(PPM - 1, 30_000).slow_fraction_ppm, [969_999, PPM]);
    assert_eq!(with(PPM / 2, 30_000).decision, PointWithinLimit);
    assert_eq!(with(PPM / 2, 40_000).decision, PointExcluded);
    assert_eq!(with(0, 40_000).decision, PointWithinLimit);
    assert_eq!(
        with(PPM, PPM).remaining_a_fmol,
        experiment.assess(Information::Pooled).remaining_a_fmol
    );
    assert!(Reading::new(u32::MAX, 0).is_err());
    assert!(Reading::new(0, PPM + 1).is_err());
}

#[test]
fn closure_and_fine_evaluator() {
    for rates in [Rates::Equal, Rates::Unequal] {
        let ex = Experiment::new(rates);
        assert!(ex.fine(PPM + 1).is_err());
        for ppm in [0, 1, 123_457, 500_000, 999_999, PPM] {
            let prepared = ex.fine(ppm).unwrap();
            let exact_information = Information::Additional(Reading::new(ppm, 0).unwrap());
            let estimate = ex.assess(exact_information).supported_point_fmol.unwrap();
            assert!((estimate as f64 / 1e15 - prepared.pooled_mol[0]).abs() < 1e-12);
            assert!(prepared.residuals_mol.iter().all(|v| v.abs() < 1e-12));
        }
    }
}
