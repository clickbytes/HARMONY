//! Stationary manufactured dilute ion profiles. SI units throughout.
//! Positive through-flow goes from the left reservoir to the right reservoir.
#![forbid(unsafe_code)]
use harmony_thermo::{Ideal, KELVIN, Potential, SI_SHA256_LF, STANDARD_MOL_M3};
use serde::Serialize;
use serde_json::Value;
use sha2::{Digest, Sha256};

pub const LEVELS: [u16; 4] = [125, 250, 500, 1000]; // mmol/m³
pub const GAUGES_MV: [u16; 2] = [0, 125];
const DIFFUSION: [f64; 2] = [1e-9, 2e-9];
const LENGTH: f64 = 0.001;
const AREA: f64 = 0.0001;
const SECONDS: f64 = 10.;

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Regime {
    Positive,
    Negative,
    Binary,
}
pub const REGIMES: [Regime; 3] = [Regime::Positive, Regime::Negative, Regime::Binary];

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Drive {
    Down,
    Zero,
    Up,
    StopPositive,
    StopNegative,
    Open,
}
pub const DRIVES: [Drive; 6] = [
    Drive::Down,
    Drive::Zero,
    Drive::Up,
    Drive::StopPositive,
    Drive::StopNegative,
    Drive::Open,
];

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Closure {
    Electroneutral,
    Poisson,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Activity {
    Ideal,
    NonIdeal,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Unit {
    MillimolePerCubicMetre,
    MolePerCubicMetre,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Role {
    Mobile,
    FixedCountercharge,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    MissingBoundary,
    UnsupportedDrive,
    Units,
    Closure,
    Activity,
    State,
    Transport,
    Source,
    Balance,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Request {
    pub regime: Regime,
    pub drive: Option<Drive>,
    pub left: Option<u16>,
    pub right: Option<u16>,
    pub concentration_unit: Unit,
    pub left_mv: Option<u16>,
    pub kelvin: f64,
    pub standard_mol_m3: f64,
    pub activity: Activity,
    pub closure: Closure,
    /// Order is positive, negative. Fixed backgrounds have D = 0 by definition.
    pub charges: [i8; 2],
    pub diffusivities_m2_s: [f64; 2],
}

impl Regime {
    fn diffusivities(self) -> [f64; 2] {
        match self {
            Self::Positive => [DIFFUSION[0], 0.],
            Self::Negative => [0., DIFFUSION[1]],
            Self::Binary => DIFFUSION,
        }
    }
    pub fn allows(self, drive: Drive) -> bool {
        match drive {
            Drive::StopPositive => self != Self::Negative,
            Drive::StopNegative => self != Self::Positive,
            Drive::Open => self == Self::Binary,
            _ => true,
        }
    }
}

fn faraday(source: &str) -> Result<f64, Error> {
    let normalized = source.replace("\r\n", "\n");
    if format!("{:x}", Sha256::digest(normalized.as_bytes())) != SI_SHA256_LF {
        return Err(Error::Source);
    }
    let table: Value = serde_json::from_str(&normalized).map_err(|_| Error::Source)?;
    let constant = |name: &str, unit: &str| -> Result<f64, Error> {
        let row = table["values"]
            .as_array()
            .ok_or(Error::Source)?
            .iter()
            .find(|r| r["id"] == name)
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
    Ok(constant("e", "C")? * constant("N_A", "mol^-1")?)
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct State {
    pub x_m: f64,
    /// Common concentration, including the prescribed background where present.
    pub concentration_mol_m3: f64,
    pub phi_v: f64,
    pub electric_field_v_m: f64,
    pub chemical_j_mol: [Option<f64>; 2],
    pub electrochemical_j_mol: [Option<f64>; 2],
}

#[derive(Clone, Copy, Debug, Default, Serialize)]
pub struct Port {
    pub into_channel_mol: f64,
    pub charge_c: f64,
    pub chemical_j: f64,
    pub electrical_j: f64,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Flow {
    pub role: Role,
    pub diffusion_mol_m2_s: f64,
    pub migration_mol_m2_s: f64,
    pub net_mol_m2_s: f64,
    pub current_a: f64,
    pub ports: [Port; 2],
    pub dissipation_j: f64,
}

#[derive(Debug, Serialize)]
pub struct Run {
    pub request: Request,
    pub length_m: f64,
    pub area_m2: f64,
    pub duration_s: f64,
    pub rt_j_mol: f64,
    pub faraday_c_mol: f64,
    pub scaled_drop_right_minus_left: f64,
    pub voltage_right_minus_left_v: f64,
    pub positions: Vec<State>,
    pub species: [Flow; 2],
    pub current_a: f64,
    pub charge_c: f64,
    pub chemical_j: f64,
    pub electrical_j: f64,
    pub dissipation_j: f64,
    pub entropy_j_k: f64,
    pub equilibrium: bool,
}

struct Column {
    ideal: Ideal,
    faraday: f64,
    left: f64,
    delta: f64,
    log_ratio: f64,
    logarithmic_mean: f64,
    beta: f64,
    left_v: f64,
    delta_v: f64,
}

impl Request {
    pub fn new(regime: Regime, left: u16, right: u16, drive: Drive, left_mv: u16) -> Self {
        Self {
            regime,
            left: Some(left),
            right: Some(right),
            drive: Some(drive),
            left_mv: Some(left_mv),
            concentration_unit: Unit::MillimolePerCubicMetre,
            closure: Closure::Electroneutral,
            activity: Activity::Ideal,
            kelvin: KELVIN,
            standard_mol_m3: STANDARD_MOL_M3,
            charges: [1, -1],
            diffusivities_m2_s: regime.diffusivities(),
        }
    }

    fn validate(self) -> Result<Column, Error> {
        let (Some(left), Some(right), Some(drive), Some(mv)) =
            (self.left, self.right, self.drive, self.left_mv)
        else {
            return Err(Error::MissingBoundary);
        };
        if self.concentration_unit != Unit::MillimolePerCubicMetre {
            return Err(Error::Units);
        }
        if self.closure != Closure::Electroneutral {
            return Err(Error::Closure);
        }
        if self.activity != Activity::Ideal {
            return Err(Error::Activity);
        }
        if self.charges != [1, -1] || self.diffusivities_m2_s != self.regime.diffusivities() {
            return Err(Error::Transport);
        }
        if !self.regime.allows(drive) {
            return Err(Error::UnsupportedDrive);
        }
        if !LEVELS.contains(&left) || !LEVELS.contains(&right) || !GAUGES_MV.contains(&mv) {
            return Err(Error::State);
        }
        let ideal = Ideal::new(self.kelvin, self.standard_mol_m3).map_err(|_| Error::State)?;
        let faraday = faraday(include_str!("../../../constants/si.json"))?;
        let left = f64::from(left) / 1000.;
        let right = f64::from(right) / 1000.;
        let delta = right - left;
        let log_ratio = (right / left).ln();
        let logarithmic_mean = if delta == 0. { left } else { delta / log_ratio };
        let beta = match drive {
            Drive::Down => -1.,
            Drive::Zero => 0.,
            Drive::Up => 1.,
            Drive::StopPositive => -log_ratio,
            Drive::StopNegative => log_ratio,
            Drive::Open => {
                (DIFFUSION[1] - DIFFUSION[0]) / (DIFFUSION[0] + DIFFUSION[1]) * log_ratio
            }
        };
        Ok(Column {
            ideal,
            faraday,
            left,
            delta,
            log_ratio,
            logarithmic_mean,
            beta,
            left_v: f64::from(mv) / 1000.,
            delta_v: beta * ideal.rt_j_mol() / faraday,
        })
    }

    pub fn run(self) -> Result<Run, Error> {
        let c = self.validate()?;
        let positions = (0..=8)
            .map(|i| c.state(self, f64::from(i) / 8.))
            .collect::<Result<Vec<_>, _>>()?;
        let ends = [positions[0], positions[8]];
        let species = [c.flow(self, 0, ends)?, c.flow(self, 1, ends)?];
        let current_a = species.iter().map(|f| f.current_a).sum::<f64>();
        let charge_c = current_a * SECONDS;
        let chemical_j = species
            .iter()
            .flat_map(|f| f.ports)
            .map(|p| p.chemical_j)
            .sum::<f64>();
        let electrical_j = species
            .iter()
            .flat_map(|f| f.ports)
            .map(|p| p.electrical_j)
            .sum::<f64>();
        let dissipation_j = species.iter().map(|f| f.dissipation_j).sum::<f64>();
        let round_trip = species.iter().map(|f| f.ports[0].charge_c).sum::<f64>();
        if (round_trip - charge_c).abs() > 1e-15
            || (electrical_j + charge_c * c.delta_v).abs() > 1e-14
            || (chemical_j + electrical_j - dissipation_j).abs() > 1e-14
        {
            return Err(Error::Balance);
        }
        let equilibrium = species.iter().all(|f| f.net_mol_m2_s == 0.);
        Ok(Run {
            request: self,
            length_m: LENGTH,
            area_m2: AREA,
            duration_s: SECONDS,
            rt_j_mol: c.ideal.rt_j_mol(),
            faraday_c_mol: c.faraday,
            scaled_drop_right_minus_left: c.beta,
            voltage_right_minus_left_v: c.delta_v,
            positions,
            species,
            current_a,
            charge_c,
            chemical_j,
            electrical_j,
            dissipation_j,
            entropy_j_k: dissipation_j / self.kelvin,
            equilibrium,
        })
    }
}

impl Column {
    fn state(&self, req: Request, u: f64) -> Result<State, Error> {
        let concentration_mol_m3 = self.left + self.delta * u;
        let fraction = if self.delta == 0. {
            u
        } else {
            (concentration_mol_m3 / self.left).ln() / self.log_ratio
        };
        let phi_v = self.left_v + self.delta_v * fraction;
        // E = −dφ/dx. The logarithmic mean also covers a constant concentration.
        let electric_field_v_m =
            -self.delta_v * self.logarithmic_mean / (LENGTH * concentration_mol_m3);
        let Potential::Finite(chemical) = self
            .ideal
            .chemical_potential(0., concentration_mol_m3)
            .map_err(|_| Error::State)?
        else {
            return Err(Error::State);
        };
        let mut chemical_j_mol = [None; 2];
        let mut electrochemical_j_mol = [None; 2];
        for i in 0..2 {
            if req.diffusivities_m2_s[i] > 0. {
                let z = f64::from(req.charges[i]);
                chemical_j_mol[i] = Some(chemical);
                electrochemical_j_mol[i] = Some(chemical + z * self.faraday * phi_v);
            }
        }
        Ok(State {
            x_m: u * LENGTH,
            concentration_mol_m3,
            phi_v,
            electric_field_v_m,
            chemical_j_mol,
            electrochemical_j_mol,
        })
    }

    fn flow(&self, req: Request, i: usize, ends: [State; 2]) -> Result<Flow, Error> {
        let d = req.diffusivities_m2_s[i];
        if d == 0. {
            return Ok(Flow {
                role: Role::FixedCountercharge,
                diffusion_mol_m2_s: 0.,
                migration_mol_m2_s: 0.,
                net_mol_m2_s: 0.,
                current_a: 0.,
                ports: [Port::default(); 2],
                dissipation_j: 0.,
            });
        }
        let z = f64::from(req.charges[i]);
        let diffusion_mol_m2_s = -d * self.delta / LENGTH;
        let migration_mol_m2_s = -d * self.logarithmic_mean * z * self.beta / LENGTH;
        // Evaluate the electrochemical driving force once, before scaling.
        // This permits exact cancellation without a concentration or flux floor.
        let force = self.log_ratio + z * self.beta;
        let net_mol_m2_s = -d * self.logarithmic_mean * force / LENGTH;
        let amount = net_mol_m2_s * AREA * SECONDS;
        let current_a = net_mol_m2_s * AREA * z * self.faraday;
        let mut ports = [Port::default(); 2];
        for (j, point) in ends.iter().enumerate() {
            let into_channel_mol = if j == 0 { amount } else { -amount };
            let charge_c = into_channel_mol * z * self.faraday;
            ports[j] = Port {
                into_channel_mol,
                charge_c,
                electrical_j: charge_c * point.phi_v,
                chemical_j: into_channel_mol * point.chemical_j_mol[i].ok_or(Error::State)?,
            };
        }
        let dissipation_j = -amount * self.ideal.rt_j_mol() * force;
        let left = ends[0].electrochemical_j_mol[i].ok_or(Error::State)?;
        let right = ends[1].electrochemical_j_mol[i].ok_or(Error::State)?;
        if !dissipation_j.is_finite()
            || dissipation_j < 0.
            || (diffusion_mol_m2_s + migration_mol_m2_s - net_mol_m2_s).abs() > 1e-18
            || (dissipation_j - amount * (left - right)).abs() > 1e-14
            || (ports[0].charge_c - current_a * SECONDS).abs() > 1e-15
        {
            return Err(Error::Balance);
        }
        Ok(Flow {
            role: Role::Mobile,
            diffusion_mol_m2_s,
            migration_mol_m2_s,
            net_mol_m2_s,
            current_a,
            ports,
            dissipation_j,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn charge_unit_and_edition_are_bound() {
        let text = include_str!("../../../constants/si.json");
        assert!((faraday(text).unwrap() - 96485.33212331002).abs() < 2e-11);
        assert_eq!(faraday(&text.replace("\"C\"", "\"A\"")), Err(Error::Source));
        assert_eq!(
            faraday(&text.replace("SI-2019", "other")),
            Err(Error::Source)
        );
    }
}
