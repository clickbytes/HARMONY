//! Test-only probe. No graph input or user-defined functions.
#![forbid(unsafe_code)]
use harmony_mechanics::Spring;
use harmony_reference::diffusion_s;
use serde_json::{Value, json};
use std::str::FromStr;

fn number<T: FromStr>(s: &str) -> Result<T, &'static str> {
    s.parse().map_err(|_| "invalid value")
}

fn scalar(s: &str) -> Result<f64, &'static str> {
    let x: f64 = number(s)?;
    let nonzero = s
        .bytes()
        .take_while(|c| !matches!(c, b'e' | b'E'))
        .any(|b| matches!(b, b'1'..=b'9'));
    if !x.is_finite() || (nonzero && !x.is_normal()) {
        return Err("unsupported magnitude");
    }
    Ok(x)
}

fn evaluate(args: &[String]) -> Result<Value, &'static str> {
    match args {
        [op, x, d] if op == "diffusion" => {
            let rms_m = scalar(x)?;
            let d_m2_s = scalar(d)?;
            let seconds = diffusion_s(rms_m, d_m2_s).map_err(|_| "diffusion rejected")?;
            Ok(json!({"ports":{"rms_m":rms_m,"d_m2_s":d_m2_s},"seconds":seconds}))
        }
        [op, m, k, x, v, t, n] if op == "spring" => {
            let (mass_g, stiffness_n_per_m, displacement_mm, velocity_mm_per_s) =
                (number(m)?, number(k)?, number(x)?, number(v)?);
            let (duration_s, steps_per_s) = (number(t)?, number(n)?);
            let spring = Spring::from_scaled(
                mass_g,
                stiffness_n_per_m,
                displacement_mm,
                velocity_mm_per_s,
            )?;
            let run = spring.solve(duration_s, steps_per_s)?;
            let end = run.samples.last().ok_or("no endpoint")?;
            Ok(json!({
                "ports":{"mass_g":mass_g,"stiffness_n_per_m":stiffness_n_per_m,"displacement_mm":displacement_mm,
                         "velocity_mm_per_s":velocity_mm_per_s,"duration_s":duration_s,"steps_per_s":steps_per_s},
                "x_m":end.state.displacement_m,"v_m_per_s":end.state.velocity_m_per_s,
                "energy_j":end.energy_j,"phase_advance_rad":end.phase_advance_rad,"step":end.step
            }))
        }
        _ => Err("incorrect probe arguments"),
    }
}

fn main() {
    match evaluate(&std::env::args().skip(1).collect::<Vec<_>>()) {
        Ok(v) => println!("{v}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2)
        }
    }
}
