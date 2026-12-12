//! Fixed synthetic measurements. Input fractions are dimensionless ppm.
#![forbid(unsafe_code)]
use harmony_chemistry::{Case, Model, PPM};
use serde_json::{Value, json};

const GRID: [u32; 11] = [0, 1, 100, 500, 1000, 2000, 5000, 10000, 20000, 30000, 60000];

fn model(case: Case) -> Result<Model, &'static str> {
    case.definition()
        .compile()
        .map_err(|_| "invalid pinned definition")
}
fn series(case: Case) -> Result<Value, &'static str> {
    let law = model(case)?;
    let mut runs = Vec::new();
    for product in (0..=100).map(|p| p * 10000).chain([1, PPM - 1]) {
        let mut rows = Vec::new();
        for ms in GRID {
            rows.push(
                law.sample(product, ms)
                    .map_err(|_| "outside analytical scope")?,
            );
        }
        runs.push(json!({"initial_product_ppm":product,"samples":rows}));
    }
    Ok(json!({"law":law,"runs":runs}))
}
fn integer(s: &str) -> Result<u32, &'static str> {
    let n = s.parse::<u32>().map_err(|_| "expected integer")?;
    if n.to_string() != s {
        return Err("expected canonical unsigned decimal");
    }
    Ok(n)
}
fn run(args: &[String]) -> Result<Value, &'static str> {
    match args {
        [command] if command == "suite" => Ok(json!({
            "isomer":series(Case::Isomer)?,"association":series(Case::Association)?})),
        [name, product, time] => {
            let case = match name.as_str() {
                "isomer" => Case::Isomer,
                "association" => Case::Association,
                _ => return Err("unknown reaction"),
            };
            let law = model(case)?;
            let product = integer(product)?;
            let sample = law
                .sample(product, integer(time)?)
                .map_err(|_| "outside analytical scope")?;
            Ok(json!({"law":law,"initial_product_ppm":product,"sample":sample}))
        }
        _ => Err("expected suite or CASE INITIAL_PRODUCT_PPM ELAPSED_MS"),
    }
}
fn main() {
    match run(&std::env::args().skip(1).collect::<Vec<_>>()) {
        Ok(result) => println!("{result}"),
        Err(message) => {
            eprintln!("{message}");
            std::process::exit(2);
        }
    }
}
