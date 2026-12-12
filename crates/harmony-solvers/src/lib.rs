//! Conservative fixed-step reference for two linear edges and one external input.
#![forbid(unsafe_code)]

mod input;
use harmony_interactions::{Interaction, State, Unit};
pub use input::{MAX_BYTES, MODEL, Network};
use serde::Serialize;

const LIMIT: f64 = 2e-12;
pub const RESOLUTIONS: [u32; 6] = [1, 2, 4, 8, 16, 32];
/// Rows A, B and C. Columns A to B and B to C.
pub const INCIDENCE: [[i8; 2]; 3] = [[-1, 0], [1, -1], [0, 1]];

fn check_matrix(n: &[[i8; 2]; 3]) -> Result<(), &'static str> {
    for (col, (source, sink)) in [(0, 1), (1, 2)].into_iter().enumerate() {
        if n.iter().map(|row| i16::from(row[col])).sum::<i16>() != 0 {
            return Err("unbalanced internal transfer");
        }
        if n[source][col] != -1 || n[sink][col] != 1 {
            return Err("reversed or miswired transfer");
        }
    }
    Ok(())
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Sample {
    pub seconds: u32,
    pub stock_mol: [f64; 3],
    pub transfer_mol: [f64; 2],
    pub inflow_mol: f64,
    pub total_mol: f64,
    pub residual_mol: f64,
}

#[derive(Debug, PartialEq, Serialize)]
pub struct Trajectory {
    pub model: &'static str,
    pub id: String,
    pub steps_per_second: u32,
    pub evaluations: u32,
    pub samples: Vec<Sample>,
}

type Triple = [f64; 3];

fn stocks_ok(x: Triple) -> Result<(), &'static str> {
    if x.iter().all(|v| v.is_finite() && *v >= 0.) {
        Ok(())
    } else {
        Err("negative or nonfinite stock")
    }
}

/// The same amount debited at the source is credited at the destination.
/// The third input is the external contribution, applied to A only.
fn advance(x: Triple, n: &[[i8; 2]; 3], flows: Triple, h: f64) -> Result<Triple, &'static str> {
    let increment = flows.map(|q| q * h);
    let mut next = x;
    for (row, stock) in next.iter_mut().enumerate() {
        let internal = f64::from(n[row][0]) * increment[0] + f64::from(n[row][1]) * increment[1];
        let delta = if row == 0 {
            internal + increment[2]
        } else {
            internal
        };
        *stock += delta;
        if delta != 0. && *stock == x[row] {
            return Err("unresolved stock change");
        }
    }
    stocks_ok(next)?;
    Ok(next)
}

impl Network {
    /// Evaluate each internal law once from a common stage state.
    fn flux(&self, t: f64, x: Triple) -> Triple {
        let edge = |i: usize| {
            self.edges[i]
                .contribution(State {
                    unit: Unit::Moles,
                    stocks: [x[i], x[i + 1]],
                })
                .initial_rate
        };
        [edge(0), edge(1), self.inflow(t)]
    }

    /// Check individual signed balances in addition to the closed total.
    pub fn check(&self, sample: &Sample) -> Result<(), &'static str> {
        if sample.seconds > 30 {
            return Err("outside observation clock");
        }
        stocks_ok(sample.stock_mol)?;
        let [a, b, c] = sample.stock_mol;
        let [ab, bc] = sample.transfer_mol;
        let feed = sample.inflow_mol;
        let total = a + b + c;
        let expected_input = self.boundary_integral(f64::from(sample.seconds));
        let residual = total - self.initial.iter().sum::<f64>() - feed;
        if feed < 0.
            || sample.total_mol != total
            || sample.residual_mol != residual
            || [
                a - self.initial[0] + ab - feed,
                b - self.initial[1] - ab + bc,
                c - self.initial[2] - bc,
                feed - expected_input,
                residual,
                total - self.initial.iter().sum::<f64>() - expected_input,
            ]
            .iter()
            .any(|e| !e.is_finite() || e.abs() > LIMIT)
        {
            return Err("component, boundary or total balance failed");
        }
        Ok(())
    }

    pub fn simulate(&self, steps_per_second: u32) -> Result<Trajectory, &'static str> {
        self.integrate(steps_per_second, &INCIDENCE)
    }

    fn integrate(&self, steps: u32, n: &[[i8; 2]; 3]) -> Result<Trajectory, &'static str> {
        check_matrix(n)?;
        if !RESOLUTIONS.contains(&steps) {
            return Err("unsupported step count");
        }
        let mut x = self.initial;
        let mut ledger = [0.; 3];
        let h = 1. / f64::from(steps);
        let mut samples = Vec::with_capacity(31);
        let mut evaluations = 0;
        for index in 0..=30 * steps {
            if index % steps == 0 {
                let total_mol = x.iter().sum::<f64>();
                let sample = Sample {
                    seconds: index / steps,
                    stock_mol: x,
                    transfer_mol: [ledger[0], ledger[1]],
                    inflow_mol: ledger[2],
                    total_mol,
                    residual_mol: total_mol - self.initial.iter().sum::<f64>() - ledger[2],
                };
                self.check(&sample)?;
                samples.push(sample);
            }
            if index == 30 * steps {
                break;
            }
            // Classical four-stage Runge-Kutta on the stocks and integrated rates.
            let t = f64::from(index) * h;
            let k1 = self.flux(t, x);
            let k2 = self.flux(t + h / 2., advance(x, n, k1, h / 2.)?);
            let k3 = self.flux(t + h / 2., advance(x, n, k2, h / 2.)?);
            let k4 = self.flux(t + h, advance(x, n, k3, h)?);
            evaluations += 4;
            let mean = std::array::from_fn(|i| (k1[i] + 2. * (k2[i] + k3[i]) + k4[i]) / 6.);
            x = advance(x, n, mean, h)?;
            for i in 0..3 {
                ledger[i] += h * mean[i];
            }
        }
        Ok(Trajectory {
            model: MODEL,
            id: self.id.clone(),
            steps_per_second: steps,
            evaluations,
            samples,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn manufactured_sign_errors_fail_before_integration() {
        let model = Network::parse(include_bytes!(
            "../../../knowledge/models/networks/ramp.json"
        ))
        .unwrap();
        for edge in 0..2 {
            let mut n = INCIDENCE;
            n[edge][edge] *= -1;
            assert_eq!(
                model.integrate(1, &n).unwrap_err(),
                "unbalanced internal transfer"
            );
            n[edge + 1][edge] *= -1;
            assert_eq!(
                model.integrate(1, &n).unwrap_err(),
                "reversed or miswired transfer"
            );
        }
    }
}
