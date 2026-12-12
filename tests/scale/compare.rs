//! Fixed synthetic evidence for the independent Python comparison.
use harmony_knowledge::{Decoder, Origin, Quantity, Uncertainty, Unit};
use harmony_scale_bridge::*;
use serde_json::{Value, json};

fn allocations(total: Total, constraint: Constraint) -> Value {
    let set = total.prolong(constraint).unwrap();
    let mut values = Vec::new();
    for i in 0..set.cardinality() {
        let member = set.member(i).unwrap();
        assert_eq!(member.restrict(), Ok(total));
        values.push(match member {
            Cells::Chemical {
                a_umol: [a, b],
                b_umol: [c, d],
            } => json!([a, b, c, d]),
            Cells::Thermal { excess_mj: e } => json!(e),
        });
    }
    assert_eq!(set.member(set.cardinality()), Err(Error::OutsideEnsemble));
    json!(values)
}

fn enumerate() -> Value {
    let mut chemical = vec![];
    for a_umol in 0..=10 {
        for b_umol in 0..=10 {
            chemical.push(json!([
                a_umol,
                b_umol,
                allocations(Total::Chemical { a_umol, b_umol }, Constraint::Unobserved)
            ]));
        }
    }
    let mut thermal = vec![];
    let mut conditional = vec![];
    for excess_mj in 0..=20 {
        let total = Total::Thermal { excess_mj };
        thermal.push(json!([
            excess_mj,
            allocations(total, Constraint::Unobserved)
        ]));
        for lower in 0..=excess_mj {
            for upper in lower..=excess_mj {
                let info = Constraint::FirstEnergyMillijoules { lower, upper };
                conditional.push(json!([excess_mj, lower, upper, allocations(total, info)]));
            }
        }
    }
    json!({"chemical_umol":chemical,"thermal_mj":thermal,"conditional_mj":conditional})
}

fn summarize(set: Ensemble, rates: Rates, elapsed_s: u32) -> Value {
    let req = Request {
        space: Space::Pooled,
        elapsed_s,
        energy: Energy::NotTracked,
        model: Model::FirstOrder(rates),
        observable: Observable::RemainingAPoint,
    };
    let point = match set.forecast(req) {
        Ok(Forecast::Point {
            a_fmol,
            error_at_most_fmol,
            limit_fmol,
        }) => json!({"a_fmol":a_fmol,"bound_fmol":error_at_most_fmol,"limit_fmol":limit_fmol}),
        Err(Error::PointExcluded { minimax_fmol }) => json!({"excluded_fmol":minimax_fmol}),
        other => panic!("unexpected point decision {other:?}"),
    };
    let Ok(Forecast::Interval {
        a_fmol,
        endpoint_tolerance_fmol,
    }) = set.forecast(Request {
        observable: Observable::RemainingAInterval,
        ..req
    })
    else {
        panic!("missing interval")
    };
    let Ok(Forecast::Combined { a_plus_b_umol }) = set.forecast(Request {
        observable: Observable::CombinedAPlusB,
        ..req
    }) else {
        panic!("missing conservation account")
    };
    let first = |i| {
        let Cells::Chemical { a_umol, .. } = set.member(i).unwrap() else {
            unreachable!()
        };
        a_umol[0]
    };
    json!({"point":point,"range_fmol":a_fmol,"tolerance_fmol":endpoint_tolerance_fmol,
           "total_umol":a_plus_b_umol,"size":set.cardinality(),
           "support_umol":[first(0),first(set.cardinality()-1)]})
}

fn chemistry(rates: Rates) -> Value {
    let total = Total::Chemical {
        a_umol: 1_000_000,
        b_umol: 0,
    };
    let all = total.prolong(Constraint::Unobserved).unwrap();
    let model = harmony_reduction_pair::Experiment::new(rates);
    let mut fine = vec![];
    for j in 0..=1000 {
        let Cells::Chemical {
            a_umol: [slow, _], ..
        } = all.member(1000 * j).unwrap()
        else {
            unreachable!()
        };
        let result = model.fine(slow).unwrap();
        fine.push(json!([slow, result.pooled_mol, result.residuals_mol]));
    }
    let mut conditions = vec![];
    for center in [0, 500_000, 1_000_000] {
        for radius in [0, 30_000, 31_437, 31_438, 40_000, 62_874, 62_875] {
            let info = Constraint::FirstFraction(Reading::new(center, radius).unwrap());
            let set = total.prolong(info).unwrap();
            conditions.push(json!([center, radius, summarize(set, rates, 1)]));
        }
    }
    json!({"initial":summarize(all,rates,0),"pooled":summarize(all,rates,1),
           "conditional":conditions,"fine":fine})
}

fn temperature(excess_j: f64, c: f64) -> f64 {
    let q = |value, unit, origin| Quantity {
        value,
        unit,
        origin,
        uncertainty: Uncertainty::Exact,
    };
    let row = [
        q(excess_j, Unit::Joule, Origin::Derived),
        q(c, Unit::JoulePerKelvin, Origin::Assumed),
        q(300., Unit::Kelvin, Origin::Assumed),
    ];
    Decoder::Temperature.decode(&row).unwrap().output.value
}

fn thermal() -> Value {
    let mut samples = vec![];
    let all = Total::Thermal { excess_mj: 20000 }
        .prolong(Constraint::Unobserved)
        .unwrap();
    for index in 0..=20 {
        let cells = all.member(index * 1000).unwrap();
        let Cells::Thermal {
            excess_mj: [left, right],
        } = cells
        else {
            unreachable!()
        };
        let pooled = cells
            .restrict()
            .unwrap()
            .prolong(Constraint::Unobserved)
            .unwrap();
        for elapsed_s in 0..=30 {
            let req = Request {
                space: Space::Pooled,
                elapsed_s,
                energy: Energy::ExcessMillijoules,
                model: Model::InsulatedPair,
                observable: Observable::CapacityWeightedMean,
            };
            let Ok(Forecast::WeightedMean {
                kelvin,
                comparison_tolerance_k,
            }) = pooled.forecast(req)
            else {
                panic!("missing mean")
            };
            assert_eq!(
                pooled.forecast(Request {
                    observable: Observable::FirstTemperature,
                    ..req
                }),
                Err(Error::MissingLocalState)
            );
            let [u, v] = harmony_core::exchange(
                f64::from(left) / 1000.,
                f64::from(right) / 1000.,
                0.30 / 2.,
                0.30 / 6.,
                f64::from(elapsed_s),
            )
            .unwrap();
            let (t1, t2) = (temperature(u, 2.), temperature(v, 6.));
            samples.push(json!([
                left,
                elapsed_s,
                u,
                v,
                t1,
                t2,
                kelvin,
                comparison_tolerance_k
            ]));
        }
    }
    json!(samples)
}

fn main() {
    let result = json!({"allocations":enumerate(),"equal":chemistry(Rates::Equal),
                      "unequal":chemistry(Rates::Unequal),"thermal":thermal(),
                      "pooled_equal_mol":harmony_core::exchange(1.,0.,1.,0.,1.).unwrap(),
                      "pooled_average_rate_mol":harmony_core::exchange(1.,0.,2.,0.,1.).unwrap()});
    println!("{result}");
}
