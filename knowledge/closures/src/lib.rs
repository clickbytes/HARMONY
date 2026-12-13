//! A pinned synthetic diffusion coefficient coupled to one sealed-column mode.
#![forbid(unsafe_code)]
use harmony_transport::{Plan, Profile};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::f64::consts::PI;

pub const RECORD: &str = include_str!("../dimer.json");
pub const SHA256_LF: &str = "f23cc9508e6b2766771fd005ab9a8aeb3373b581c0c2930dc6dc0d9374c9dbe2";

/// Values are exact assignments. No interpolation in the bath or composition.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Domain<'a> {
    pub composition: &'a str,
    pub interactions: &'a str,
    pub particles_per_dimer: u32,
    pub particle_da: f64,
    pub spring_kj_mol_nm2: f64,
    pub rest_nm: f64,
    pub bath_k: f64,
    pub friction_per_ps: f64,
    pub period_nm: f64,
    pub observable: &'a str,
}

pub const PILOT: Domain<'static> = Domain {
    composition: "pure",
    interactions: "intramolecular_only",
    particles_per_dimer: 2,
    particle_da: 20.,
    spring_kj_mol_nm2: 1000.,
    rest_nm: 0.,
    bath_k: 300.,
    friction_per_ps: 5.,
    period_nm: 2.,
    observable: "center_of_mass_first_mode_attenuation",
};

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    Record,
    Domain,
    Time,
    Column,
}

#[derive(Deserialize)]
struct Estimate {
    diffusion_m2_s: f64,
    sampling_95_m2_s: [f64; 2],
}

#[derive(Debug)]
pub struct Closure {
    // Ordered as increasing attenuation amplitude (decreasing mobility).
    coefficients: [f64; 3],
    diffusive_ratio: f64,
    static_ratio: f64,
}

#[derive(Debug, Serialize)]
pub struct Forecast {
    pub time_ps: u32,
    pub attenuation: f64,
    pub sampling_95: [f64; 2],
    pub persistence: f64,
}

#[derive(Debug, Serialize)]
pub struct Report {
    pub closure_sha256_lf: &'static str,
    pub column_cells: usize,
    pub steps_per_s: u32,
    pub column_duration_s: f64,
    pub diffusive_ratio: f64,
    pub static_ratio: f64,
    pub forecasts: [Forecast; 3],
}

const N: usize = 64;
const RATE: u32 = 800;
const SECONDS: f64 = 2.;

fn ratio(profile: Profile) -> Result<f64, Error> {
    let run = Plan::new(profile, N, RATE)
        .and_then(Plan::run)
        .map_err(|_| Error::Column)?;
    let start = run.frames.first().ok_or(Error::Column)?;
    let end = run.frames.last().ok_or(Error::Column)?;
    if start.elapsed_s != 0. || end.elapsed_s != SECONDS {
        return Err(Error::Column);
    }
    let project = |c: &[[f64; 2]]| -> f64 {
        c.iter()
            .enumerate()
            .map(|(i, p)| (p[0] - 0.5) * (PI * (i as f64 + 0.5) / N as f64).cos())
            .sum()
    };
    let r = project(&end.concentration_mol_m3) / project(&start.concentration_mol_m3);
    if !r.is_finite() || r <= 0. || r > 1. {
        return Err(Error::Column);
    }
    Ok(r)
}

impl Closure {
    /// The local release is identified by its complete LF digest. Neither a
    /// substituted coefficient nor a modified uncertainty record is accepted.
    pub fn load(record: &str, domain: Domain<'_>) -> Result<Self, Error> {
        if domain != PILOT {
            return Err(Error::Domain);
        }
        if record.len() > 2048
            || format!(
                "{:x}",
                Sha256::digest(record.replace("\r\n", "\n").as_bytes())
            ) != SHA256_LF
        {
            return Err(Error::Record);
        }
        let estimate: Estimate = serde_json::from_str(record).map_err(|_| Error::Record)?;
        let [lo, hi] = estimate.sampling_95_m2_s;
        Ok(Self {
            coefficients: [hi, estimate.diffusion_m2_s, lo],
            diffusive_ratio: ratio(Profile::Diffusion)?,
            static_ratio: ratio(Profile::Static)?,
        })
    }

    pub fn predict(&self, time_ps: u32) -> Result<Forecast, Error> {
        if !matches!(time_ps, 4 | 8 | 16) {
            return Err(Error::Time);
        }
        // Map D*t/(1 nm)^2 onto the dimensionless time of the 1 m column.
        // For this single eigenmode, powers of a scalar compose the evolution.
        let power = |d: f64| d * 1e6 * f64::from(time_ps) / (0.01 * SECONDS);
        let [low, mid, high] = self
            .coefficients
            .map(|d| self.diffusive_ratio.powf(power(d)));
        Ok(Forecast {
            time_ps,
            attenuation: mid,
            sampling_95: [low, high],
            persistence: self.static_ratio.powf(power(self.coefficients[1])),
        })
    }

    pub fn report(&self) -> Result<Report, Error> {
        Ok(Report {
            closure_sha256_lf: SHA256_LF,
            column_cells: N,
            steps_per_s: RATE,
            column_duration_s: SECONDS,
            diffusive_ratio: self.diffusive_ratio,
            static_ratio: self.static_ratio,
            forecasts: [self.predict(4)?, self.predict(8)?, self.predict(16)?],
        })
    }
}
