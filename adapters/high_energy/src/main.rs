use harmony_threshold::{BOUNDARY, POLES, Scheme, solve};
use std::io::{self, Write};

fn main() -> io::Result<()> {
    if std::env::args_os()
        .skip(1)
        .ne([std::ffi::OsString::from("--grid")])
    {
        eprintln!("use --grid for the fixed G10.04 comparison");
        std::process::exit(2);
    }
    let mut data = Vec::new();
    for pole in POLES {
        for az in BOUNDARY {
            for scheme in Scheme::GRID {
                data.push(solve(pole, az, scheme).map_err(|e| io::Error::other(format!("{e:?}")))?)
            }
        }
    }
    serde_json::to_writer(io::stdout().lock(), &data)?;
    io::stdout().write_all(b"\n")
}
