#![forbid(unsafe_code)]
use harmony_dimer_closure::{Closure, PILOT, RECORD};
fn main() {
    if std::env::args_os().skip(1).eq(["suite"])
        && let Ok(report) = Closure::load(RECORD, PILOT).and_then(|c| c.report())
        && let Ok(data) = serde_json::to_string(&report)
    {
        println!("{data}");
        return;
    }
    eprintln!("Expected suite and a valid pinned closure");
    std::process::exit(2)
}
