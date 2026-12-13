use harmony_generator::{Alternative, Profile, Reading, Request};
use std::io::{self, Read, Write};

fn select() -> Result<Profile, ()> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    match args.as_slice() {
        [] => Ok(Profile::default()),
        [flag, name] if flag == "--experiment" => Ok(Profile::Experiment(match name.to_str() {
            Some("spectral") => Alternative::Spectral,
            Some("moment") => Alternative::Moment,
            Some("pair") => Alternative::Pair,
            Some("lookup") => Alternative::Lookup,
            Some("compensated") => Alternative::Compensated,
            _ => return Err(()),
        })),
        _ => Err(()),
    }
}

fn batch(profile: Profile, buf: &[u8]) -> Result<Vec<Reading>, ()> {
    // Serde also accepts positional arrays for structs. Require named unit-bearing fields.
    let shape: Vec<serde_json::Value> = serde_json::from_slice(buf).map_err(|_| ())?;
    if !(1..=65).contains(&shape.len())
        || shape.iter().any(|v| {
            !v.as_object()
                .is_some_and(|o| o.len() == 1 && o.values().all(|fields| fields.is_object()))
        })
    {
        return Err(());
    }
    // Decode the original bytes to preserve duplicate-key diagnostics.
    let rows: Vec<Request> = serde_json::from_slice(buf).map_err(|_| ())?;
    rows.into_iter()
        .map(|r| profile.evaluate(r).map_err(|_| ()))
        .collect()
}

fn run() -> Result<(), ()> {
    let profile = select()?;
    let mut buf = Vec::new();
    io::stdin()
        .take(16385)
        .read_to_end(&mut buf)
        .map_err(|_| ())?;
    if buf.len() > 16384 {
        return Err(());
    }
    let result = batch(profile, &buf)?;
    let mut out = serde_json::to_vec(&result).map_err(|_| ())?;
    out.push(b'\n');
    io::stdout().lock().write_all(&out).map_err(|_| ())
}

fn main() {
    if run().is_err() {
        eprintln!("harmony-generator refused the profile, batch, or input/output operation");
        std::process::exit(2)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn only_named_unique_rows() {
        for raw in [
            r#"[]"#,
            r#"[{"direct":[9e-31,0.0073]}]"#,
            r#"[{"direct":{"mass_kg":9e-31,"alpha":0.0073,"alpha":0.0073}}]"#,
            r#"[{"pair":{"mass_kg":9e-31}}]"#,
        ] {
            assert!(batch(Profile::default(), raw.as_bytes()).is_err())
        }
    }
}
