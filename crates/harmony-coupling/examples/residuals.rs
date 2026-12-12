//! Emit every implicit commit, including the endpoints needed for an external residual check.
use harmony_coupling::{Case, FREQUENCIES, LOCAL_COUNTS, Plan, Scheme};
use serde_json::json;
use std::io::{BufWriter, Write};

fn main() {
    let mut out = BufWriter::new(std::io::stdout().lock());
    for case in [Case::Pair, Case::Switch, Case::Ramp, Case::Stiff] {
        for windows_per_second in FREQUENCIES {
            for local in LOCAL_COUNTS {
                if case == Case::Stiff && (local != [2, 4] || windows_per_second != 128) {
                    continue;
                }
                let plan = Plan {
                    case,
                    scheme: Scheme::Implicit,
                    windows_per_second,
                    local,
                };
                let mut sim = plan.start().unwrap();
                writeln!(out, "{}", json!(plan)).unwrap();
                while let Some(step) = sim.advance().unwrap() {
                    let [a, b, _] = step.frame.stocks_mol;
                    writeln!(
                        out,
                        "{}",
                        json!([
                            step.frame.tick,
                            a,
                            b,
                            step.signed_transfer_mol,
                            step.residual_mol.unwrap()
                        ])
                    )
                    .unwrap();
                }
            }
        }
    }
}
