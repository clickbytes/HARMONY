//! Frozen parameters and constitutive laws for a single closed inventory.
use crate::Error;
use serde::Deserialize;
use sha2::{Digest, Sha256};

#[derive(Deserialize)]
pub(crate) struct Electrode {
    pub active: f64,
    pub radius_m: f64,
    pub max_mol_m3: f64,
    pub initial_mol_m3: f64,
    prefactor: f64,
    activation_j_mol: f64,
    offset_v: f64,
    slope_v: f64,
    exp_v: [f64; 2],
    steps: [[f64; 3]; 3],
}

impl Electrode {
    // Surface and volume mean concentrations coincide only in this reduction.
    pub fn interface(&self, c: f64, t: f64, volume: f64, cell: &Cell) -> Result<(f64, f64), Error> {
        let x = c / self.max_mol_m3;
        if !(x > 1e-6 && x < 1.0 - 1e-6) {
            return Err(Error::Inventory);
        }
        let mut u = self.offset_v + self.slope_v * x + self.exp_v[0] * (self.exp_v[1] * x).exp();
        for [a, b, d] in self.steps {
            u += a * (b * (x - d)).tanh();
        }
        u += cell.p.regularization_v * (x.recip() + (x - 1.).recip());
        let arrhenius =
            (self.activation_j_mol / cell.r * (cell.p.bath_k.recip() - t.recip())).exp();
        let j0 = self.prefactor
            * arrhenius
            * (cell.p.electrolyte_mol_m3 * c * (self.max_mol_m3 - c)).sqrt();
        let exchange_a = j0 * (3. * volume / self.radius_m);
        if u.is_finite() && exchange_a.is_finite() && exchange_a > 0. {
            Ok((u, exchange_a))
        } else {
            Err(Error::Inventory)
        }
    }
}

#[derive(Deserialize)]
pub(crate) struct Parameters {
    pub id: String,
    area_sides_m: [f64; 2],
    cell_volume_m3: f64,
    pub cooling_area_m2: f64,
    pub h_w_m2_k: f64,
    pub bath_k: f64,
    pub initial_k: f64,
    pub nominal_ah: f64,
    electrolyte_mol_m3: f64,
    pub lower_v: f64,
    pub upper_v: f64,
    thickness_m: [f64; 5],
    density_kg_m3: [f64; 5],
    heat_j_kg_k: [f64; 5],
    porosity: [f64; 5],
    pub negative: Electrode,
    pub positive: Electrode,
    regularization_v: f64,
}

pub(crate) struct Cell {
    pub p: Parameters,
    pub thermal_j_k: f64,
    pub vn: f64,
    pub vp: f64,
    pub liquid_mol: f64,
    pub f: f64,
    pub r: f64,
}

pub const PARAMS_SHA: &str = "a49b26632d95b9e4cc5a59dbfd527c7a00685906b9d14f022cafc162ab7d903a";
const SI_SHA: &str = "86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19";
fn checked(source: &str, pin: &str) -> Result<String, Error> {
    let s = source.replace("\r\n", "\n");
    if format!("{:x}", Sha256::digest(s.as_bytes())) != pin {
        return Err(Error::Source);
    }
    Ok(s)
}
impl Cell {
    pub fn new() -> Result<Self, Error> {
        let p: Parameters =
            serde_json::from_str(&checked(include_str!("../parameters.json"), PARAMS_SHA)?)
                .map_err(|_| Error::Source)?;
        let si: serde_json::Value = serde_json::from_str(&checked(
            include_str!("../../../../knowledge/constants/si.json"),
            SI_SHA,
        )?)
        .map_err(|_| Error::Source)?;
        let constant = |name: &str| -> Result<f64, Error> {
            si["values"]
                .as_array()
                .and_then(|a| a.iter().find(|row| row["id"] == name))
                .and_then(|row| row["value"].as_str())
                .and_then(|v| v.parse().ok())
                .ok_or(Error::Source)
        };
        let f = constant("e")? * constant("N_A")?;
        let r = constant("k_B")? * constant("N_A")?;
        let area = p.area_sides_m.iter().product::<f64>();
        let vn = area * p.thickness_m[1] * p.negative.active;
        let vp = area * p.thickness_m[3] * p.positive.active;
        let liquid_mol = area
            * p.electrolyte_mol_m3
            * (0..5)
                .map(|i| p.thickness_m[i] * p.porosity[i])
                .sum::<f64>();
        let thermal_j_k = p.cell_volume_m3
            * (0..5)
                .map(|i| p.thickness_m[i] * p.density_kg_m3[i] * p.heat_j_kg_k[i])
                .sum::<f64>()
            / p.thickness_m.iter().sum::<f64>();
        Ok(Self {
            p,
            f,
            r,
            vn,
            vp,
            liquid_mol,
            thermal_j_k,
        })
    }
}

#[test]
fn rejects_an_altered_source() {
    assert_eq!(checked("{}", PARAMS_SHA), Err(Error::Source));
    assert_eq!(checked("{}", SI_SHA), Err(Error::Source));
}
