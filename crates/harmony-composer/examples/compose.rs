//! Read-only, bounded bridge from the locked G02.05 controls to a composition plan.
//! Usage: compose exchange|thermal|metered [trusted-checkout-root]
use harmony_composer::*;
use harmony_core::scenario::Scenario;
use harmony_knowledge::{Decoder, Origin, Quantity, Uncertainty, Unit as ThermalUnit};
use harmony_registry::{Report, resolve};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::path::Path;

// Recheck the exact bytes we parse against the selected registry sources.
fn source(root: &Path, report: &Report, path: &str) -> Result<String, String> {
    let pin = report
        .sources
        .iter()
        .find(|item| item.path == path)
        .ok_or("missing selected source")?;
    let text = std::fs::read_to_string(root.join(path))
        .map_err(|e| e.to_string())?
        .replace("\r\n", "\n");
    if format!("{:x}", Sha256::digest(text.as_bytes())) != pin.sha256_lf {
        return Err(format!("changed input {path}"));
    }
    Ok(text)
}

fn temperature(stocks: [f64; 2], context: &Value) -> Result<[f64; 2], String> {
    let assumed = |v: &Value, unit| -> Result<Quantity, String> {
        Ok(Quantity {
            value: v.as_f64().ok_or("missing thermal metadata")?,
            unit,
            origin: Origin::Assumed,
            uncertainty: Uncertainty::Unknown,
        })
    };
    let reference = assumed(&context["reference_K"], ThermalUnit::Kelvin)?;
    let mut result = [0.; 2];
    for (i, u) in stocks.into_iter().enumerate() {
        let energy = Quantity {
            value: u,
            unit: ThermalUnit::Joule,
            origin: Origin::Derived,
            uncertainty: Uncertainty::Unknown,
        };
        let c = assumed(
            &context["heat_capacity_J_per_K"][i],
            ThermalUnit::JoulePerKelvin,
        )?;
        result[i] = Decoder::Temperature
            .decode(&[energy, c, reference])
            .map_err(|e| format!("temperature {e:?}"))?
            .output
            .value;
    }
    Ok(result)
}

fn compare(report: &Report, name: &str, unit: &str, actual: f64) -> Result<(), String> {
    let expected = report
        .values
        .iter()
        .find(|v| v.name == name && v.unit == unit)
        .ok_or("missing registry value")?;
    if (expected.value - actual).abs() > 2e-12 {
        return Err(format!("registry disagreement for {name}"));
    }
    Ok(())
}

fn execute(case: &str, root: &Path) -> Result<Value, String> {
    let (target, meter) = match case {
        "exchange" => ("exchange", None),
        "thermal" => ("thermal", None),
        "metered" => ("exchange", Some(0.01)),
        _ => return Err("expected exchange, thermal or metered".into()),
    };
    let report = resolve(root, target, &[]).map_err(|e| e.error)?;
    let path = format!("docs/spec/{target}.json");
    let source_text = source(root, &report, &path)?;
    let scenario = Scenario::parse(source_text.as_bytes()).map_err(|e| e.code.to_string())?;
    if scenario.id() != target || scenario.rows() != 31 || scenario.end_s() != 30. {
        return Err("unsupported scenario".into());
    }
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
    let thermal = if target == "thermal" {
        let text = source(root, &report, "examples/thermal/context.json")?;
        Some(serde_json::from_str::<Value>(&text).map_err(|e| e.to_string())?)
    } else {
        None
    };
    let mut samples = Vec::new();
    for second in 0..scenario.rows() {
        let req = Request::laboratory(initial, f64::from(second), laws.clone());
        let plan = compile(&req).map_err(|e| format!("compile {e:?}"))?;
        let obs = plan.evolve().map_err(|e| format!("evolution {e:?}"))?;
        plan.check(&obs).map_err(|e| format!("audit {e:?}"))?;
        let stocks = obs.after.stocks;
        let kelvin = thermal
            .as_ref()
            .map(|ctx| temperature(stocks, ctx))
            .transpose()?;
        if meter.is_none() {
            let scalar = scenario.sample(second).ok_or("scalar refused")?;
            if scalar.seconds != obs.interval.duration_s
                || stocks
                    .iter()
                    .zip(scalar.stocks)
                    .any(|(x, y)| (x - y).abs() > 2e-12)
            {
                return Err("scalar disagreement".into());
            }
            if second + 1 == scenario.rows() {
                for (side, name) in ["a", "b"].into_iter().enumerate() {
                    compare(&report, name, initial.unit.symbol(), stocks[side])?;
                    if let Some(values) = kelvin {
                        compare(&report, &format!("temperature_{name}"), "K", values[side])?;
                    }
                }
            }
        }
        let ledger: Vec<_> = obs
            .postings
            .iter()
            .map(|p| json!({"law":p.flux.id(),"changes":p.changes}))
            .collect();
        samples.push(json!({
            "seconds":second, "stocks":stocks, "total":obs.after.total(),
            "postings":ledger, "residual":obs.residual, "kelvin":kelvin
        }));
    }
    Ok(json!({
        "format":"harmony.composition-check/1","case":case,"provenance":"synthetic",
        "registry_input":target,"registry_lock_sha256_lf":report.lock_sha256_lf,
        "sources":report.sources,"registry_endpoint_comparison":meter.is_none(),
        "frame":"laboratory","unit":initial.unit.symbol(),"initial":initial.stocks,
        "rates_per_s":[forward_per_s,reverse_per_s],"prescribed_mol_per_s":meter,
        "samples":samples
    }))
}

fn main() {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let root = args.get(1).map(Path::new).unwrap_or_else(|| Path::new("."));
    let result = match args.first().and_then(|x| x.to_str()) {
        Some(case) if args.len() <= 2 => execute(case, root),
        _ => Err("usage: compose exchange|thermal|metered [checkout-root]".into()),
    };
    match result {
        Ok(value) => println!("{value}"),
        Err(message) => {
            eprintln!("{message}");
            std::process::exit(2)
        }
    }
}
