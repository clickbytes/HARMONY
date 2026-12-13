//! Fixed G15.05 comparison. Conservation never substitutes for a stock reference.
#![forbid(unsafe_code)]
use super::{CliError, network, parse_network, scenario_bytes, simulate};
use serde::Deserialize;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::io::ErrorKind;
use std::path::Path;

pub const FORMAT: &str = "harmony.network-diagnostics/1";
const REFERENCE: &str = "2ec297cdea3c105da29d971b80b01bcee9b45b028e1b7478f9a9fd7a72356be6";
const UPPER: &str = "f9c6e32da739119de8961ce79a091a7e2c3caabe91024327770e541618fc9f01";
const STOCK_LIMIT: f64 = 5e-10;
const BALANCE_LIMIT: f64 = 2e-12;

#[derive(Deserialize)]
struct Table {
    cases: BTreeMap<String, Reference>,
}

#[derive(Deserialize)]
struct Reference {
    stock_mol: [[f64; 3]; 31],
}

fn normalized_hash(bytes: &[u8]) -> Result<String, CliError> {
    let text = std::str::from_utf8(bytes)
        .map_err(|_| CliError::invalid("encoding", "expected UTF-8 data"))?;
    Ok(format!("{:x}", Sha256::digest(text.replace("\r\n", "\n"))))
}

// Bind the complete input, including every coefficient, rather than its display ID.
fn load(path: &Path) -> Result<Option<Table>, CliError> {
    match path.metadata() {
        Err(err) if err.kind() == ErrorKind::NotFound => return Ok(None),
        Err(err) => return Err(err.into()),
        Ok(_) => {}
    }
    let bytes = scenario_bytes(path)?;
    if normalized_hash(&bytes)? != REFERENCE {
        return Err(CliError::invalid(
            "invalid_reference",
            "unrecognized reference digest",
        ));
    }
    serde_json::from_slice(&bytes)
        .map(Some)
        .map_err(|_| CliError::invalid("invalid_reference", "invalid stock table"))
}

fn verdict(error: f64, limit: f64) -> &'static str {
    if error <= limit { "pass" } else { "fail" }
}

fn balance(model: &network::Network, samples: &[network::Sample]) -> Value {
    let [a0, b0, c0] = model.initial;
    let mut component = 0_f64;
    let mut total = 0_f64;
    let mut inflow = 0_f64;
    for row in samples {
        let [a, b, c] = row.stock_mol;
        let [ab, bc] = row.transfer_mol;
        let feed = model.boundary_integral(f64::from(row.seconds));
        let expected = a0 + b0 + c0 + feed;
        component = component
            .max((a + ab - a0 - feed).abs())
            .max((b - ab + bc - b0).abs())
            .max((c - bc - c0).abs());
        total = total
            .max((a + b + c - expected).abs())
            .max((row.total_mol - expected).abs())
            .max(row.residual_mol.abs());
        inflow = inflow.max((row.inflow_mol - feed).abs());
    }
    let worst = component.max(total).max(inflow);
    json!({"status":verdict(worst,BALANCE_LIMIT),"limit_mol":BALANCE_LIMIT,
        "max_error_mol":worst,"component_mol":component,"total_mol":total,"inflow_mol":inflow})
}

fn accuracy(samples: &[network::Sample], reference: &Reference) -> Value {
    let mut worst = (0., 0, 0);
    for row in samples {
        let expected = reference.stock_mol[row.seconds as usize];
        for (i, (stock, target)) in row.stock_mol.iter().zip(expected).enumerate() {
            let error = (stock - target).abs();
            if error > worst.0 {
                worst = (error, row.seconds, i);
            }
        }
    }
    let (error, seconds, index) = worst;
    json!({"status":verdict(error,STOCK_LIMIT),"limit_mol":STOCK_LIMIT,
        "max_error_mol":error,"seconds":seconds,"stock":(["A","B","C"][index]),
        "observed_mol":samples[seconds as usize].stock_mol[index],
        "reference_mol":reference.stock_mol[seconds as usize][index]})
}

pub fn run(input: &Path, reference: Option<&Path>) -> Result<Value, CliError> {
    let raw = scenario_bytes(input)?;
    let model = parse_network(&raw)?;
    let digest = normalized_hash(&raw)?;
    let table = reference.map(load).transpose()?.flatten();
    let trajectory = simulate(&model, 32)?;
    let samples = &trajectory.samples;
    let stock = if let Some(expected) = table.as_ref().and_then(|t| t.cases.get(&digest)) {
        accuracy(samples, expected)
    } else {
        let reason = match (reference, &table) {
            (None, _) => "not_supplied",
            (_, None) => "file_missing",
            _ => "no_matching_input",
        };
        json!({"status":"unknown","reason":reason,"max_error_mol":null,"limit_mol":STOCK_LIMIT})
    };
    Ok(json!({
        "format":FORMAT, "id":model.id, "provenance":"synthetic", "unit":"mol",
        "input_sha256_lf":digest, "reference_sha256_lf":table.map(|_| REFERENCE),
        "steps_per_second":trajectory.steps_per_second,"evaluations":trajectory.evaluations,
        "observations":samples.len(),"balance":balance(&model,samples),"stock_accuracy":stock,
        "gap_id":(digest == UPPER).then_some("research:HARMONY/GAP-0002")
    }))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn equal_and_opposite_corruption_can_leave_total_unchanged() {
        let input = include_bytes!("../../knowledge/models/networks/pair.json");
        let model = parse_network(input).unwrap();
        let mut trajectory = simulate(&model, 32).unwrap();
        trajectory.samples[1].transfer_mol[0] += 0.001;
        let report = balance(&model, &trajectory.samples);
        assert!(report["total_mol"].as_f64().unwrap() < BALANCE_LIMIT);
        assert!(report["component_mol"].as_f64().unwrap() > BALANCE_LIMIT);
        assert_eq!(report["status"], "fail");
    }
}
