//! Select only a fixed operation and paths supplied on the command line.
#![forbid(unsafe_code)]
use harmony_budget::{Action, execute};
use std::io::Write;
use std::path::Path;
use std::process::ExitCode;

fn main() -> ExitCode {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let (path, action) = match args.as_slice() {
        [a, j] if a == "plan" => (j, Action::Plan),
        [a, j, d] if a == "run" => (j, Action::Run(Path::new(d))),
        [a, j, d] if a == "verify" => (j, Action::Verify(Path::new(d))),
        _ => {
            eprintln!(
                "usage: harmony-budget plan REQUEST | run REQUEST DIRECTORY | verify REQUEST DIRECTORY"
            );
            return ExitCode::from(2);
        }
    };
    let report = execute(Path::new(path), action);
    let mut out = std::io::stdout().lock();
    if serde_json::to_writer(&mut out, &report).is_err()
        || out.write_all(b"\n").is_err()
        || report.reason.is_some()
    {
        return ExitCode::from(2);
    }
    ExitCode::SUCCESS
}
