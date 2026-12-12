//! Trusted, compile-time synthetic corpus. The CLI cannot supply numeric overrides.
use super::engine::{Clock, Event, Layout, Model, Readings, Result, Rule};
use serde::Deserialize;
use std::collections::BTreeMap;

mod continuous;
mod discrete;
#[cfg(test)]
mod tests;

#[derive(Deserialize)]
#[serde(tag = "family", rename_all = "lowercase", deny_unknown_fields)]
enum Assignment {
    Exchange {
        initial_mmol: [u32; 2],
        rates_milli_per_s: [u32; 2],
    },
    Transport {
        initial_mmol: [u32; 3],
        rates_milli_per_s: [u32; 4],
        feed_umol_per_s: u32,
        slope_umol_per_s2: i32,
    },
    Oscillator {
        mass_g: u32,
        stiffness_n_per_m: u32,
        position_mm: i32,
        speed_mm_per_s: i32,
    },
    Circuit {
        source_mv: i32,
        resistance_ohm: [u32; 2],
    },
    Queue {
        end_ms: u32,
        actions: Vec<(u32, u32, i8)>,
    },
}

pub fn load(id: &str, level: u32) -> Result<Model> {
    let mut corpus: BTreeMap<String, Assignment> =
        serde_json::from_str(include_str!("../corpus.json")).map_err(|_| "invalid corpus")?;
    if level > 2 {
        return Err("unsupported level");
    }
    let milli = |x: u32| f64::from(x) / 1000.;
    let model = match corpus.remove(id).ok_or("unknown assignment")? {
        Assignment::Exchange {
            initial_mmol,
            rates_milli_per_s,
        } => continuous::pair(
            initial_mmol.map(milli),
            rates_milli_per_s.map(milli),
            8 << level,
        ),
        Assignment::Transport {
            initial_mmol,
            rates_milli_per_s,
            feed_umol_per_s,
            slope_umol_per_s2,
        } => continuous::chain(
            initial_mmol.map(milli),
            rates_milli_per_s.map(milli),
            f64::from(feed_umol_per_s) / 1e6,
            f64::from(slope_umol_per_s2) / 1e6,
            8 << level,
        ),
        Assignment::Oscillator {
            mass_g,
            stiffness_n_per_m,
            position_mm,
            speed_mm_per_s,
        } => continuous::spring(
            milli(mass_g),
            f64::from(stiffness_n_per_m),
            f64::from(position_mm) / 1000.,
            f64::from(speed_mm_per_s) / 1000.,
            32 << level,
        ),
        Assignment::Circuit {
            source_mv,
            resistance_ohm,
        } if level == 2 => {
            discrete::circuit(f64::from(source_mv) / 1000., resistance_ohm.map(f64::from))
        }
        Assignment::Queue { end_ms, actions } if level == 2 => discrete::queue(
            end_ms,
            actions
                .into_iter()
                .map(|(tick, priority, code)| Event {
                    tick,
                    priority,
                    code,
                })
                .collect(),
        ),
        _ => return Err("refinement does not apply"),
    };
    Ok(model)
}
