//! Offline experiment. Only case identities and a resolution level cross the CLI.
#![forbid(unsafe_code)]

mod cases;
mod engine;

use std::io::{self, Write};

fn execute() -> engine::Result<Vec<u8>> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let [id, level] = args.as_slice() else {
        return Err("supply one case id and one resolution level");
    };
    let id = id.to_str().ok_or("invalid case id")?;
    let level = match level.to_str() {
        Some("0") => 0,
        Some("1") => 1,
        Some("2") => 2,
        _ => return Err("unknown resolution level"),
    };
    let model = cases::load(id, level)?;
    let trace = engine::run(model)?;
    let result = serde_json::json!({
        "format": "harmony.h1/1", "id": id, "level": level, "trace": trace,
        "provenance": "synthetic", "clock_unit": "s", "frame": "laboratory"
    });
    let mut bytes = serde_json::to_vec(&result).map_err(|_| "serialization failed")?;
    bytes.push(b'\n');
    if bytes.len() > 1_048_576 {
        return Err("output budget exceeded");
    }
    Ok(bytes)
}

fn main() {
    match execute().and_then(|b| io::stdout().write_all(&b).map_err(|_| "output failed")) {
        Ok(()) => (),
        Err(reason) => {
            eprintln!("{reason}");
            std::process::exit(2);
        }
    }
}
