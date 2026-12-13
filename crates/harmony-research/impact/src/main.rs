#![forbid(unsafe_code)]
use harmony_impact::{MAX_NOTICE, Snapshot};
use std::io::Read;
use std::path::Path;
use std::process::ExitCode;

fn run() -> Result<ExitCode, &'static str> {
    let mut args = std::env::args_os().skip(1);
    let command = args.next();
    if args.next().is_some() {
        return Err("expected one operation");
    }
    let mut data = Vec::new();
    let notice = match command.as_deref().and_then(|s| s.to_str()) {
        Some("check") => None,
        Some("preview") => {
            std::io::stdin()
                .take(MAX_NOTICE as u64 + 1)
                .read_to_end(&mut data)
                .map_err(|_| "unreadable notice")?;
            Some(data.as_slice())
        }
        _ => return Err("use check or preview from the repository root"),
    };
    let report = Snapshot::scan(Path::new("."))?.plan(notice)?;
    let result = serde_json::to_string(&report).map_err(|_| "invalid plan")?;
    println!("{result}");
    Ok(if report.changes.is_empty() {
        ExitCode::SUCCESS
    } else {
        ExitCode::from(3)
    })
}
fn main() -> ExitCode {
    run().unwrap_or_else(|message| {
        eprintln!("Declined: {message}");
        ExitCode::from(2)
    })
}
