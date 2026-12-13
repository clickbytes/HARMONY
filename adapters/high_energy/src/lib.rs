//! Fixed G10.04 grid. Natural units with masses and scales in GeV.
#![forbid(unsafe_code)]
use serde::Serialize;
use std::f64::consts::PI;

const ZETA3: f64 = 1.2020569031595942;
const MZ: f64 = 91.1876;
pub const POLES: [f64; 4] = [170., 173.34, 173.513, 176.];
pub const BOUNDARY: [f64; 4] = [0.1171, 0.1181, 0.1185, 0.1191];

#[derive(Debug, Clone, Copy, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Scheme {
    Three,
    Continuity,
    Matched,
    Updated,
    OldLow,
    OldHigh,
    NewLow,
    NewHigh,
}

impl Scheme {
    pub const GRID: [Self; 8] = [
        Self::Three,
        Self::Continuity,
        Self::Matched,
        Self::Updated,
        Self::OldLow,
        Self::OldHigh,
        Self::NewLow,
        Self::NewHigh,
    ];

    fn settings(self) -> (bool, f64) {
        match self {
            Self::Three => (false, 0.),
            Self::Continuity => (false, 8.49),
            Self::Matched => (true, 8.49),
            Self::Updated => (true, 8.615),
            Self::OldLow => (true, 8.49 - 0.25),
            Self::OldHigh => (true, 8.49 + 0.25),
            Self::NewLow => (true, 8.615 - 0.017),
            Self::NewHigh => (true, 8.615 + 0.017),
        }
    }
}

#[derive(Debug, Serialize)]
pub struct Root {
    pub pole: f64,
    pub az: f64,
    pub scheme: Scheme,
    pub m: f64,
    pub a5: f64,
    pub a6: f64,
    pub residual: f64,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    Input,
    Scale,
    Convergence,
}

// For x = alpha_s/(4 pi), z = 1/x, integrate dt/dz over the
// inverse coupling. t = ln(mu^2/MZ^2), five active flavors.
fn reciprocal_flow(z: f64) -> f64 {
    let n = 5.;
    let b0 = 11. - 2. * n / 3.;
    let b1 = 102. - 38. * n / 3.;
    let b2 = 2857. / 2. - 5033. * n / 18. + 325. * n * n / 54.;
    let b3 = 149753. / 6. + 3564. * ZETA3 - n * (1078361. / 162. + 6508. * ZETA3 / 27.)
        + n * n * (50065. / 162. + 6472. * ZETA3 / 81.)
        + n * n * n * 1093. / 729.;
    1. / (b0 + (b1 + (b2 + b3 / z) / z) / z)
}

fn elapsed(start: f64, end: f64) -> f64 {
    const N: usize = 128;
    let dz = (end - start) / N as f64;
    let mut acc = reciprocal_flow(start) + reciprocal_flow(end);
    for j in 1..N {
        let weight = if j % 2 == 0 { 2. } else { 4. };
        acc += weight * reciprocal_flow(start + j as f64 * dz);
    }
    dz * acc / 3.
}

fn run5(az: f64, mu: f64) -> Result<f64, Error> {
    if !(150.0..=180.0).contains(&mu) {
        return Err(Error::Scale);
    }
    let start = 4. * PI / az;
    let t = 2. * (mu / MZ).ln();
    let mut z = start + t / reciprocal_flow(start);
    for _ in 0..6 {
        let residual = elapsed(start, z) - t;
        if residual.abs() <= 1e-13 {
            return Ok(4. * PI / z);
        }
        z -= residual / reciprocal_flow(z);
    }
    Err(Error::Convergence)
}

// Five to six flavors with the MS mass equal to the matching scale.
// The matching logarithm vanishes. Keep terms through (alpha5/pi)^3.
fn upward(a5: f64) -> f64 {
    let x = a5 / PI;
    let d3 = -564731. / 124416. + 5. * 2633. / 31104. + 82043. * ZETA3 / 27648.;
    a5 * (1. + x * x * (-11. / 72. + x * d3))
}

fn at(pole: f64, az: f64, scheme: Scheme, m: f64) -> Result<Root, Error> {
    let (matched, c4) = scheme.settings();
    let a5 = run5(az, m)?;
    let a6 = if matched { upward(a5) } else { a5 };
    let ratio = 1. + a6 * (0.4244 + a6 * (0.8345 + a6 * (2.375 + a6 * c4)));
    Ok(Root {
        pole,
        az,
        scheme,
        m,
        a5,
        a6,
        residual: m * ratio - pole,
    })
}

/// Invert the truncated forward series at its own MS scale.
/// Both arguments must equal one of the registered boundary values.
pub fn solve(pole: f64, az: f64, scheme: Scheme) -> Result<Root, Error> {
    if !POLES.contains(&pole) || !BOUNDARY.contains(&az) {
        return Err(Error::Input);
    }
    let (mut lo, mut hi) = (150., 180.);
    if at(pole, az, scheme, lo)?.residual >= 0. || at(pole, az, scheme, hi)?.residual <= 0. {
        return Err(Error::Convergence);
    }
    for _ in 0..52 {
        let mid = lo + (hi - lo) * 0.5;
        let r = at(pole, az, scheme, mid)?;
        if r.residual.abs() < 1e-12 {
            return Ok(r);
        }
        if r.residual > 0. { hi = mid } else { lo = mid }
    }
    Err(Error::Convergence)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn restricted_inputs() {
        for value in [f64::NAN, f64::INFINITY, 0., -1., 172., 1e19] {
            assert_eq!(
                solve(value, 0.1181, Scheme::Updated).unwrap_err(),
                Error::Input
            );
            assert_eq!(
                solve(170., value, Scheme::Updated).unwrap_err(),
                Error::Input
            );
        }
        for scale in [0., 149.99, 180.01, 1e19, f64::NAN] {
            assert_eq!(run5(0.1181, scale), Err(Error::Scale));
        }
    }
    #[test]
    fn boundaries() {
        for az in BOUNDARY {
            assert!(run5(az, 150.).unwrap() > run5(az, 180.).unwrap());
            for pole in POLES {
                for scheme in Scheme::GRID {
                    let r = solve(pole, az, scheme).unwrap();
                    assert!(r.residual.abs() < 1e-12 && r.m < pole && r.a5 < az);
                    assert_eq!(r.a6 < r.a5, scheme.settings().0);
                    assert!(r.a6 > 0.1);
                }
            }
        }
    }
    #[test]
    fn historical_running_gate() {
        assert!((run5(0.1185, 163.643).unwrap() - 0.1088).abs() <= 0.0003);
    }
}
