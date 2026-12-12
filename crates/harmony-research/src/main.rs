//! Offline local registry. File paths are explicit operator arguments.
#![forbid(unsafe_code)]
use harmony_research::{Evidence, MAX_LINE, append, replay_file, tutorial};
use serde_json::Value;
use std::io::Read;
use std::path::Path;

fn record(path: &Path) -> Result<String, &'static str> {
    if !path.is_file() {
        return Err("expected local record file");
    }
    let mut content = String::new();
    std::fs::File::open(path)
        .map_err(|_| "missing input")?
        .take((MAX_LINE + 3) as u64)
        .read_to_string(&mut content)
        .map_err(|_| "invalid input bytes")?;
    if content.len() > MAX_LINE + 2 {
        return Err("record too large");
    }
    Ok(content)
}

fn run() -> Result<Value, &'static str> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let command = args
        .first()
        .and_then(|v| v.to_str())
        .ok_or("missing action")?;
    let root = Path::new(args.get(1).ok_or("missing trusted checkout")?);
    match (command, args.len()) {
        ("tutorial", 2) => tutorial(
            &record(&root.join("docs/spec/feedback/gap-0001.json"))?,
            &record(&root.join("docs/spec/feedback/capabilities.json"))?,
        ),
        ("replay" | "preview", 3) => {
            let log = replay_file(Path::new(&args[2]), &Evidence::local(root)?)?;
            if command == "preview" {
                log.preview()
            } else {
                serde_json::to_value(log.summary()?).map_err(|_| "invalid summary")
            }
        }
        ("append", 4) => {
            let source = record(Path::new(&args[3]))?;
            let line = source
                .strip_suffix("\r\n")
                .or_else(|| source.strip_suffix('\n'))
                .unwrap_or(&source);
            let result = append(Path::new(&args[2]), line, &Evidence::local(root)?)?;
            serde_json::to_value(result).map_err(|_| "invalid summary")
        }
        _ => Err(
            "usage: harmony-gaps tutorial ROOT | replay ROOT LEDGER | preview ROOT LEDGER | append ROOT LEDGER EVENT",
        ),
    }
}

fn main() {
    match run() {
        Ok(value) => println!("{value}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2)
        }
    }
}
