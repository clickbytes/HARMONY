use harmony_scale_bridge::*;

fn chemistry() -> Ensemble {
    Total::Chemical {
        a_umol: 1_000_000,
        b_umol: 0,
    }
    .prolong(Constraint::Unobserved)
    .unwrap()
}

fn chemical_request() -> Request {
    Request {
        space: Space::Pooled,
        elapsed_s: 1,
        energy: Energy::NotTracked,
        model: Model::FirstOrder(Rates::Unequal),
        observable: Observable::RemainingAPoint,
    }
}

fn thermal_request() -> Request {
    Request {
        space: Space::Pooled,
        elapsed_s: 30,
        energy: Energy::ExcessMillijoules,
        model: Model::InsulatedPair,
        observable: Observable::CapacityWeightedMean,
    }
}

#[test]
fn round_trip_is_one_sided() {
    let fine = Cells::Chemical {
        a_umol: [10, 20],
        b_umol: [20, 10],
    };
    let total = fine.restrict().unwrap();
    let set = total.prolong(Constraint::Unobserved).unwrap();
    assert_eq!(set.cardinality(), 31 * 31);
    assert_ne!(set.member(0).unwrap(), fine);
    assert_eq!(set.member(10 * 31 + 20), Ok(fine));
    for i in 0..set.cardinality() {
        assert_eq!(set.member(i).unwrap().restrict(), Ok(total));
    }
    assert_eq!(set.member(set.cardinality()), Err(Error::OutsideEnsemble));
    assert_eq!(set.member(u128::MAX), Err(Error::OutsideEnsemble));
}

#[test]
fn maximum_domain_does_not_wrap() {
    let max = u32::MAX;
    let total = Total::Chemical {
        a_umol: max,
        b_umol: max,
    };
    let set = total.prolong(Constraint::Unobserved).unwrap();
    assert_eq!(set.cardinality(), 1_u128 << 64);
    assert_eq!(
        set.member(0),
        Ok(Cells::Chemical {
            a_umol: [0, max],
            b_umol: [0, max]
        })
    );
    assert_eq!(
        set.member(u64::MAX.into()),
        Ok(Cells::Chemical {
            a_umol: [max, 0],
            b_umol: [max, 0]
        })
    );
    assert_eq!(
        set.member(1 << 32),
        Ok(Cells::Chemical {
            a_umol: [1, max - 1],
            b_umol: [0, max]
        })
    );
    assert_eq!(
        set.forecast(Request {
            observable: Observable::CombinedAPlusB,
            ..chemical_request()
        }),
        Ok(Forecast::Combined {
            a_plus_b_umol: 2 * u64::from(max)
        })
    );
    assert_eq!(
        set.forecast(chemical_request()),
        Err(Error::UnsupportedPreparation)
    );
    let heat = Total::Thermal { excess_mj: max }
        .prolong(Constraint::Unobserved)
        .unwrap();
    assert_eq!(heat.cardinality(), 1 << 32);
    assert_eq!(
        heat.member(max.into()).unwrap().restrict(),
        Ok(heat.total())
    );
    for cells in [
        Cells::Chemical {
            a_umol: [max, 1],
            b_umol: [0, 0],
        },
        Cells::Chemical {
            a_umol: [0, 0],
            b_umol: [1, max],
        },
        Cells::Thermal {
            excess_mj: [max, max],
        },
    ] {
        assert_eq!(cells.restrict(), Err(Error::Overflow));
    }
}

#[test]
fn conditioning_never_creates_negative_stocks() {
    let total = Total::Thermal { excess_mj: 20_000 };
    let bounded = |lower, upper| Constraint::FirstEnergyMillijoules { lower, upper };
    for limits in [bounded(1, 0), bounded(20_000, 20_001), bounded(0, u32::MAX)] {
        assert_eq!(total.prolong(limits), Err(Error::InvalidBounds));
    }
    let limited = total.prolong(bounded(1000, 2000)).unwrap();
    assert_eq!(limited.cardinality(), 1001);
    assert_eq!(
        limited.member(0),
        Ok(Cells::Thermal {
            excess_mj: [1000, 19000]
        })
    );
    assert_eq!(
        limited.member(1000),
        Ok(Cells::Thermal {
            excess_mj: [2000, 18000]
        })
    );
    let exact = total.prolong(bounded(0, 0)).unwrap();
    assert_eq!(exact.cardinality(), 1);
    assert_eq!(exact.member(1), Err(Error::OutsideEnsemble));
    assert_eq!(
        chemistry().total().prolong(bounded(0, 0)),
        Err(Error::IncompatibleConstraint)
    );
    let r = Constraint::FirstFraction(Reading::new(0, 40_000).unwrap());
    assert_eq!(total.prolong(r), Err(Error::IncompatibleConstraint));
    for other in [
        Total::Chemical {
            a_umol: 0,
            b_umol: 0,
        },
        Total::Chemical {
            a_umol: 1_000_000,
            b_umol: 1,
        },
    ] {
        assert_eq!(other.prolong(r), Err(Error::IncompatibleConstraint));
    }
    assert_eq!(chemistry().total().prolong(r).unwrap().cardinality(), 40001);
}

#[test]
fn point_and_interval_are_distinct() {
    let set = chemistry();
    let ask = chemical_request();
    assert!(matches!(
        set.forecast(ask),
        Err(Error::PointExcluded { .. })
    ));
    let range = set.forecast(Request {
        observable: Observable::RemainingAInterval,
        ..ask
    });
    assert_eq!(
        range,
        Ok(Forecast::Interval {
            a_fmol: [49_787_068_367_863, 367_879_441_171_443],
            endpoint_tolerance_fmol: 3
        })
    );
    let equal = set.forecast(Request {
        model: Model::FirstOrder(Rates::Equal),
        ..ask
    });
    assert!(matches!(
        equal,
        Ok(Forecast::Point {
            error_at_most_fmol: 1,
            ..
        })
    ));
    let initial = set.forecast(Request {
        elapsed_s: 0,
        ..ask
    });
    assert!(matches!(
        initial,
        Ok(Forecast::Point {
            a_fmol: 1_000_000_000_000_000,
            error_at_most_fmol: 0,
            ..
        })
    ));
    for (radius, ok) in [(31_437, true), (31_438, false)] {
        let r = Reading::new(500_000, radius).unwrap();
        let conditional = set.total().prolong(Constraint::FirstFraction(r)).unwrap();
        assert_eq!(conditional.forecast(ask).is_ok(), ok);
    }
}

#[test]
fn separate_granularity_axes() {
    let set = chemistry();
    let req = chemical_request();
    for (changed, reason) in [
        (
            Request {
                space: Space::IndividualCells,
                ..req
            },
            Error::UnsupportedSpace,
        ),
        (
            Request {
                elapsed_s: 2,
                ..req
            },
            Error::UnsupportedTime,
        ),
        (
            Request {
                energy: Energy::ExcessMillijoules,
                ..req
            },
            Error::UnsupportedEnergy,
        ),
        (
            Request {
                observable: Observable::CapacityWeightedMean,
                ..req
            },
            Error::UnsupportedObservable,
        ),
        (
            Request {
                model: Model::InsulatedPair,
                ..req
            },
            Error::UnsupportedModel,
        ),
    ] {
        assert_eq!(set.forecast(changed), Err(reason));
    }
}

#[test]
fn thermal_mean_never_supplies_a_lost_temperature() {
    let set = Total::Thermal { excess_mj: 20000 }
        .prolong(Constraint::Unobserved)
        .unwrap();
    let req = thermal_request();
    assert_eq!(
        set.forecast(req),
        Ok(Forecast::WeightedMean {
            kelvin: 302.5,
            comparison_tolerance_k: 1e-12
        })
    );
    assert_eq!(
        set.forecast(Request {
            observable: Observable::FirstTemperature,
            ..req
        }),
        Err(Error::MissingLocalState)
    );
    assert_eq!(
        set.forecast(Request {
            energy: Energy::NotTracked,
            ..req
        }),
        Err(Error::UnsupportedEnergy)
    );
    assert_eq!(
        set.forecast(Request {
            elapsed_s: 31,
            ..req
        }),
        Err(Error::UnsupportedTime)
    );
    let wrong = Total::Thermal { excess_mj: 0 }
        .prolong(Constraint::Unobserved)
        .unwrap();
    assert_eq!(wrong.forecast(req), Err(Error::UnsupportedPreparation));
}
