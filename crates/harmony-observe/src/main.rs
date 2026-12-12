//! Trusted batch producer. Only successful stdout is intended for a controller.
#![forbid(unsafe_code)]
use harmony_observe::{LAST_DECISION_S, Policy, observe};
use harmony_solvers::{MAX_BYTES, Network};
use std::io::Read;

fn run() -> Option<String> {
    let mut args = std::env::args_os().skip(1);
    let policy = match args.next()?.to_str()? {
        "total" => Policy::Total,
        "with-a" => Policy::WithA,
        _ => return None,
    };
    let clock = args.next()?;
    let token = clock.to_str()?;
    let decision_s: u32 = token.parse().ok()?;
    if decision_s > LAST_DECISION_S || decision_s.to_string() != token || args.next().is_some() {
        return None;
    }
    let mut bytes = Vec::new();
    std::io::stdin()
        .lock()
        .take((MAX_BYTES + 1) as u64)
        .read_to_end(&mut bytes)
        .ok()?;
    let network = Network::parse(&bytes).ok()?;
    let raw = network.simulate(32).ok()?;
    let history = observe(&network, &raw.samples, policy, decision_s).ok()?;
    serde_json::to_string(&history).ok()
}

fn main() {
    match run() {
        Some(message) => println!("{message}"),
        None => {
            eprintln!("observation unavailable");
            std::process::exit(2)
        }
    }
}
