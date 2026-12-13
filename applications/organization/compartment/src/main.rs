#![forbid(unsafe_code)]

fn main() {
    if std::env::args_os().len() != 1 {
        eprintln!("usage: harmony-compartment (fixed synthetic reference only)");
        std::process::exit(2);
    }
    match harmony_compartment::reference(harmony_compartment::SOURCE) {
        Ok(report) => println!("{report}"),
        Err(problem) => {
            eprintln!("{problem}");
            std::process::exit(1);
        }
    }
}
