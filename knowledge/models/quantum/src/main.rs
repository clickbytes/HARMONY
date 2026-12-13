use harmony_quantum::{DRIVES, RATES, Spin, preparations};
use std::io::{self, Write};

fn main() -> io::Result<()> {
    if std::env::args_os().nth(1).is_some() {
        eprintln!("harmony-quantum runs the fixed protocol grid and accepts no arguments");
        std::process::exit(2);
    }
    let mut out = io::BufWriter::new(io::stdout().lock());
    for w in DRIVES {
        for rate in RATES {
            let op = Spin::new(w, rate).expect("protocol inputs");
            for initial in preparations() {
                let frames = op.trajectory(initial, 32).expect("normalized state");
                serde_json::to_writer(&mut out, &(w, rate, initial, frames))?;
                writeln!(out)?;
            }
        }
    }
    out.flush()
}
