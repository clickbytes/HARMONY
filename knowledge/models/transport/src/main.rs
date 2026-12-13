#![forbid(unsafe_code)]
use harmony_transport::{CLOCKS, Error, GRIDS, PROFILES, Plan, Profile, Run};
use serde::Serialize;

#[derive(Serialize)]
struct Refusal {
    profile: Profile,
    cells: usize,
    steps_per_s: u32,
    reason: Error,
}

#[derive(Serialize)]
struct Suite {
    runs: Vec<Run>,
    refusals: Vec<Refusal>,
}

fn suite() -> Result<Suite, &'static str> {
    let mut runs = Vec::new();
    let mut refusals = Vec::new();
    for profile in PROFILES {
        for cells in GRIDS {
            for steps_per_s in CLOCKS {
                match Plan::new(profile, cells, steps_per_s) {
                    Ok(plan) => runs.push(plan.run().map_err(|_| "column evaluation failed")?),
                    Err(reason @ Error::StepRestriction) => refusals.push(Refusal {
                        profile,
                        cells,
                        steps_per_s,
                        reason,
                    }),
                    Err(_) => return Err("unexpected plan refusal"),
                }
            }
        }
    }
    Ok(Suite { runs, refusals })
}

fn execute(args: &[String]) -> Result<String, &'static str> {
    match args {
        [verb] if verb == "suite" => serde_json::to_string(&suite()?).map_err(|_| "output"),
        [name, n, hz] => {
            let case = match name.as_str() {
                "static" => Profile::Static,
                "exchange" => Profile::Exchange,
                "diffusion" => Profile::Diffusion,
                "coupled" => Profile::Coupled,
                "boundary" => Profile::Boundary,
                "stiff" => Profile::Stiff,
                "impulse" => Profile::Impulse,
                _ => return Err("profile"),
            };
            let cells = GRIDS
                .into_iter()
                .find(|x| x.to_string() == *n)
                .ok_or("grid")?;
            let steps = CLOCKS
                .into_iter()
                .find(|x| x.to_string() == *hz)
                .ok_or("clock")?;
            let law = Plan::new(case, cells, steps).map_err(|_| "unsupported plan")?;
            let result = law.run().map_err(|_| "column evaluation failed")?;
            serde_json::to_string(&result).map_err(|_| "output")
        }
        _ => Err("expected suite or PROFILE CELLS STEPS_PER_SECOND"),
    }
}

fn main() {
    match execute(&std::env::args().skip(1).collect::<Vec<_>>()) {
        Ok(json) => println!("{json}"),
        Err(reason) => {
            eprintln!("{reason}");
            std::process::exit(2);
        }
    }
}
