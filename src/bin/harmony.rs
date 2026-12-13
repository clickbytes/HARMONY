// The interactions crate depends on this package's library. Compile the same
// sources in the binary only, without introducing a circular Cargo dependency.
extern crate self as harmony_interactions;
#[path = "../../crates/harmony-core/src/lib.rs"]
pub mod interactions;
pub use interactions::*;
#[path = "../runner/composition.rs"]
pub mod composition;
#[path = "../runner/diagnostics.rs"]
mod diagnostics;
#[path = "../runner/history.rs"]
mod history;
#[path = "../runner/lineage.rs"]
mod lineage;
#[path = "../../crates/harmony-solvers/src/lib.rs"]
mod network;

use harmony_core::runner::{self, Error as CliError};
use harmony_core::scenario::{MAX_INPUT_BYTES, MODEL, Scenario};
use serde::Deserialize;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::fs::File;
use std::io::{self, Read, Write};
use std::path::Path;
use std::process::ExitCode;

const STATUS: &str = "harmony.status/1-draft";
const COMPARISON: &str = "harmony.network-comparison/1";
const HELP: &str = "\
HARMONY | synthetic exchange, network and compartment observations
  harmony history pooled|resolved|carry-over [--at SECONDS] [--json]
    Pipe the unmodified harmony-compartment report to standard input.
  harmony diagnose NETWORK [--reference FILE] [--json]
  harmony trace hartree|diffusion|alpha-pair|alpha-copy [--without ID] [--root CHECKOUT] [--json]
  harmony compose exchange|metered|thermal [--root CHECKOUT] [--json]
  harmony validate SCENARIO [--json]
  harmony run SCENARIO --out NEW_DIRECTORY [--json]
  harmony verify DIRECTORY [--input ORIGINAL_SCENARIO] [--json]
  harmony run NETWORK --steps-per-second N [--json]
    Network JSON goes to stdout. N must be 1, 2, 4, 8, 16 or 32.";

#[derive(Deserialize)]
struct Header {
    format: String,
}

fn scenario_bytes(input: &Path) -> Result<Vec<u8>, CliError> {
    const _: () = assert!(MAX_INPUT_BYTES == network::MAX_BYTES);
    if !input.metadata()?.is_file() {
        return Err(CliError::invalid(
            "input_type",
            "expected a local scenario file",
        ));
    }
    let mut bytes = Vec::new();
    File::open(input)?
        .take(MAX_INPUT_BYTES as u64 + 1)
        .read_to_end(&mut bytes)?;
    if bytes.len() > MAX_INPUT_BYTES {
        return Err(CliError::invalid("input_limit", "scenario exceeds 64 KiB"));
    }
    Ok(bytes)
}

fn parse_network(bytes: &[u8]) -> Result<network::Network, CliError> {
    network::Network::parse(bytes).map_err(|msg| CliError::invalid("invalid_network", msg))
}

fn validate(input: &Path) -> Result<Value, CliError> {
    let bytes = scenario_bytes(input)?;
    // Route by format only. Always give the strict parser the original tokens
    // so duplicate keys and very small nonzero coefficients stay detectable.
    if let Ok(header) = serde_json::from_slice::<Header>(&bytes)
        && header.format == "harmony.network/1"
    {
        let case = parse_network(&bytes)?;
        return Ok(json!({
            "format":"harmony.network-validation/1","status":"valid","id":case.id,
            "model":network::MODEL,"unit":"mol","rows":31,"end_s":30
        }));
    }
    let case = Scenario::parse(&bytes)?;
    Ok(json!({
        "format":STATUS,"status":"valid","id":case.id(),"model":MODEL,
        "unit":case.unit(),"rows":case.rows(),"end_s":case.end_s()
    }))
}

fn simulate(model: &network::Network, steps: u32) -> Result<network::Trajectory, CliError> {
    model.simulate(steps).map_err(|message| CliError {
        code: "network_simulation",
        message: message.into(),
        field: None,
        exit: 4,
    })
}

fn run_network(input: &Path, resolution: &str) -> Result<Value, CliError> {
    let steps = resolution
        .parse::<u32>()
        .ok()
        .filter(|n| network::RESOLUTIONS.contains(n) && n.to_string() == resolution)
        .ok_or_else(|| CliError::invalid("resolution", "expected 1, 2, 4, 8, 16 or 32 steps/s"))?;
    let bytes = scenario_bytes(input)?;
    let trajectory = simulate(&parse_network(&bytes)?, steps)?;
    Ok(json!({
        "format":COMPARISON,"provenance":"synthetic","unit":"mol","frame":"laboratory",
        "method":"classical-rk4/1","input_sha256":format!("{:x}", Sha256::digest(&bytes)),
        "internal_incidence":network::INCIDENCE,"trajectory":trajectory
    }))
}

fn execute(argv: &[String]) -> Result<Value, CliError> {
    let args: Vec<_> = argv
        .iter()
        .skip(1)
        .filter(|s| *s != "--json")
        .map(String::as_str)
        .collect();
    if argv.iter().skip(1).filter(|s| *s == "--json").count() > 1 {
        return Err(CliError::invalid("usage", "duplicate --json"));
    }
    let path = |s: &'_ str| !s.is_empty() && !s.starts_with("--");
    let compose = |case: &str, root: &str| {
        composition::run(case, Path::new(root))
            .map_err(|msg| CliError::invalid("invalid_composition", msg))
    };
    let (receipt, dir, status) = match args.as_slice() {
        ["history", options @ ..] => return history::run(options, io::stdin().lock()),
        ["diagnose", input] if path(input) => return diagnostics::run(Path::new(input), None),
        ["diagnose", input, "--reference", reference] if path(input) && path(reference) => {
            return diagnostics::run(Path::new(input), Some(Path::new(reference)));
        }
        ["trace", case, options @ ..] => {
            return lineage::trace(case, options)
                .map_err(|msg| CliError::invalid("invalid_lineage", msg));
        }
        ["compose", case] => return compose(case, "."),
        ["compose", case, "--root", root] if path(root) => return compose(case, root),
        ["validate", input] if path(input) => return validate(Path::new(input)),
        ["run", input, "--steps-per-second", steps] if path(input) => {
            return run_network(Path::new(input), steps);
        }
        ["run", input, "--out", out] if path(input) && path(out) => (
            runner::run(Path::new(input), Path::new(out), argv.to_vec())?,
            *out,
            "completed",
        ),
        ["verify", dir] if path(dir) => (runner::verify(Path::new(dir), None)?, *dir, "verified"),
        ["verify", dir, "--input", input] if path(dir) && path(input) => (
            runner::verify(Path::new(dir), Some(Path::new(input)))?,
            *dir,
            "verified",
        ),
        _ => return Err(CliError::invalid("usage", HELP)),
    };
    Ok(json!({
        "format":STATUS,"status":status,"run_id":receipt.run_id,
        "manifest":Path::new(dir).join("run.json"),"rows":receipt.rows,"unit":receipt.unit
    }))
}

fn main() -> ExitCode {
    let json_mode = std::env::args_os().skip(1).any(|s| s == "--json");
    let args = std::env::args_os()
        .map(|s| {
            s.into_string()
                .map_err(|_| CliError::invalid("encoding", "arguments must be UTF-8"))
        })
        .collect::<Result<Vec<_>, _>>();
    if let Ok(args) = &args
        && args.len() == 2
        && matches!(args[1].as_str(), "--help" | "-h")
    {
        println!("{HELP}");
        return ExitCode::SUCCESS;
    }
    let result = args.and_then(|args| execute(&args));
    let (value, exit) = match result {
        Ok(value) => (value, 0),
        Err(error) => {
            eprintln!("{error}");
            let mut value = json!({
                "format":STATUS,"status":error.status(),
                "error_code":error.code,"message":error.message
            });
            if let Some(field) = error.field {
                value["field"] = field.into();
            }
            (value, error.exit)
        }
    };
    let mut out = io::stdout().lock();
    let written = if json_mode
        || value["format"] == COMPARISON
        || value["format"] == composition::FORMAT
        || value["format"] == lineage::FORMAT
        || value["format"] == diagnostics::FORMAT
        || value["format"] == history::FORMAT
    {
        writeln!(out, "{value}")
    } else if exit == 0 {
        let target = value["manifest"]
            .as_str()
            .or(value["id"].as_str())
            .unwrap_or_default();
        writeln!(
            out,
            "{} {} · {} samples ({})",
            value["status"].as_str().unwrap(),
            target,
            value["rows"],
            value["unit"].as_str().unwrap()
        )
    } else {
        Ok(())
    };
    ExitCode::from(if written.is_err() { 3 } else { exit })
}
