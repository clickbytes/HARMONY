//! Run one strict offline network calculation. Input never supplies a command or path.
#![forbid(unsafe_code)]
use harmony_solvers::{INCIDENCE, MAX_BYTES, Network};
use sha2::{Digest, Sha256};
use std::io::Read;
use std::path::Path;

fn run() -> Result<serde_json::Value, String> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let [path, resolution] = args.as_slice() else {
        return Err("usage: harmony-network SCENARIO STEPS_PER_SECOND".into());
    };
    let steps = resolution
        .to_str()
        .and_then(|v| v.parse::<u32>().ok())
        .ok_or("invalid step count")?;
    let path = Path::new(path);
    if !path.is_file() {
        return Err("expected a local scenario file".into());
    }
    let mut bytes = Vec::new();
    std::fs::File::open(path)
        .map_err(|e| e.to_string())?
        .take((MAX_BYTES + 1) as u64)
        .read_to_end(&mut bytes)
        .map_err(|e| e.to_string())?;
    let model = Network::parse(&bytes)?;
    let result = model.simulate(steps)?;
    Ok(serde_json::json!({
        "format":"harmony.network-comparison/1", "provenance":"synthetic",
        "input_sha256":format!("{:x}",Sha256::digest(&bytes)),
        "method":"classical-rk4/1","frame":"laboratory","unit":"mol",
        "internal_incidence":INCIDENCE,"trajectory":result
    }))
}
fn main() {
    match run() {
        Ok(value) => println!("{value}"),
        Err(message) => {
            eprintln!("{message}");
            std::process::exit(2)
        }
    }
}
