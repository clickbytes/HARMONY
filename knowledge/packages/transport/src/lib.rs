//! Two reviewed requests compile to a single SI passive-interface solver.
#![forbid(unsafe_code)]
mod law;

use harmony_thermo::{Ideal, SI_SHA256_LF, STANDARD_MOL_M3};
pub use law::{Channel, Frame, Law};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

pub const ID: &str = "knowledge:HARMONY/passive-interface/0.1.0";

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Profile {
    Slab,
    Compartment,
}

#[derive(Clone, Copy, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Condition {
    OpenCircuit,
    Selective,
    VoltageClamp,
    AppliedCurrent,
    Sorbing,
}

#[derive(Clone, Copy, Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Marker {
    Absent,
    Left,
    Right,
}

/// Binary64 configuration for a pinned document. Accept raw data only via
/// [Profile::checked_parameters], before decimal conversion.
///
/// ```compile_fail
/// use harmony_passive_interface::Parameters;
/// let _ = serde_json::from_str::<Parameters>("{}");
/// ```
#[derive(Clone, Debug, Serialize, PartialEq)]
pub struct Parameters {
    pub profile: Profile,
    pub condition: Condition,
    pub roles: [String; 2],
    pub charges: [i8; 2],
    pub area_m2: f64,
    pub length_m: f64,
    pub volumes_m3: [f64; 2],
    pub diffusivities_m2_s: [f64; 2],
    pub temperature_k: f64,
    pub flow_m3_s: f64,
    pub ideal: bool,
    pub input_unit: String,
    pub levels: [u16; 4],
    pub times_s: [u32; 6],
}

#[derive(Clone, Debug, Serialize)]
pub struct Request {
    pub parameters: Parameters,
    pub left: u16,
    pub right: u16,
    pub marker: Marker,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Error {
    Source,
    Unsupported,
    Endpoints,
    Marker,
    Numerical,
    Charge,
}

#[derive(Debug, Serialize)]
pub struct Run {
    pub package: &'static str,
    pub law_sha256_lf: String,
    pub exchange_sha256_lf: String,
    pub parameters_sha256_lf: String,
    pub request: Request,
    pub law: Law,
    pub samples: Vec<Frame>,
}

fn digest(s: &str) -> String {
    format!("{:x}", Sha256::digest(s.replace("\r\n", "\n").as_bytes()))
}

impl Profile {
    fn source(self) -> (&'static str, &'static str) {
        match self {
            Profile::Slab => (
                include_str!("../slab.json"),
                "0011b8a22d41706dcabe174c913664afc7b8948ea7ffba5f4cbd8f20e8394962",
            ),
            Profile::Compartment => (
                include_str!("../compartment.json"),
                "5ecc089bfe751cadb00a96847b5434d7b13c240eaa2935b9f8145d82e12688c9",
            ),
        }
    }

    pub fn parameters(self) -> Result<Parameters, Error> {
        self.checked_parameters(self.source().0)
    }

    /// The two complete source records are the entire document allowlist.
    pub fn checked_parameters(self, source: &str) -> Result<Parameters, Error> {
        if source.len() > 4096 || digest(source) != self.source().1 {
            return Err(Error::Source);
        }
        let mut data: serde_json::Value =
            serde_json::from_str(source).map_err(|_| Error::Source)?;
        let map = data.as_object_mut().ok_or(Error::Source)?;
        fn field<T: serde::de::DeserializeOwned>(
            map: &mut serde_json::Map<String, serde_json::Value>,
            key: &str,
        ) -> Result<T, Error> {
            serde_json::from_value(map.remove(key).ok_or(Error::Source)?).map_err(|_| Error::Source)
        }
        let settings = Parameters {
            profile: field(map, "profile")?,
            condition: field(map, "condition")?,
            roles: field(map, "roles")?,
            charges: field(map, "charges")?,
            area_m2: field(map, "area_m2")?,
            length_m: field(map, "length_m")?,
            volumes_m3: field(map, "volumes_m3")?,
            diffusivities_m2_s: field(map, "diffusivities_m2_s")?,
            temperature_k: field(map, "temperature_k")?,
            flow_m3_s: field(map, "flow_m3_s")?,
            ideal: field(map, "ideal")?,
            input_unit: field(map, "input_unit")?,
            levels: field(map, "levels")?,
            times_s: field(map, "times_s")?,
        };
        if !map.is_empty() || settings.profile != self {
            return Err(Error::Source);
        }
        Ok(settings)
    }
}

fn faraday() -> Result<f64, Error> {
    let si = include_str!("../../../constants/si.json");
    if digest(si) != SI_SHA256_LF {
        return Err(Error::Source);
    }
    let doc: serde_json::Value = serde_json::from_str(si).map_err(|_| Error::Source)?;
    let value = |id: &str, unit: &str| {
        doc["values"]
            .as_array()?
            .iter()
            .find(|row| row["id"] == id && row["unit"] == unit)?
            .get("value")?
            .as_str()?
            .parse::<f64>()
            .ok()
    };
    Ok(value("e", "C").ok_or(Error::Source)? * value("N_A", "mol^-1").ok_or(Error::Source)?)
}

impl Request {
    pub fn new(profile: Profile, left: u16, right: u16, marker: Marker) -> Result<Self, Error> {
        Ok(Self {
            parameters: profile.parameters()?,
            left,
            right,
            marker,
        })
    }

    fn compile(&self) -> Result<Law, Error> {
        let p = &self.parameters;
        if *p != p.profile.parameters()? {
            return Err(Error::Unsupported);
        }
        if ![self.left, self.right].iter().all(|x| p.levels.contains(x)) {
            return Err(Error::Endpoints);
        }
        let [a, b] = p.diffusivities_m2_s;
        let endpoints = [f64::from(self.left), f64::from(self.right)];
        // All domain differences end here. Each lane carries a distinct species.
        let (effective, initial_mol_m3) = match (p.profile, self.marker) {
            (Profile::Slab, Marker::Absent) => {
                let salt = endpoints.map(|x| x / 1000.);
                ([2. * a * b / (a + b); 2], [salt, salt])
            }
            (Profile::Compartment, side @ (Marker::Left | Marker::Right)) => {
                let retained = if side == Marker::Left {
                    [0.001, 0.]
                } else {
                    [0., 0.001]
                };
                ([a, b], [endpoints.map(|x| x / 1e6), retained])
            }
            _ => return Err(Error::Marker),
        };
        let thermo = Ideal::new(p.temperature_k, STANDARD_MOL_M3).map_err(|_| Error::Source)?;
        Ok(Law {
            volumes_m3: p.volumes_m3,
            conductances_m3_s: effective.map(|d| p.area_m2 * d / p.length_m),
            initial_mol_m3,
            charges: p.charges,
            rt_j_mol: thermo.rt_j_mol(),
            faraday_c_mol: faraday()?,
        })
    }

    pub fn run(self) -> Result<Run, Error> {
        let law = self.compile()?;
        let samples = self
            .parameters
            .times_s
            .into_iter()
            .map(|t| law.sample(t))
            .collect::<Result<Vec<_>, _>>()?;
        Ok(Run {
            package: ID,
            law_sha256_lf: digest(include_str!("law.rs")),
            exchange_sha256_lf: digest(include_str!("../../../../src/exchange.rs")),
            parameters_sha256_lf: self.parameters.profile.source().1.into(),
            request: self,
            law,
            samples,
        })
    }
}
