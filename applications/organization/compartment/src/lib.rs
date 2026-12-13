//! Fixed synthetic G08.01 reference. Two inert labels, no chemistry or fitting.
#![forbid(unsafe_code)]
use harmony_observe::detector;
use harmony_passive_interface::{Marker, Profile, Request};
use serde::Serialize;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};

pub const SOURCE: &str = include_str!("../../../../research/experiments/R-COMPARTMENT/source.json");
pub const PIN: &str = "12c8243390436e55c6937bb137602bdc63d73ae78e67d5c2513976f7b9a3bd99";
const TIMES: [usize; 6] = [0, 10, 15, 20, 30, 60];
const SWITCH: usize = 10;
const END: usize = 60;
const DOSE: f64 = 1.; // 1 µM × 1000 µm³ = 1 amol
type Checked<T> = Result<T, &'static str>;

#[derive(Serialize)]
struct Snapshot {
    seconds: usize,
    cells_umol_l: Vec<f64>,
    mean_umol_l: f64,
    stock_amol: f64,
    inlet_amol: f64,
    outlet_amol: f64,
}

#[derive(Serialize)]
struct Label {
    samples: Vec<Snapshot>,
    max_imbalance_amol: f64,
}

fn balance(available: f64, stock: f64, outlet: f64) -> Checked<f64> {
    let residual = (stock + outlet - available).abs();
    let limit = if available == 0. {
        1e-12 * DOSE
    } else {
        1e-8 * available
    };
    if residual.is_finite() && residual <= limit {
        Ok(residual)
    } else {
        Err("label budget violated")
    }
}

// Transverse faces have exactly zero flux under uniform initial and boundary
// data. A longitudinal cell therefore represents the entire cross section.
fn advance(n: usize, steps_per_s: usize, entering: bool) -> Checked<Label> {
    let dt = 1. / steps_per_s as f64;
    let dx = 10. / n as f64; // µm
    let u = dt / dx; // 1 µm/s
    let d = 0.1 * dt / (dx * dx); // 0.1 µm²/s
    if u + 2. * d > 1. {
        return Err("step outside positivity bound");
    }
    let initial = if entering { 0. } else { DOSE };
    let mut c = vec![initial; n];
    let mut delta = vec![0.; n];
    let mut inlet = 0.;
    let mut outlet = 0.;
    let mut worst = 0_f64;
    let mut samples = Vec::with_capacity(TIMES.len());

    for step in 0..=END * steps_per_s {
        if c.iter().any(|&v| !v.is_finite() || v < 0.) {
            return Err("invalid cell concentration");
        }
        let mean = c.iter().sum::<f64>() / n as f64;
        let stock = mean * DOSE;
        worst = worst.max(balance(initial + inlet, stock, outlet)?);
        if step.is_multiple_of(steps_per_s) && TIMES.contains(&(step / steps_per_s)) {
            samples.push(Snapshot {
                seconds: step / steps_per_s,
                cells_umol_l: c.clone(),
                mean_umol_l: mean,
                stock_amol: stock,
                inlet_amol: inlet,
                outlet_amol: outlet,
            });
        }
        if step == END * steps_per_s {
            break;
        }
        // All outgoing faces see the same pre-step state. No exterior diffusion.
        let feed = if entering && step < SWITCH * steps_per_s {
            1.
        } else {
            0.
        };
        delta.fill(0.);
        for i in 1..n {
            let flux = u * c[i - 1] + d * (c[i - 1] - c[i]);
            delta[i - 1] -= flux;
            delta[i] += flux;
        }
        delta[0] += u * feed;
        delta[n - 1] -= u * c[n - 1];
        inlet += 0.1 * dt * feed; // 100 µm³/s × 1 µM × 10⁻³ amol/(µM µm³)
        outlet += 0.1 * dt * c[n - 1];
        for (v, change) in c.iter_mut().zip(&delta) {
            *v += change;
        }
    }
    Ok(Label {
        samples,
        max_imbalance_amol: worst,
    })
}

fn open(n: usize, steps: usize) -> Checked<Value> {
    let old = advance(n, steps, false)?;
    let fresh = advance(n, steps, true)?;
    let total: Vec<f64> = old
        .samples
        .iter()
        .zip(&fresh.samples)
        .map(|(a, b)| a.stock_amol + b.stock_amol)
        .collect();
    Ok(
        json!({"cells": n, "steps_per_s": steps, "initial_label": old,
        "entering_label": fresh, "total_amol": total}),
    )
}

fn barrier(left: u16, right: u16) -> Checked<Value> {
    let run = Request::new(Profile::Compartment, left, right, Marker::Left)
        .and_then(Request::run)
        .map_err(|_| "passive interface rejected control")?;
    let mut readings = Vec::new();
    for frame in &run.samples {
        let tracer = frame.channels[0];
        let [a, b] = tracer.amounts_mol;
        // The third detector channel is structurally empty. The blocked
        // marker belongs to a different species and is excluded explicitly.
        let pooled = detector([a, b, 0.], 0.)?.pool_first_mol;
        let resolved = detector([a, 0., 0.], 0.)?.pool_first_mol;
        readings.push(json!({"seconds":frame.elapsed_s, "pooled_mol":pooled,
            "left_mol":resolved,"amounts_mol":[a,b],"concentrations_mol_m3":tracer.concentrations_mol_m3,
            "rate_mol_s":tracer.rate_mol_s,"receipts_mol":tracer.receipts_mol,
            "transfer_mol":tracer.transfer_mol,"marker_mol":frame.channels[1].amounts_mol}));
    }
    Ok(json!({"initial_nmol_l":[left,right],"package":run.package,
        "parameters_sha256_lf": run.parameters_sha256_lf, "law_sha256_lf":run.law_sha256_lf,
        "exchange_sha256_lf":run.exchange_sha256_lf, "readings":readings}))
}

/// Reject even a relabelled clock. Constants in this projection are valid for
/// exactly the pinned source, including its empty processes object.
pub fn reference(source: &str) -> Checked<Value> {
    if format!("{:x}", Sha256::digest(source.replace("\r\n", "\n"))) != PIN {
        return Err("unreviewed chamber input");
    }
    let mut chamber = Vec::new();
    for (n, steps) in [(1, 50), (8, 20), (16, 20), (32, 20), (32, 40)] {
        chamber.push(open(n, steps)?);
    }
    let half_variance = 0.9 * 0.9 / 2.;
    Ok(
        json!({"format":"harmony.compartment/1", "source_sha256_lf":PIN,
        "provenance":"synthetic","calibration":"none","validity":"reference_only",
        "times_s":TIMES,"open_chamber":chamber,
        "closed_barrier":[barrier(1000,0)?,barrier(0,500)?],
        "depth_mean_products":[1.+half_variance,1.-half_variance]}),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn switch_preserves_the_full_dose_before_wash() {
        let run = advance(8, 20, true).unwrap();
        assert_eq!(run.samples.len(), 6);
        for row in &run.samples[1..] {
            assert!((row.inlet_amol - 1.).abs() < 1e-12);
            assert!(row.stock_amol > 0.);
        }
        let row = &run.samples[2];
        assert_eq!(row.seconds, 15);
        assert!(balance(row.inlet_amol, row.stock_amol, 2. * row.outlet_amol).is_err());
    }

    #[test]
    fn reject_invalid_steps_and_unreviewed_inputs() {
        assert!(advance(32, 1, true).is_err());
        assert!(reference(&SOURCE.replace("15, 20", "16, 20")).is_err());
        assert!(reference(&SOURCE.replace("100,", "101,")).is_err());
        assert!(balance(0., 2e-12, 0.).is_err());
        assert!(balance(0., 0., 0.).is_ok());
    }
}
