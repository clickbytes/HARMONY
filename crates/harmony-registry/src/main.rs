use harmony_registry::{Failure, Report, resolve};
use std::{env, path::PathBuf, process::ExitCode};

fn run() -> Result<Report, Failure> {
    let mut args = env::args_os().skip(1);
    let usage =
        || "usage: harmony-resolve TARGET [--root DIRECTORY] [--require KEY=VALUE]...".to_owned();
    let target = args
        .next()
        .and_then(|s| s.into_string().ok())
        .ok_or_else(usage)?;
    let mut root = None;
    let mut constraints = vec![];
    while let Some(flag) = args.next() {
        let value = args.next().ok_or_else(usage)?;
        if flag == "--root" && root.is_none() && !value.is_empty() {
            root = Some(PathBuf::from(value));
        } else if flag == "--require" && constraints.len() < 16 {
            constraints.push(value.into_string().map_err(|_| usage())?);
        } else {
            return Err(usage().into());
        }
    }
    resolve(
        &root.unwrap_or_else(|| PathBuf::from(".")),
        &target,
        &constraints,
    )
}

fn main() -> ExitCode {
    match run() {
        Ok(report) => {
            println!(
                "{}",
                serde_json::to_string_pretty(&report).expect("serializable report")
            );
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!(
                "{}",
                serde_json::to_string(&error).expect("serializable diagnostic")
            );
            ExitCode::from(2)
        }
    }
}
