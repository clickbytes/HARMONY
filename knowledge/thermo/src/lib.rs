//! Ideal, isothermal conventions at a single declared reference state.
//! No fitted data. The local SI-2019 input is part of the executable.
#![forbid(unsafe_code)]
use serde::Serialize;
use serde_json::Value;
use sha2::{Digest, Sha256};

pub const SI_SHA256_LF: &str = "86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19";
pub const KELVIN: f64 = 298.15;
pub const STANDARD_MOL_M3: f64 = 1000.;
pub const LOG_TOLERANCE: f64 = 1e-12;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    Source,
    Temperature,
    StandardConcentration,
    Concentration,
    Coefficient,
    DetailedBalance,
    Numerical,
}

/// The zero-activity limit differs from a missing argument. It is not a
/// finite chemical potential and never participates in float arithmetic.
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Potential {
    Finite(f64),
    NegativeInfinity,
    PositiveInfinity,
}

#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct Ideal {
    kelvin: f64,
    standard_mol_m3: f64,
    gas_constant_j_mol_k: f64,
    rt_j_mol: f64,
}

fn gas_constant(source: &str) -> Result<f64, Error> {
    let normalized = source.replace("\r\n", "\n");
    if format!("{:x}", Sha256::digest(normalized.as_bytes())) != SI_SHA256_LF {
        return Err(Error::Source);
    }
    let table: Value = serde_json::from_str(&normalized).map_err(|_| Error::Source)?;
    if table["edition"] != "SI-2019" {
        return Err(Error::Source);
    }
    let read = |id: &str, unit: &str| -> Result<f64, Error> {
        let row = table["values"]
            .as_array()
            .ok_or(Error::Source)?
            .iter()
            .find(|row| row["id"] == id)
            .ok_or(Error::Source)?;
        if row["unit"] != unit
            || row["origin"] != "definition"
            || row["standard_uncertainty"] != "0"
        {
            return Err(Error::Source);
        }
        row["value"]
            .as_str()
            .ok_or(Error::Source)?
            .parse::<f64>()
            .map_err(|_| Error::Source)
    };
    Ok(read("k_B", "J K^-1")? * read("N_A", "mol^-1")?)
}

// Outward enclosures used only for the detailed-balance decision. Operate
// on the stored binary64 inputs, including RT. Avoid assuming a libm ln ULP bound.
#[derive(Clone, Copy)]
struct Bounds(f64, f64);

impl Bounds {
    fn plus(self, b: Self) -> Self {
        Self((self.0 + b.0).next_down(), (self.1 + b.1).next_up())
    }
    fn neg(self) -> Self {
        Self(-self.1, -self.0)
    }
    fn positive_product(self, b: Self) -> Self {
        debug_assert!(self.0 >= 0. && b.0 >= 0.);
        Self((self.0 * b.0).next_down(), (self.1 * b.1).next_up())
    }
}

fn log_mantissa(m: f64) -> Bounds {
    debug_assert!((1.0..=2.0).contains(&m));
    if m == 1. {
        return Bounds(0., 0.);
    }
    // m−1 is exact on this interval. Use ln m = 2 atanh(z), 0 < z ≤ 1/3.
    let z = Bounds(
        ((m - 1.) / (m + 1.).next_up()).next_down(),
        ((m - 1.) / (m + 1.).next_down()).next_up(),
    );
    let square = z.positive_product(z);
    let leading = 1f64 / 35.;
    let mut sum = Bounds(leading.next_down(), leading.next_up());
    for n in (0..17).rev() {
        let c = 1. / f64::from(2 * n + 1);
        sum = Bounds(c.next_down(), c.next_up()).plus(square.positive_product(sum));
    }
    // Remaining positive tail ≤ 2 (1/3)^37 * (9/8) / 37 < 2e-18.
    let value = z.positive_product(sum);
    Bounds(2. * value.0, (2. * value.1 + 2e-18).next_up())
}

fn log_parts(x: f64) -> (i32, Bounds) {
    debug_assert!(x.is_normal() && x > 0.);
    let bits = x.to_bits();
    let mantissa = f64::from_bits((bits & ((1u64 << 52) - 1)) | (1023u64 << 52));
    ((bits >> 52) as i32 - 1023, log_mantissa(mantissa))
}

fn log_ratio(forward: f64, reverse: f64, standard_factor: f64) -> Bounds {
    let (a, f) = log_parts(forward);
    let (b, r) = log_parts(reverse);
    let (c, s) = log_parts(standard_factor);
    // Cancel binary exponents exactly, even when the ratio would overflow.
    let e = a - b + c;
    let n = f64::from(e.abs());
    let shift = if e == 0 {
        Bounds(0., 0.)
    } else {
        log_mantissa(2.).positive_product(Bounds(n, n))
    };
    f.plus(r.neg())
        .plus(s)
        .plus(if e < 0 { shift.neg() } else { shift })
}

impl Ideal {
    pub fn new(kelvin: f64, standard_mol_m3: f64) -> Result<Self, Error> {
        if kelvin != KELVIN {
            return Err(Error::Temperature);
        }
        if standard_mol_m3 != STANDARD_MOL_M3 {
            return Err(Error::StandardConcentration);
        }
        let gas_constant_j_mol_k = gas_constant(include_str!("../../constants/si.json"))?;
        Ok(Self {
            kelvin,
            standard_mol_m3,
            gas_constant_j_mol_k,
            rt_j_mol: gas_constant_j_mol_k * kelvin,
        })
    }

    pub fn rt_j_mol(self) -> f64 {
        self.rt_j_mol
    }

    /// Dimensionless K from a standard Gibbs energy per mole of reaction.
    pub fn log_k(self, delta_g_standard_j_mol: f64) -> Result<f64, Error> {
        if !delta_g_standard_j_mol.is_finite() {
            return Err(Error::Coefficient);
        }
        let value = -delta_g_standard_j_mol / self.rt_j_mol;
        if delta_g_standard_j_mol != 0. && !value.is_normal() {
            return Err(Error::Numerical);
        }
        Ok(value)
    }

    /// The association quotient kf/kr has units of volume per amount.
    /// The kinetic order specifies the standard-state factor. Returns a
    /// conservative upper bound on the absolute logarithmic residual.
    /// A bound straddling the acceptance threshold gives Error::Numerical.
    pub fn check_rates(
        self,
        forward: f64,
        reverse_per_s: f64,
        order: Order,
        delta_g_standard_j_mol: f64,
    ) -> Result<f64, Error> {
        if [forward, reverse_per_s]
            .iter()
            .any(|k| !k.is_normal() || *k <= 0.)
        {
            return Err(Error::Coefficient);
        }
        let factor = match order {
            Order::First => 1.,
            Order::Association => self.standard_mol_m3,
        };
        let log_k = self.log_k(delta_g_standard_j_mol)?;
        let residual = log_ratio(forward, reverse_per_s, factor)
            .plus(Bounds(log_k.next_down(), log_k.next_up()).neg());
        let upper = residual.0.abs().max(residual.1.abs());
        if upper <= LOG_TOLERANCE.next_down() {
            Ok(upper)
        } else if residual.0 > LOG_TOLERANCE.next_up() || residual.1 < -LOG_TOLERANCE.next_up() {
            Err(Error::DetailedBalance)
        } else {
            Err(Error::Numerical)
        }
    }

    pub fn chemical_potential(
        self,
        standard_j_mol: f64,
        concentration_mol_m3: f64,
    ) -> Result<Potential, Error> {
        if !standard_j_mol.is_finite() {
            return Err(Error::Coefficient);
        }
        if !(0.0..=1.0).contains(&concentration_mol_m3) {
            return Err(Error::Concentration);
        }
        if concentration_mol_m3 == 0. {
            return Ok(Potential::NegativeInfinity);
        }
        // Avoid forming a vanishing ratio for tiny positive concentrations.
        let log_activity = concentration_mol_m3.ln() - self.standard_mol_m3.ln();
        let value = self.rt_j_mol.mul_add(log_activity, standard_j_mol);
        if !value.is_finite() || (log_activity != 0. && value == standard_j_mol) {
            return Err(Error::Numerical);
        }
        Ok(Potential::Finite(value))
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Order {
    First,
    Association,
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pin_and_units() {
        let text = include_str!("../../constants/si.json");
        assert_eq!(
            gas_constant(&text.replace("J K^-1", "J")),
            Err(Error::Source)
        );
        assert_eq!(
            gas_constant(&text.replace("1.380649", "1.38064")),
            Err(Error::Source)
        );
        let rt = Ideal::new(KELVIN, STANDARD_MOL_M3).unwrap();
        assert!((rt.gas_constant_j_mol_k - 8.31446261815324).abs() < 2e-15);
        for bad in [0., 1., -1., f64::INFINITY, f64::NAN] {
            assert_eq!(Ideal::new(bad, STANDARD_MOL_M3), Err(Error::Temperature));
            assert_eq!(Ideal::new(KELVIN, bad), Err(Error::StandardConcentration));
        }
    }

    #[test]
    fn zero_is_a_limit() {
        let system = Ideal::new(KELVIN, STANDARD_MOL_M3).unwrap();
        assert_eq!(
            system.chemical_potential(0., 0.),
            Ok(Potential::NegativeInfinity)
        );
        assert!(matches!(
            system.chemical_potential(0., f64::from_bits(1)),
            Ok(Potential::Finite(_))
        ));
        for x in [-1e-100, 1f64.next_up(), f64::INFINITY, f64::NAN] {
            assert_eq!(system.chemical_potential(0., x), Err(Error::Concentration));
        }
    }

    #[test]
    fn ambiguous_residuals_and_underflow_are_refused() {
        let s = Ideal::new(KELVIN, STANDARD_MOL_M3).unwrap();
        assert_eq!(s.log_k(f64::from_bits(1)), Err(Error::Numerical));
        assert_eq!(s.log_k(-f64::from_bits(1)), Err(Error::Numerical));
        assert_eq!(s.log_k(0.), Ok(0.));
        assert!(
            s.check_rates(
                0.2500000000002502,
                0.125,
                Order::Association,
                -18842.310583403927
            )
            .is_err()
        );
        assert!(
            s.check_rates(9.9999999999898e204, 1e205, Order::First, 0.)
                .is_err()
        );
        for v in [f64::MIN_POSITIVE, 1., 1e205, f64::MAX] {
            assert!(s.check_rates(v, v, Order::First, 0.).unwrap() <= LOG_TOLERANCE);
        }
    }

    #[test]
    fn the_rate_ratio_needs_units() {
        let s = Ideal::new(KELVIN, STANDARD_MOL_M3).unwrap();
        let dg = -s.rt_j_mol() * 2000f64.ln();
        assert!(s.check_rates(0.25, 0.125, Order::Association, dg).is_ok());
        assert_eq!(
            s.check_rates(0.25, 0.125, Order::First, dg),
            Err(Error::DetailedBalance)
        );
        assert_eq!(
            s.check_rates(0.25, 0., Order::Association, dg),
            Err(Error::Coefficient)
        );
    }
}
