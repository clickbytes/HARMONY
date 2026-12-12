//! Native comparison runner for separate differential and algebraic models.
#![forbid(unsafe_code)]
use harmony_electrical::{Series, Solution};
use harmony_mechanics::Spring;
use serde::{Deserialize, Serialize, de::DeserializeOwned};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::io::{Read, Write};
use std::path::Path;

const INPUT_LIMIT: usize = 65536;
const OUTPUT_LIMIT: usize = 2 * 1024 * 1024;

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Request<T> {
    format: String,
    model: String,
    provenance: String,
    frame: String,
    parameters: T,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Mechanical {
    mass_g: u32,
    stiffness_n_per_m: u32,
    displacement_mm: i32,
    velocity_mm_per_s: i32,
    duration_s: u32,
    steps_per_s: u32,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Electrical {
    source_mv: i32,
    resistance_ohm: [u32; 2],
}

// Validate the decimal token before conversion can erase a tiny nonzero
// magnitude or turn a negative absorbed power into signed zero.
struct Number(f64);

impl<'de> Deserialize<'de> for Number {
    fn deserialize<D: serde::Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        use serde::de::Error;
        let token = <&serde_json::value::RawValue>::deserialize(d)?.get();
        let value = token.parse::<f64>().map_err(D::Error::custom)?;
        let mantissa = token.split(['e', 'E']).next().unwrap_or_default();
        let nonzero = mantissa.bytes().any(|b| matches!(b, b'1'..=b'9'));
        if !value.is_finite() || (nonzero && !value.is_normal()) {
            return Err(D::Error::custom("state number outside normal range"));
        }
        Ok(Self(value))
    }
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Dc<T> {
    current_a: T,
    junction_v: T,
    drops_v: [T; 2],
    resistor_absorption_w: [T; 2],
    source_absorption_w: T,
}

impl From<Dc<Number>> for Solution {
    fn from(v: Dc<Number>) -> Self {
        Self {
            current_a: v.current_a.0,
            junction_v: v.junction_v.0,
            drops_v: v.drops_v.map(|x| x.0),
            resistor_absorption_w: v.resistor_absorption_w.map(|x| x.0),
            source_absorption_w: v.source_absorption_w.0,
        }
    }
}
impl From<Solution> for Dc<f64> {
    fn from(v: Solution) -> Self {
        Self {
            current_a: v.current_a,
            junction_v: v.junction_v,
            drops_v: v.drops_v,
            resistor_absorption_w: v.resistor_absorption_w,
            source_absorption_w: v.source_absorption_w,
        }
    }
}

fn read(path: &Path, limit: usize) -> Result<Vec<u8>, &'static str> {
    if !path.is_file() {
        return Err("ordinary input file required");
    }
    let mut bytes = Vec::new();
    std::fs::File::open(path)
        .map_err(|_| "read failed")?
        .take((limit + 1) as u64)
        .read_to_end(&mut bytes)
        .map_err(|_| "read failed")?;
    if bytes.len() > limit {
        return Err("file too large");
    }
    Ok(bytes)
}

fn parse<T: DeserializeOwned + Serialize>(raw: &[u8], doc: &Value) -> Result<T, &'static str> {
    let value: T = serde_json::from_slice(raw).map_err(|_| "invalid request structure")?;
    if &serde_json::to_value(&value).map_err(|_| "invalid fields")? != doc {
        return Err("invalid request shape");
    }
    Ok(value)
}

fn request<T: DeserializeOwned + Serialize>(raw: &[u8], doc: &Value) -> Result<T, &'static str> {
    let req: Request<T> = parse(raw, doc)?;
    if req.format != "harmony.family/1"
        || req.provenance != "synthetic"
        || req.frame != "laboratory"
    {
        return Err("unsupported context");
    }
    Ok(req.parameters)
}

fn spring(p: Mechanical) -> Result<Value, &'static str> {
    let model = Spring::from_scaled(
        p.mass_g,
        p.stiffness_n_per_m,
        p.displacement_mm,
        p.velocity_mm_per_s,
    )?;
    let result = model.solve(p.duration_s, p.steps_per_s)?;
    let rows: Vec<_> = result
        .samples
        .iter()
        .map(|s| {
            json!({
                "step":s.step,"x_m":s.state.displacement_m,"v_m_per_s":s.state.velocity_m_per_s,
                "energy_j":s.energy_j,"phase_advance_rad":s.phase_advance_rad
            })
        })
        .collect();
    Ok(json!({
        "kind":"ode","method":"velocity_verlet","omega_rad_per_s":model.omega_rad_per_s(),
        "steps_per_s":p.steps_per_s,"force_evaluations":result.force_evaluations,
        "peak_relative_energy_error":result.peak_relative_energy_error,
        "endpoint_energy_change_j":result.endpoint_energy_change_j,
        "peak_phase_error_rad":result.peak_phase_error_rad,"samples":rows
    }))
}

fn circuit(p: Electrical, candidate: Option<&Path>) -> Result<Value, &'static str> {
    let model = Series::from_scaled(p.source_mv, p.resistance_ohm)?;
    let solved = model.initialize()?;
    let (state, candidate_sha256) = if let Some(path) = candidate {
        let bytes = read(path, INPUT_LIMIT)?;
        if bytes.iter().find(|x| !x.is_ascii_whitespace()) != Some(&b'{') {
            return Err("expected state object");
        }
        let given: Dc<Number> = serde_json::from_slice(&bytes).map_err(|_| "invalid state data")?;
        (given.into(), Some(format!("{:x}", Sha256::digest(&bytes))))
    } else {
        (solved, None)
    };
    let residual = model.check(state)?;
    Ok(json!({
        "kind":"algebraic","method":"nodal_conductance","linear_solves":1,
        "checked_candidate":candidate.is_some(),"candidate_sha256":candidate_sha256,"state":Dc::from(state),
        "residuals":{"current_a":residual.current_a,"loop_v":residual.loop_v,
                     "absorbed_w":residual.absorbed_w}
    }))
}

fn run(input: &Path, candidate: Option<&Path>) -> Result<Vec<u8>, &'static str> {
    let raw = read(input, INPUT_LIMIT)?;
    let doc: Value = serde_json::from_slice(&raw).map_err(|_| "invalid JSON")?;
    let result = match doc.get("model").and_then(Value::as_str) {
        Some(harmony_mechanics::MODEL) if candidate.is_none() => spring(request(&raw, &doc)?)?,
        Some(harmony_electrical::MODEL) => circuit(request(&raw, &doc)?, candidate)?,
        _ => return Err("unsupported model or action"),
    };
    let mut output = serde_json::to_vec(&json!({"format":"harmony.family-result/1",
        "model":doc["model"],"provenance":"synthetic","engine":"native_rust",
        "input_sha256":format!("{:x}",Sha256::digest(&raw)),"result":result
    }))
    .map_err(|_| "serialization failed")?;
    output.push(b'\n');
    if output.len() > OUTPUT_LIMIT {
        return Err("output budget exceeded");
    }
    Ok(output)
}

fn execute() -> Result<Vec<u8>, &'static str> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    match args.as_slice() {
        [command, input] if command == "run" => run(Path::new(input), None),
        [command, input, state] if command == "check" => {
            run(Path::new(input), Some(Path::new(state)))
        }
        [command, input, trace] if command == "replay" => {
            if run(Path::new(input), None)? != read(Path::new(trace), OUTPUT_LIMIT)? {
                return Err("replay differs");
            }
            Ok(b"{\"matching_replay\":true}\n".to_vec())
        }
        _ => Err("usage: harmony-families run INPUT | check CIRCUIT STATE | replay INPUT TRACE"),
    }
}

fn main() {
    match execute() {
        Ok(bytes) => {
            if std::io::stdout().lock().write_all(&bytes).is_err() {
                std::process::exit(2)
            }
        }
        Err(reason) => {
            eprintln!("{reason}");
            std::process::exit(2)
        }
    }
}
