//! Project the two G08.01 controls into separate observer views.
#![forbid(unsafe_code)]
use super::{CliError, MAX_INPUT_BYTES};
use serde::Deserialize;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::io::Read;

pub const FORMAT: &str = "harmony.history/1";
const REPORT: &str = "f13d0717e7f5e7f336f2c955f7af3bb9c5af845132fd6d545abf61c146c09c96";
const TIMES: [u32; 6] = [0, 10, 15, 20, 30, 60];
const POOL_LIMIT: f64 = 2e-31;
const RESIDUE_LIMIT: f64 = 1e-6;

// Deliberately skip transfers, cell arrays and other fields outside these views.
#[derive(Deserialize)]
struct Report {
    closed_barrier: [Barrier; 2],
    open_chamber: [Chamber; 5],
}
#[derive(Deserialize)]
struct Barrier {
    readings: [Reading; 6],
}
#[derive(Deserialize)]
struct Reading {
    pooled_mol: f64,
    left_mol: f64,
}
#[derive(Deserialize)]
struct Chamber {
    cells: u32,
    steps_per_s: u32,
    entering_label: Label,
}
#[derive(Deserialize)]
struct Label {
    samples: [Amount; 6],
}
#[derive(Deserialize)]
struct Amount {
    stock_amol: f64,
    outlet_amol: f64,
}

fn invalid() -> CliError {
    CliError::invalid(
        "history_input",
        "expected the reviewed harmony-compartment report on stdin",
    )
}

fn read_record(input: impl Read) -> Result<Report, CliError> {
    let mut bytes = Vec::new();
    input
        .take(MAX_INPUT_BYTES as u64 + 1)
        .read_to_end(&mut bytes)?;
    if bytes.len() > MAX_INPUT_BYTES {
        return Err(invalid());
    }
    // Permit a Windows pipe to translate the final LF. No other rewrites.
    if bytes.ends_with(b"\r\n") {
        bytes.remove(bytes.len() - 2);
    }
    if format!("{:x}", Sha256::digest(&bytes)) != REPORT {
        return Err(invalid());
    }
    serde_json::from_slice(&bytes).map_err(|_| invalid())
}

fn observe(data: &Report, mode: &str, index: usize) -> Result<Value, CliError> {
    let seconds = TIMES[index];
    let [a, b] = &data.closed_barrier;
    let (a, b) = (&a.readings[index], &b.readings[index]);
    match mode {
        "pooled" => {
            // Return one common value. Sub-criterion differences could leak
            // the preparation through the low bits of an individual total.
            if [a.pooled_mol, b.pooled_mol]
                .iter()
                .any(|v| (v - 1e-18).abs() > POOL_LIMIT)
                || (a.pooled_mol - b.pooled_mol).abs() > POOL_LIMIT
            {
                return Err(invalid());
            }
            Ok(json!({"seconds":seconds,"common_mol":1e-18,"status":"unidentifiable"}))
        }
        "resolved" => {
            let gap = (a.left_mol - b.left_mol).abs();
            Ok(json!({"seconds":seconds,"left_mol":[a.left_mol,b.left_mol],
                "difference_mol":gap,"status":if gap > POOL_LIMIT {"distinct"} else {"unidentifiable"}}))
        }
        "carry-over" => {
            let cases: Vec<_> = data
                .open_chamber
                .iter()
                .map(|c| {
                    let obs = &c.entering_label.samples[index];
                    let status = if seconds <= 10 {
                        "not_after_switch"
                    } else if obs.stock_amol > RESIDUE_LIMIT {
                        "detected"
                    } else {
                        "below_limit"
                    };
                    json!({"cells":c.cells,"steps_per_s":c.steps_per_s,"stock_amol":obs.stock_amol,
                       "outlet_amol":obs.outlet_amol,"status":status})
                })
                .collect();
            Ok(json!({"seconds":seconds,"cases":cases}))
        }
        _ => Err(invalid()),
    }
}

pub fn run(args: &[&str], input: impl Read) -> Result<Value, CliError> {
    let usage = || {
        CliError::invalid(
            "history_options",
            "choose pooled, resolved or carry-over, optionally --at 0|10|15|20|30|60",
        )
    };
    let (mode, at) = match args {
        [mode] => (*mode, None),
        [mode, "--at", seconds] => (
            *mode,
            Some(
                TIMES
                    .iter()
                    .position(|t| t.to_string() == *seconds)
                    .ok_or_else(usage)?,
            ),
        ),
        _ => return Err(usage()),
    };
    let (boundary, unit, limit) = match mode {
        "pooled" | "resolved" => ("closed_barrier", "mol", POOL_LIMIT),
        "carry-over" => ("open_chamber", "amol", RESIDUE_LIMIT),
        _ => return Err(usage()),
    };
    let data = read_record(input)?;
    let observations = (0..TIMES.len())
        .filter(|&i| at.is_none_or(|t| i == t))
        .map(|i| observe(&data, mode, i))
        .collect::<Result<Vec<_>, _>>()?;
    Ok(
        json!({"format":FORMAT,"view":mode,"unit":unit,"limit":limit,
        "boundary":boundary,"validity":"reference_only","provenance":"synthetic",
        "calibration":"none","observations":observations}),
    )
}
