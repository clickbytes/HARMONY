//! Fixed synthetic pair controls. Only paths in the reviewed lock may supply data.
#![forbid(unsafe_code)]

// Keep the reviewed implementation and typed planner shared with the separate
// Cargo packages. Those packages already depend on the root library.
#[path = "../../crates/harmony-composer/src/lib.rs"]
pub mod composer;
#[path = "../../crates/harmony-knowledge/src/lib.rs"]
pub mod knowledge;
#[path = "../../crates/harmony-registry/src/plan.rs"]
mod registry;

use composer::{Binding, Evolution, Invariant, Parameters, Request, State};
use harmony_core::scenario::Scenario;
use knowledge::{Decoder, Origin, Quantity, Uncertainty, Unit};
use serde::Deserialize;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};
use std::io::Read;
use std::path::Path;

pub const FORMAT: &str = "harmony.composition/1";
const LOCK: &str = "73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374";
const CONTEXT: &str = "examples/thermal/context.json";
const MAX_BYTES: u64 = 1 << 20;

fn pinned(root: &Path, name: &str, digest: &str) -> Result<String, String> {
    let path = root.join(name);
    if path.canonicalize().as_ref().ok() != Some(&path) || !path.is_file() {
        return Err(format!("missing or indirect input {name}"));
    }
    let mut text = String::new();
    std::fs::File::open(path)
        .and_then(|f| f.take(MAX_BYTES + 1).read_to_string(&mut text))
        .map_err(|_| format!("unreadable input {name}"))?;
    if text.len() as u64 > MAX_BYTES {
        return Err(format!("oversized input {name}"));
    }
    let text = text.replace("\r\n", "\n");
    if format!("{:x}", Sha256::digest(&text)) != digest {
        return Err(format!("changed input {name}"));
    }
    Ok(text)
}

#[derive(Deserialize)]
struct Thermal {
    #[serde(rename = "reference_K")]
    reference: f64,
    #[serde(rename = "heat_capacity_J_per_K")]
    capacity: [f64; 2],
}

impl Thermal {
    fn decode(&self, stocks: [f64; 2]) -> Result<[f64; 2], String> {
        let q = |value, unit, origin| Quantity {
            value,
            unit,
            origin,
            uncertainty: Uncertainty::Unknown,
        };
        let mut temperatures = [0.; 2];
        for (i, energy) in stocks.into_iter().enumerate() {
            temperatures[i] = Decoder::Temperature
                .decode(&[
                    q(energy, Unit::Joule, Origin::Derived),
                    q(self.capacity[i], Unit::JoulePerKelvin, Origin::Assumed),
                    q(self.reference, Unit::Kelvin, Origin::Assumed),
                ])
                .map_err(|e| format!("temperature {e:?}"))?
                .output
                .value;
        }
        Ok(temperatures)
    }
}

/// Each observation is cumulative from time zero. Earlier rows never feed
/// later rows and the meter is an internal flux, never a boundary input.
pub fn run(case: &str, root: &Path) -> Result<Value, String> {
    let (target, meter) = match case {
        "exchange" => ("exchange", None),
        "thermal" => ("thermal", None),
        "metered" => ("exchange", Some(0.01)),
        _ => return Err("expected exchange, thermal or metered".into()),
    };
    let root = root.canonicalize().map_err(|_| "missing checkout root")?;
    let text = pinned(&root, "registry/models.lock.json", LOCK)?;
    let lock: registry::Lock = serde_json::from_str(&text).map_err(|e| e.to_string())?;
    let plan = lock.plan(target, &[]).map_err(|e| e.error)?;
    let needed: BTreeSet<_> = plan.steps.iter().flat_map(|s| &s.files).collect();
    let mut files = BTreeMap::new();
    let mut sources = Vec::new();
    for source in lock.sources.iter().filter(|s| needed.contains(&s.path)) {
        let text = pinned(&root, &source.path, &source.sha256_lf)?;
        files.insert(source.path.as_str(), text);
        sources.push(source);
    }
    if files.len() != needed.len() {
        return Err("missing selected source".into());
    }
    let name = format!("docs/spec/{target}.json");
    let input = files.get(name.as_str()).ok_or("missing scenario")?;
    let scenario = Scenario::parse(input.as_bytes()).map_err(|e| e.to_string())?;
    if scenario.id() != target
        || scenario.unit().symbol() != plan.facts["unit"]
        || scenario.rows() != 31
        || scenario.end_s() != 30.
    {
        return Err("scenario conflicts with plan".into());
    }
    let thermal = if target == "thermal" {
        let context = files.get(CONTEXT).ok_or("missing thermal context")?;
        Some(serde_json::from_str::<Thermal>(context).map_err(|e| e.to_string())?)
    } else {
        None
    };
    let initial = State {
        unit: scenario.unit(),
        stocks: scenario.initial(),
    };
    let [forward_per_s, reverse_per_s] = scenario.rates_per_s();
    let mut laws = vec![Binding::new(Parameters::Exchange {
        forward_per_s,
        reverse_per_s,
    })];
    if let Some(mol_per_s) = meter {
        laws.push(Binding::new(Parameters::Meter { mol_per_s }));
    }

    let mut samples = Vec::new();
    for seconds in 0..scenario.rows() {
        let request = Request::laboratory(initial, f64::from(seconds), laws.clone());
        let compiled = composer::compile(&request).map_err(|e| format!("compile {e:?}"))?;
        let obs = compiled.evolve().map_err(|e| format!("evolution {e:?}"))?;
        compiled.check(&obs).map_err(|e| format!("ledger {e:?}"))?;
        let stocks = obs.after.stocks;
        if meter.is_none() {
            let scalar = scenario.sample(seconds).ok_or("scalar refused")?;
            if scalar.seconds != obs.interval.duration_s
                || stocks
                    .iter()
                    .zip(scalar.stocks)
                    .any(|(x, y)| (x - y).abs() > composer::BALANCE_LIMIT)
            {
                return Err("scalar disagreement".into());
            }
        }
        let kelvin = thermal.as_ref().map(|t| t.decode(stocks)).transpose()?;
        let postings: Vec<_> = obs
            .postings
            .iter()
            .map(|p| json!({"law":p.flux.id(),"changes":p.changes}))
            .collect();
        samples.push(
            json!({"seconds":seconds,"stocks":stocks,"total":obs.after.total(),
            "postings":postings,"residual":obs.residual,"kelvin":kelvin}),
        );
    }
    Ok(json!({
        "format":FORMAT,"case":case,"provenance":"synthetic","frame":"laboratory",
        "registry_input":target,"registry_lock_sha256_lf":LOCK,"sources":sources,
        "registry_endpoint_comparison":false,"scalar_comparison":meter.is_none(),
        "unit":initial.unit.symbol(),"initial":initial.stocks,"rates_per_s":scenario.rates_per_s(),
        "prescribed_mol_per_s":meter,"samples":samples
    }))
}
