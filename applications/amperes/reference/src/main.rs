use harmony_cell::run;
fn main() {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let usage = || {
        eprintln!("usage: harmony-cell rest|service|reserve|slow|fast|power 3|15|60");
        std::process::exit(2)
    };
    let [case, step] = args.as_slice() else {
        usage();
        return;
    };
    let step = match step.to_str() {
        Some("3") => 3,
        Some("15") => 15,
        Some("60") => 60,
        _ => {
            usage();
            return;
        }
    };
    match run(case.to_str().unwrap_or_default(), step) {
        Ok(row) => println!("{}", serde_json::to_string(&row).expect("finite states")),
        Err(e) => {
            eprintln!("refused {e:?}");
            std::process::exit(2)
        }
    }
}
