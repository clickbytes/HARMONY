//! Delayed amount measurements. The controller receives only a History.
//! The operator chooses a policy and holds the network and raw samples.
#![forbid(unsafe_code)]

pub mod uncertainty;
use harmony_solvers::{Network, Sample};
use serde::Serialize;

const PERIOD_S: u32 = 5;
const LATENCY_S: u32 = 2;
pub const LAST_DECISION_S: u32 = 32;

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Policy {
    Total,
    WithA,
}

/// No fields for preparation, source, numerical residuals or future samples.
#[derive(Clone, Debug, Eq, PartialEq, Serialize)]
pub struct Reading {
    pub sampled_s: u32,
    pub available_s: u32,
    pub total_umol: u32,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub a_umol: Option<u32>,
}

#[derive(Clone, Debug, Eq, PartialEq, Serialize)]
pub struct History {
    format: &'static str,
    policy: Policy,
    decision_s: u32,
    readings: Vec<Reading>,
}

#[derive(Debug, Eq, PartialEq, Serialize)]
#[serde(tag = "result", rename_all = "snake_case")]
pub enum Comparison {
    Incomparable,
    NoReadings,
    Indistinguishable,
    Distinct { first_available_s: u32 },
}

impl History {
    pub fn readings(&self) -> &[Reading] {
        &self.readings
    }
    pub fn decision_s(&self) -> u32 {
        self.decision_s
    }
    pub fn policy(&self) -> Policy {
        self.policy
    }
    /// Compare only what these two messages expose. This does not test global uniqueness.
    pub fn compare(&self, other: &Self) -> Comparison {
        if self.policy != other.policy || self.decision_s != other.decision_s {
            return Comparison::Incomparable;
        }
        if self.readings.is_empty() {
            return Comparison::NoReadings;
        }
        for (x, y) in self.readings.iter().zip(&other.readings) {
            if x != y {
                return Comparison::Distinct {
                    first_available_s: x.available_s,
                };
            }
        }
        Comparison::Indistinguishable
    }
}

fn digitize(amount: f64) -> Result<u32, &'static str> {
    let ticks = (amount * 1_000_000.).round_ties_even();
    if !(0.0..=u32::MAX as f64).contains(&ticks) || amount < 0. {
        return Err("unavailable measurement");
    }
    Ok(ticks as u32)
}

/// The input is an indexed prefix of the network's regular one-second clock.
/// Unreleased and off-schedule rows are never read, counted or serialized.
pub fn observe(
    network: &Network,
    samples: &[Sample],
    policy: Policy,
    decision_s: u32,
) -> Result<History, &'static str> {
    if decision_s > LAST_DECISION_S {
        return Err("outside decision clock");
    }
    let mut readings = Vec::new();
    for sampled_s in (0..=30).step_by(PERIOD_S as usize) {
        let available_s = sampled_s + LATENCY_S;
        if available_s > decision_s {
            break;
        }
        let sample = samples
            .get(sampled_s as usize)
            .ok_or("unavailable measurement")?;
        if sample.seconds != sampled_s || network.check(sample).is_err() {
            return Err("unavailable measurement");
        }
        // Internal transfers cancel. Use the checked initial total and integrated
        // boundary, so roundoff in the later stock split cannot change a total
        // tick. The first iteration already checked the initial sample.
        let conserved = samples[0].total_mol + network.boundary_integral(f64::from(sampled_s));
        let total_umol = digitize(conserved)?;
        let a_umol = if policy == Policy::WithA && sampled_s != 0 {
            Some(digitize(sample.stock_mol[0])?)
        } else {
            None
        };
        readings.push(Reading {
            sampled_s,
            available_s,
            total_umol,
            a_umol,
        });
    }
    Ok(History {
        format: "harmony.observation/1",
        policy,
        decision_s,
        readings,
    })
}

/// A separate calibration control on three amounts in mol.
#[derive(Clone, Copy, Debug, Serialize)]
pub struct Response {
    pub pool_first_mol: f64,
    pub threshold_first_mol: f64,
}

pub fn detector(stocks: [f64; 3], threshold_mol: f64) -> Result<Response, &'static str> {
    if stocks
        .iter()
        .chain([&threshold_mol])
        .any(|x| !(0.0..=100.0).contains(x))
    {
        return Err("detector outside calibration");
    }
    let respond = |x: f64| (x - threshold_mol).max(0.);
    Ok(Response {
        pool_first_mol: respond(stocks.iter().sum()),
        threshold_first_mol: stocks.into_iter().map(respond).sum(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn digitize_after_pooling_and_use_even_ties() {
        assert_eq!(digitize(0.0000005), Ok(0));
        assert_eq!(digitize(0.0000015), Ok(2));
        assert_eq!(digitize(0.0000025), Ok(2));
        for x in [-1e-12, f64::INFINITY, f64::NAN, f64::MAX] {
            assert!(digitize(x).is_err());
        }
    }
}
