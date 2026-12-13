use harmony_gravity::{STEPS, simulate};
use std::io::Write;
fn main() {
    if std::env::args_os().skip(1).ne(["--grid"]) {
        eprintln!("expected --grid");
        std::process::exit(2);
    }
    let mut runs = Vec::with_capacity(40);
    for case in 0..8 {
        for steps in STEPS {
            match simulate(case, steps) {
                Ok(row) => runs.push(row),
                Err(err) => {
                    eprintln!("declined {case} {steps} {err:?}");
                    std::process::exit(3);
                }
            }
        }
    }
    let out = std::io::stdout();
    let mut stream = std::io::BufWriter::new(out.lock());
    serde_json::to_writer(&mut stream, &runs).expect("write runs");
    stream.flush().expect("flush runs");
}
