//! Explicit ordinary files only. No path is taken from a scenario.
#![forbid(unsafe_code)]
use harmony_runtime::{INPUT_LIMIT, OUTPUT_LIMIT, replay, run};
use std::io::{Read, Write};
use std::path::Path;

fn read(path: &Path, limit: usize) -> Result<Vec<u8>, &'static str> {
    if !path.is_file() {
        return Err("ordinary file required");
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

fn execute() -> Result<Vec<u8>, &'static str> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    match args.as_slice() {
        [command, path] if command == "run" => run(&read(Path::new(path), INPUT_LIMIT)?),
        [command, path, trace] if command == "replay" => {
            replay(
                &read(Path::new(path), INPUT_LIMIT)?,
                &read(Path::new(trace), OUTPUT_LIMIT)?,
            )?;
            Ok(b"{\"matching_replay\":true}\n".to_vec())
        }
        _ => Err("usage: harmony-events run INPUT | replay INPUT TRACE"),
    }
}

fn main() {
    match execute() {
        Ok(bytes) => {
            if std::io::stdout().lock().write_all(&bytes).is_err() {
                std::process::exit(2)
            }
        }
        Err(message) => {
            eprintln!("{message}");
            std::process::exit(2)
        }
    }
}
