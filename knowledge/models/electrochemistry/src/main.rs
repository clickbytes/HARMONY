#![forbid(unsafe_code)]
use harmony_electrochemistry::{DRIVES, Drive, GAUGES_MV, LEVELS, REGIMES, Regime, Request};

fn integer(word: &str) -> Result<u16, &'static str> {
    let value = word
        .parse::<u16>()
        .map_err(|_| "expected unsigned integer")?;
    if value.to_string() != word {
        return Err("noncanonical integer");
    }
    Ok(value)
}

fn execute(args: &[String]) -> Result<String, &'static str> {
    match args {
        [verb] if verb == "suite" => {
            let mut rows = Vec::new();
            for regime in REGIMES {
                for left in LEVELS {
                    for right in LEVELS {
                        for drive in DRIVES {
                            if !regime.allows(drive) {
                                continue;
                            }
                            for mv in GAUGES_MV {
                                rows.push(
                                    Request::new(regime, left, right, drive, mv)
                                        .run()
                                        .map_err(|_| "invalid suite case")?,
                                );
                            }
                        }
                    }
                }
            }
            serde_json::to_string(&rows).map_err(|_| "serialization")
        }
        [regime, left, right, drive, mv] => {
            let system = match regime.as_str() {
                "positive" => Regime::Positive,
                "negative" => Regime::Negative,
                "binary" => Regime::Binary,
                _ => return Err("unknown medium"),
            };
            let condition = match drive.as_str() {
                "down" => Drive::Down,
                "zero" => Drive::Zero,
                "up" => Drive::Up,
                "stop_positive" => Drive::StopPositive,
                "stop_negative" => Drive::StopNegative,
                "open" => Drive::Open,
                _ => return Err("unknown drive"),
            };
            let request = Request::new(
                system,
                integer(left)?,
                integer(right)?,
                condition,
                integer(mv)?,
            );
            let run = request
                .run()
                .map_err(|_| "unsupported boundary or closure")?;
            serde_json::to_string(&run).map_err(|_| "serialization")
        }
        _ => Err("expected suite or MEDIUM LEFT_MMOL_M3 RIGHT_MMOL_M3 DRIVE LEFT_MV"),
    }
}

fn main() {
    match execute(&std::env::args().skip(1).collect::<Vec<_>>()) {
        Ok(result) => println!("{result}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2);
        }
    }
}
