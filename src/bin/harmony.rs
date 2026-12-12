use harmony_core::runner::{self, Error};
use harmony_core::scenario::MODEL;
use serde_json::{Value, json};
use std::io::{self, Write};
use std::path::Path;
use std::process::ExitCode;

const STATUS: &str = "harmony.status/1-draft";
const HELP: &str = "\
HARMONY | synthetic closed pair
  harmony validate SCENARIO [--json]
  harmony run SCENARIO --out NEW_DIRECTORY [--json]
  harmony verify DIRECTORY [--input ORIGINAL_SCENARIO] [--json]";

fn execute(argv: &[String]) -> Result<Value, Error> {
    let args: Vec<_> = argv
        .iter()
        .skip(1)
        .filter(|s| *s != "--json")
        .map(String::as_str)
        .collect();
    if argv.iter().skip(1).filter(|s| *s == "--json").count() > 1 {
        return Err(Error::invalid("usage", "duplicate --json"));
    }
    let path = |s: &'_ str| !s.is_empty() && !s.starts_with("--");
    let (receipt, dir, status) = match args.as_slice() {
        ["validate", input] if path(input) => {
            let case = runner::validate(Path::new(input))?;
            return Ok(json!({
                "format":STATUS,"status":"valid","id":case.id(),"model":MODEL,
                "unit":case.unit(),"rows":case.rows(),"end_s":case.end_s()
            }));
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
        _ => return Err(Error::invalid("usage", HELP)),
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
                .map_err(|_| Error::invalid("encoding", "arguments must be UTF-8"))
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
    let written = if json_mode {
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
