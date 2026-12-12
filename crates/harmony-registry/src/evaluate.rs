//! Fixed consumers of a resolved plan. No command, formula or dynamic entry
//! point from a request, lock, input file or prior run is interpreted.
use crate::Plan;
use harmony_core::scenario::Scenario;
use harmony_knowledge::{Decoder, Origin, Quantity, Uncertainty, Unit};
use harmony_reference::{hydrogen_j, j_to_ev, reduced_mass_kg};
use serde::Serialize;
use serde_json::Value as Json;
use std::collections::BTreeMap;

#[derive(Debug, Serialize)]
pub struct Value {
    pub name: String,
    pub value: f64,
    pub unit: String,
    pub producer: String,
    /// Names of prior values, fact:KEY, or pinned file paths with JSON pointers.
    pub inputs: Vec<String>,
}

type Files = BTreeMap<String, String>;

struct Trace<'a> {
    plan: &'a Plan,
    files: &'a Files,
    values: Vec<Value>,
}

impl Trace<'_> {
    fn json(&self, file: &str) -> Result<Json, String> {
        let data = self
            .files
            .get(file)
            .ok_or_else(|| format!("unresolved source {file}"))?;
        serde_json::from_str(data).map_err(|e| format!("invalid {file}: {e}"))
    }

    fn push(
        &mut self,
        capability: &str,
        name: &str,
        value: f64,
        unit: &str,
        inputs: &[&str],
    ) -> Result<(), String> {
        let producer = self
            .plan
            .steps
            .iter()
            .find(|step| step.capabilities.iter().any(|c| c == capability))
            .ok_or_else(|| format!("unresolved producer {capability}"))?;
        if !value.is_finite() || self.values.iter().any(|item| item.name == name) {
            return Err(format!("invalid output {name}"));
        }
        self.values.push(Value {
            name: name.into(),
            value,
            unit: unit.into(),
            producer: producer.id.clone(),
            inputs: inputs.iter().map(|s| s.to_string()).collect(),
        });
        Ok(())
    }

    fn pair(&mut self, case: &str) -> Result<(), String> {
        let path = format!("docs/spec/{case}.json");
        let text = self
            .files
            .get(&path)
            .ok_or_else(|| format!("unresolved source {path}"))?;
        let scenario = Scenario::parse(text.as_bytes()).map_err(|e| e.code.to_string())?;
        let unit = scenario.unit().symbol();
        if scenario.id() != case || unit != self.plan.facts["unit"] || scenario.end_s() != 30. {
            return Err("scenario conflicts with plan".into());
        }
        let stocks = scenario
            .sample(scenario.rows() - 1)
            .ok_or("unsupported endpoint")?
            .stocks;
        for (i, key) in ["a", "b"].iter().enumerate() {
            self.push(
                "pair-solver",
                key,
                stocks[i],
                unit,
                &[
                    &format!("{path}#/initial/a"),
                    &format!("{path}#/initial/b"),
                    &format!("{path}#/rates_per_s/a_to_b"),
                    &format!("{path}#/rates_per_s/b_to_a"),
                    &format!("{path}#/sampling/period_s"),
                    &format!("{path}#/sampling/intervals"),
                ],
            )?;
        }
        if case == "thermal" {
            let context = "examples/thermal/context.json";
            let data = self.json(context)?;
            let q = |x: &Json, unit| -> Result<Quantity, String> {
                Ok(Quantity {
                    value: x.as_f64().ok_or("missing thermal input")?,
                    unit,
                    origin: Origin::Assumed,
                    uncertainty: Uncertainty::Unknown,
                })
            };
            let g = q(&data["conductance_W_per_K"], Unit::WattPerKelvin)?;
            let reference = q(&data["reference_K"], Unit::Kelvin)?;
            for (i, key) in ["a", "b"].iter().enumerate() {
                let capacity = q(&data["heat_capacity_J_per_K"][i], Unit::JoulePerKelvin)?;
                let pointer = format!("{context}#/heat_capacity_J_per_K/{i}");
                let rate = Decoder::ExchangeRate
                    .decode(&[g, capacity])
                    .map_err(|e| format!("thermal-rate: {e:?}"))?
                    .output
                    .value;
                if (rate - scenario.rates_per_s()[i]).abs() > 1e-15 {
                    return Err("thermal rate mismatch".into());
                }
                self.push(
                    "rate",
                    &format!("rate_{key}"),
                    rate,
                    "s^-1",
                    &[&format!("{context}#/conductance_W_per_K"), &pointer],
                )?;
                let energy = Quantity {
                    value: stocks[i],
                    unit: Unit::Joule,
                    origin: Origin::Derived,
                    uncertainty: Uncertainty::Unknown,
                };
                let temp = Decoder::Temperature
                    .decode(&[energy, capacity, reference])
                    .map_err(|e| format!("temperature: {e:?}"))?
                    .output
                    .value;
                self.push(
                    "temperature",
                    &format!("temperature_{key}"),
                    temp,
                    "K",
                    &[key, &pointer, &format!("{context}#/reference_K")],
                )?;
            }
        }
        Ok(())
    }

    fn constant(&mut self, symbol: &str, unit: &str, edition: &str) -> Result<f64, String> {
        let (file, capability) = match edition {
            "SI-2019" => ("knowledge/constants/si.json", "definitions"),
            "CODATA-2022" => ("knowledge/constants/codata.json", "adjusted"),
            _ => return Err("unknown edition".into()),
        };
        let document = self.json(file)?;
        if document["edition"] != edition {
            return Err("wrong edition".into());
        }
        let (i, row) = document["values"]
            .as_array()
            .ok_or("missing constants")?
            .iter()
            .enumerate()
            .find(|(_, r)| r["id"] == symbol && r["unit"] == unit)
            .ok_or_else(|| format!("unresolved {symbol} in {unit}"))?;
        let x = decimal(&row["value"])?;
        self.push(
            capability,
            symbol,
            x,
            unit,
            &[&format!("{file}#/values/{i}/value")],
        )?;
        Ok(x)
    }

    fn hydrogen(&mut self) -> Result<(), String> {
        let electron = self.constant("m_e", "kg", "CODATA-2022")?;
        let alpha = self.constant("alpha", "1", "CODATA-2022")?;
        let c = self.constant("c", "m s^-1", "SI-2019")?;
        let charge = self.constant("e", "C", "SI-2019")?;
        // The extra proton mass is an explicit input outside the registry.
        // Never read a precomputed level or the published comparison as input.
        let file = "research/evidence/G02.04/central-values.json";
        let proton = decimal(&self.json(file)?["inputs"][1])?;
        self.push(
            "proton",
            "m_p",
            proton,
            "kg",
            &[&format!("{file}#/inputs/1")],
        )?;
        let mu = reduced_mass_kg(electron, proton).map_err(|e| format!("reduced mass: {e:?}"))?;
        self.push("mass", "mu", mu, "kg", &["m_e", "m_p"])?;
        let n = self.plan.facts["n"].parse().map_err(|_| "invalid level")?;
        let level = hydrogen_j(mu, c, alpha, n).map_err(|e| format!("energy: {e:?}"))?;
        self.push(
            "bound-energy",
            "level",
            level,
            "J",
            &["mu", "c", "alpha", "fact:n"],
        )?;
        let ev = j_to_ev(level, charge).map_err(|e| format!("conversion: {e:?}"))?;
        self.push("conversion", "level_ev", ev, "eV", &["level", "e"])?;
        self.push("hydrogen", "ionization", -ev, "eV", &["level_ev"])
    }
}

fn decimal(value: &Json) -> Result<f64, String> {
    value
        .as_str()
        .ok_or("missing decimal")?
        .parse()
        .map_err(|_| "invalid decimal".into())
}

pub(crate) fn run(target: &str, plan: &Plan, files: &Files) -> Result<Vec<Value>, String> {
    let mut trace = Trace {
        plan,
        files,
        values: vec![],
    };
    match target {
        "exchange" | "thermal" => trace.pair(target)?,
        "hydrogen" => trace.hydrogen()?,
        _ => return Err(format!("no trusted consumer for {target}")),
    }
    Ok(trace.values)
}
