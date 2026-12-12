//! Two correlated amount inputs, one linear output. No distribution or coverage assumption.
use serde::Serialize;

#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
#[serde(tag = "status", rename_all = "snake_case")]
pub enum Propagation {
    Known { standard_mol: f64 },
    MissingCorrelation,
}

/// Linear sensitivities in mol/mol. This bounded profile admits only magnitudes
/// in [1e-12, 1] and exact zero for weights and marginal uncertainties.
pub fn propagate(
    weights: [f64; 2],
    standard_mol: [f64; 2],
    rho: Option<f64>,
) -> Result<Propagation, &'static str> {
    let supported = |x: f64| x == 0. || (1e-12..=1.).contains(&x);
    if !weights.iter().all(|w| supported(w.abs()))
        || !standard_mol.into_iter().all(supported)
        || rho.is_some_and(|r| !(-1.0..=1.0).contains(&r))
    {
        return Err("unsupported sensitivities, uncertainty or correlation");
    }
    let [a, b] = weights;
    let [sa, sb] = standard_mol;
    let x = a * sa;
    let y = b * sb;
    if x == 0. || y == 0. {
        return Ok(Propagation::Known {
            standard_mol: x.abs() + y.abs(),
        });
    }
    let Some(r) = rho else {
        return Ok(Propagation::MissingCorrelation);
    };
    // Use a nonnegative variance decomposition to retain small residuals at cancellation.
    // Product residuals recover differences that round to identical products.
    let magnitude = x.abs() - y.abs();
    let delta = magnitude + (a.abs().mul_add(sa, -x.abs()) - b.abs().mul_add(sb, -y.abs()));
    let effective = if x.is_sign_negative() == y.is_sign_negative() {
        r
    } else {
        -r
    };
    let common = (2. * x.abs() * y.abs() * (1. + effective)).sqrt();
    Ok(Propagation::Known {
        standard_mol: delta.hypot(common),
    })
}

/// Sensitivities of A(t) in the specific closed, first-order pair only.
pub fn pair_weights(seconds: u32) -> Result<[f64; 2], &'static str> {
    if seconds > 30 {
        return Err("outside pair clock");
    }
    let converted = -(-0.2 * f64::from(seconds)).exp_m1();
    Ok([1. - 0.75 * converted, 0.25 * converted])
}

/// Assessor-only diagnostics for the frozen demonstration. A sampled discrepancy
/// is not a standard deviation. Unassessed model discrepancy has no numeric default.
#[derive(Debug, Serialize)]
pub struct Breakdown {
    numerical: Numerical,
    parameter: Propagation,
    model_form: &'static str,
    boundary: &'static str,
    measurement: Measurement,
}
#[derive(Debug, Serialize)]
struct Numerical {
    max_sampled_stock_difference_mol: f64,
}
#[derive(Debug, Serialize)]
struct Measurement {
    ideal_rounding_half_width_mol: f64,
    noise: &'static str,
}

impl Breakdown {
    pub fn closed_pair(
        max_sampled_difference_mol: f64,
        parameter: Propagation,
    ) -> Result<Self, &'static str> {
        if !max_sampled_difference_mol.is_finite()
            || max_sampled_difference_mol < 0.
            || matches!(parameter,Propagation::Known{standard_mol:s} if !s.is_finite() || s<0.)
        {
            return Err("invalid discrepancy or standard uncertainty");
        }
        Ok(Self {
            numerical: Numerical {
                max_sampled_stock_difference_mol: max_sampled_difference_mol,
            },
            parameter,
            model_form: "unassessed",
            boundary: "fixed_zero_inflow_by_assumption",
            measurement: Measurement {
                ideal_rounding_half_width_mol: 0.5e-6,
                noise: "none_simulated",
            },
        })
    }
}
