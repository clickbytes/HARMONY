//! Central-value scalar mappings for the reference controls. No evolution.
#![forbid(unsafe_code)]
use harmony_knowledge::{Decoder, Origin, Quantity, Uncertainty, Unit};

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    Domain,
    Magnitude,
    Thermal(harmony_knowledge::Error),
}

fn positive(x: f64) -> Result<f64, Error> {
    if !x.is_finite() || x <= 0. {
        return Err(Error::Domain);
    }
    normal(x)
}

fn normal(x: f64) -> Result<f64, Error> {
    if x.is_normal() {
        Ok(x)
    } else {
        Err(Error::Magnitude)
    }
}

/// Stable for unequal positive masses without forming their product.
pub fn reduced_mass_kg(a_kg: f64, b_kg: f64) -> Result<f64, Error> {
    positive(a_kg)?;
    positive(b_kg)?;
    let lo = a_kg.min(b_kg);
    let hi = a_kg.max(b_kg);
    normal(lo / (1. + lo / hi))
}

/// Isolated Z=1 nonrelativistic level, zero at ionization. No spin or fine structure.
pub fn hydrogen_j(mu_kg: f64, c_m_s: f64, alpha: f64, n: u32) -> Result<f64, Error> {
    if n == 0 || alpha >= 1. {
        return Err(Error::Domain);
    }
    let speed = normal(positive(c_m_s)? * positive(alpha)? / f64::from(n))?;
    let scale = normal(positive(mu_kg)? * speed)?;
    normal(-scale * speed / 2.)
}

/// Free diffusion in one unbounded dimension with mean square displacement 2Dt.
pub fn diffusion_s(rms_m: f64, d_m2_s: f64) -> Result<f64, Error> {
    positive(d_m2_s)?;
    if rms_m == 0. {
        return Ok(0.);
    }
    normal(normal(positive(rms_m)? / d_m2_s)? * rms_m / 2.)
}

pub fn ev_to_j(ev: f64, j_per_ev: f64) -> Result<f64, Error> {
    positive(j_per_ev)?;
    if ev == 0. {
        return Ok(0.);
    }
    normal(normal(ev)? * j_per_ev)
}

pub fn j_to_ev(j: f64, j_per_ev: f64) -> Result<f64, Error> {
    positive(j_per_ev)?;
    if j == 0. {
        return Ok(0.);
    }
    normal(normal(j)? / j_per_ev)
}

/// Fixed synthetic interpretation. All three inputs remain explicit.
pub fn temperature_k(excess_j: f64, capacity_j_k: f64, reference_k: f64) -> Result<f64, Error> {
    let input = |value, unit| Quantity {
        value,
        unit,
        origin: Origin::Assumed,
        uncertainty: Uncertainty::Unknown,
    };
    let row = [
        input(excess_j, Unit::Joule),
        input(capacity_j_k, Unit::JoulePerKelvin),
        input(reference_k, Unit::Kelvin),
    ];
    Decoder::Temperature
        .decode(&row)
        .map(|x| x.output.value)
        .map_err(Error::Thermal)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn known_ratios() {
        assert_eq!(reduced_mass_kg(3., 6.), Ok(2.));
        assert_eq!(reduced_mass_kg(6., 3.), Ok(2.));
        assert_eq!(reduced_mass_kg(f64::MAX, f64::MAX), Ok(f64::MAX / 2.));
        assert_eq!(hydrogen_j(2., 4., 0.25, 2), Ok(-0.25));
        assert_eq!(diffusion_s(2., 1.), Ok(2.));
        assert_eq!(diffusion_s(0., 1.), Ok(0.));
        assert_eq!(temperature_k(20., 2., 300.), Ok(310.));
        assert_eq!(j_to_ev(-6., 2.), Ok(-3.));
        assert_eq!(ev_to_j(0., 2.), Ok(0.));
    }
    #[test]
    fn explicit_failures() {
        for bad in [-1., 0., f64::NAN, f64::INFINITY] {
            assert!(reduced_mass_kg(1., bad).is_err());
            assert!(hydrogen_j(bad, 1., 0.5, 1).is_err());
            assert!(hydrogen_j(1., bad, 0.5, 1).is_err());
            assert!(hydrogen_j(1., 1., bad, 1).is_err());
            assert!(diffusion_s(1., bad).is_err());
            assert!(ev_to_j(0., bad).is_err());
            assert!(j_to_ev(1., bad).is_err());
            assert!(temperature_k(1., bad, 1.).is_err());
        }
        assert!(hydrogen_j(1., 1., 1., 1).is_err());
        assert!(hydrogen_j(1., 1., 0.1, 0).is_err());
        assert!(diffusion_s(-1., 1.).is_err());
        assert!(ev_to_j(f64::MIN_POSITIVE, 0.25).is_err());
        assert!(j_to_ev(f64::MAX, 0.25).is_err());
        assert!(temperature_k(-1., 2., 300.).is_err());
    }
}
