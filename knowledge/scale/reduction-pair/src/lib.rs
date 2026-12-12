//! EI-0001. One mole of A, initially no B. Two isolated portions, time exactly one second.
//! The observer may only see the pooled input or an explicit bounded fraction reading.
#![forbid(unsafe_code)]

use serde::Serialize;

pub const PPM: u32 = 1_000_000;
pub const FMOL_PER_MOL: u64 = 1_000_000_000_000_000;
pub const LIMIT_FMOL: u64 = FMOL_PER_MOL / 100;

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
pub enum Rates {
    #[serde(rename = "1_and_1_per_s")]
    Equal,
    #[serde(rename = "1_and_3_per_s")]
    Unequal,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
pub struct Reading {
    center_ppm: u32,
    radius_ppm: u32,
}

impl Reading {
    pub fn new(center_ppm: u32, radius_ppm: u32) -> Result<Self, &'static str> {
        if center_ppm > PPM || radius_ppm > PPM {
            return Err("fraction or absolute error outside [0,1]");
        }
        Ok(Self {
            center_ppm,
            radius_ppm,
        })
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Information {
    Pooled,
    Additional(Reading),
}

impl Information {
    fn span(self) -> [u32; 2] {
        match self {
            Self::Pooled => [0, PPM],
            Self::Additional(r) => [
                r.center_ppm.saturating_sub(r.radius_ppm),
                (r.center_ppm + r.radius_ppm).min(PPM),
            ],
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Decision {
    PointWithinLimit,
    PointExcluded,
    Unresolved,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
pub struct Assessment {
    pub rates: Rates,
    pub information: Information,
    pub slow_fraction_ppm: [u32; 2],
    pub remaining_a_fmol: [u64; 2],
    pub minimax_error_fmol: [u64; 2],
    pub limit_fmol: u64,
    pub decision: Decision,
    pub supported_point_fmol: Option<u64>,
}

#[derive(Clone, Copy, Debug)]
pub struct Experiment {
    rates: Rates,
    first: [u64; 2],
    second: [u64; 2],
}

// The numerator of sum_{i=0}^n (-k)^i/i! has denominator n!.
// k is private to the two rate choices. 32!, the running products and the
// numerator magnitudes are below 10^36. The tail decreases from i=3.
fn retention(k: i128) -> [u64; 2] {
    let (mut num, mut den, mut power) = (1i128, 1i128, 1i128);
    let mut lower = 0;
    for n in 1..=32 {
        power *= -k;
        num = n * num + power;
        den *= n;
        if n == 31 {
            lower = decimal_floor(num, den);
        }
    }
    [lower, decimal_floor(num, den) + 1]
}

// Extract 15 digits by long division. Multiplying the numerator directly by
// 10^15 would overflow. Each intermediate here is less than ten times 32!.
fn decimal_floor(mut num: i128, den: i128) -> u64 {
    debug_assert!(0 < num && num < den);
    let mut result = 0;
    for _ in 0..15 {
        num *= 10;
        result = 10 * result + (num / den) as u64;
        num %= den;
    }
    result
}

impl Experiment {
    pub fn new(rates: Rates) -> Self {
        let first = retention(1);
        let second = if rates == Rates::Equal {
            first
        } else {
            retention(3)
        };
        Self {
            rates,
            first,
            second,
        }
    }

    /// Enclose the affine image of every real fraction in the requested interval.
    /// Use integer weights only for the endpoints. No grid restriction on the unknown.
    fn at(self, ppm: u32) -> [u64; 2] {
        let weight = u128::from(ppm);
        let whole = u128::from(PPM);
        let numerator = |j: usize| {
            weight * u128::from(self.first[j]) + (whole - weight) * u128::from(self.second[j])
        };
        [
            (numerator(0) / whole) as u64,
            numerator(1).div_ceil(whole) as u64,
        ]
    }

    pub fn assess(self, information: Information) -> Assessment {
        let span = information.span();
        let [lo, lo_upper] = self.at(span[0]);
        let [hi_lower, hi] = self.at(span[1]);
        // The true minimax error is half the exact width. Enclose it and
        // certify an explicit integer midpoint against both outer endpoints.
        let lower = hi_lower.saturating_sub(lo_upper) / 2;
        let point = (hi + lo) / 2;
        let upper = hi - point;
        let decision = if upper <= LIMIT_FMOL {
            Decision::PointWithinLimit
        } else if lower > LIMIT_FMOL {
            Decision::PointExcluded
        } else {
            Decision::Unresolved
        };
        Assessment {
            rates: self.rates,
            information,
            slow_fraction_ppm: span,
            remaining_a_fmol: [lo, hi],
            minimax_error_fmol: [lower, upper],
            limit_fmol: LIMIT_FMOL,
            decision,
            supported_point_fmol: (decision == Decision::PointWithinLimit).then_some(point),
        }
    }

    /// Evaluator only. The prediction path above cannot access this preparation.
    pub fn fine(self, slow_ppm: u32) -> Result<Prepared, &'static str> {
        if slow_ppm > PPM {
            return Err("invalid preparation");
        }
        let a = f64::from(slow_ppm) / f64::from(PPM);
        let b = f64::from(PPM - slow_ppm) / f64::from(PPM);
        let next = |amount, rate| {
            harmony_core::exchange(amount, 0., rate, 0., 1.).ok_or("unsupported exchange")
        };
        let first = next(a, 1.)?;
        let second = next(b, if self.rates == Rates::Equal { 1. } else { 3. })?;
        let pooled = [first[0] + second[0], first[1] + second[1]];
        let residuals = [
            first[0] + first[1] - a,
            second[0] + second[1] - b,
            pooled[0] + pooled[1] - 1.,
        ];
        if residuals.iter().any(|v| !v.is_finite() || v.abs() > 1e-12) {
            return Err("amount balance failed");
        }
        Ok(Prepared {
            slow_ppm,
            first_mol: first,
            second_mol: second,
            pooled_mol: pooled,
            residuals_mol: residuals,
        })
    }
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Prepared {
    pub slow_ppm: u32,
    pub first_mol: [f64; 2],
    pub second_mol: [f64; 2],
    pub pooled_mol: [f64; 2],
    pub residuals_mol: [f64; 3],
}
