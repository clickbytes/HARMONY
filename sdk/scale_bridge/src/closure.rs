//! Observable-specific closures. The target space and time, retained energy,
//! physical law and measurement are separate request fields.
use super::{Constraint, Ensemble, Error, Rates, Total};
use harmony_knowledge::{Decoder, Origin, Quantity, Uncertainty, Unit};
use harmony_reduction_pair::{Decision, Experiment, FMOL_PER_MOL, Information, LIMIT_FMOL};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Space {
    Pooled,
    IndividualCells,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Energy {
    NotTracked,
    ExcessMillijoules,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Model {
    FirstOrder(Rates),
    InsulatedPair,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Observable {
    RemainingAPoint,
    RemainingAInterval,
    CombinedAPlusB,
    CapacityWeightedMean,
    FirstTemperature,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Request {
    pub space: Space,
    pub elapsed_s: u32,
    pub energy: Energy,
    pub model: Model,
    pub observable: Observable,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Forecast {
    /// A bound on the error of this particular integer midpoint.
    Point {
        a_fmol: u64,
        error_at_most_fmol: u64,
        limit_fmol: u64,
    },
    /// Outward rounding on each endpoint. Width is preparation uncertainty.
    Interval {
        a_fmol: [u64; 2],
        endpoint_tolerance_fmol: u64,
    },
    Combined {
        a_plus_b_umol: u64,
    },
    /// Error criterion for the synthetic comparison, not a sensor precision.
    WeightedMean {
        kelvin: f64,
        comparison_tolerance_k: f64,
    },
}

impl Ensemble {
    /// Forecast only a declared observable, never an arbitrarily selected member.
    pub fn forecast(self, request: Request) -> Result<Forecast, Error> {
        if request.space != Space::Pooled {
            return Err(Error::UnsupportedSpace);
        }
        match (self.total(), request.model) {
            (Total::Chemical { a_umol, b_umol }, Model::FirstOrder(rates)) => {
                if request.energy != Energy::NotTracked {
                    return Err(Error::UnsupportedEnergy);
                }
                if request.elapsed_s > 1 {
                    return Err(Error::UnsupportedTime);
                }
                if request.observable == Observable::CombinedAPlusB {
                    return Ok(Forecast::Combined {
                        a_plus_b_umol: u64::from(a_umol) + u64::from(b_umol),
                    });
                }
                if !matches!(
                    request.observable,
                    Observable::RemainingAPoint | Observable::RemainingAInterval
                ) {
                    return Err(Error::UnsupportedObservable);
                }
                if (a_umol, b_umol) != (1_000_000, 0) {
                    return Err(Error::UnsupportedPreparation);
                }
                let info = match self.constraint() {
                    Constraint::FirstFraction(r) => Information::Additional(r),
                    Constraint::Unobserved => Information::Pooled,
                    _ => return Err(Error::IncompatibleConstraint),
                };
                chemical(rates, info, request)
            }
            (Total::Thermal { excess_mj }, Model::InsulatedPair) => {
                if request.energy != Energy::ExcessMillijoules {
                    return Err(Error::UnsupportedEnergy);
                }
                if request.elapsed_s > 30 {
                    return Err(Error::UnsupportedTime);
                }
                if excess_mj != 20_000 {
                    return Err(Error::UnsupportedPreparation);
                }
                match request.observable {
                    Observable::CapacityWeightedMean => weighted_mean(excess_mj),
                    Observable::FirstTemperature if self.cardinality() > 1 => {
                        Err(Error::MissingLocalState)
                    }
                    _ => Err(Error::UnsupportedObservable),
                }
            }
            _ => Err(Error::UnsupportedModel),
        }
    }
}

fn chemical(rates: Rates, info: Information, request: Request) -> Result<Forecast, Error> {
    let point = |a_fmol, error_at_most_fmol| Forecast::Point {
        a_fmol,
        error_at_most_fmol,
        limit_fmol: LIMIT_FMOL,
    };
    let interval = |a_fmol| Forecast::Interval {
        a_fmol,
        endpoint_tolerance_fmol: 3,
    };
    let wants_range = request.observable == Observable::RemainingAInterval;
    if request.elapsed_s == 0 {
        return Ok(if wants_range {
            interval([FMOL_PER_MOL; 2])
        } else {
            point(FMOL_PER_MOL, 0)
        });
    }
    let case = Experiment::new(rates).assess(info);
    if wants_range {
        return Ok(interval(case.remaining_a_fmol));
    }
    match (case.decision, case.supported_point_fmol) {
        (Decision::PointWithinLimit, Some(a)) => Ok(point(a, case.minimax_error_fmol[1])),
        (Decision::PointExcluded, _) => Err(Error::PointExcluded {
            minimax_fmol: case.minimax_error_fmol,
        }),
        _ => Err(Error::Unresolved),
    }
}

// Fixed context examples/thermal/context.json. The reference temperature is
// the same in both cells. Capacity, like excess energy, is additive here.
fn weighted_mean(excess_mj: u32) -> Result<Forecast, Error> {
    let exact = |value, unit, origin| Quantity {
        value,
        unit,
        origin,
        uncertainty: Uncertainty::Exact,
    };
    let inputs = [
        exact(f64::from(excess_mj), Unit::Millijoule, Origin::Derived),
        exact(2. + 6., Unit::JoulePerKelvin, Origin::Derived),
        exact(300., Unit::Kelvin, Origin::Assumed),
    ];
    let kelvin = Decoder::Temperature
        .decode(&inputs)
        .map_err(|_| Error::Unresolved)?
        .output
        .value;
    Ok(Forecast::WeightedMean {
        kelvin,
        comparison_tolerance_k: 1e-12,
    })
}
