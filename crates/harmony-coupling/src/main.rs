//! Fixed CPU comparison suite or a single declared plan.
#![forbid(unsafe_code)]
use harmony_coupling::{Case, FREQUENCIES, LOCAL_COUNTS, Plan, Scheme, local_probe};
use serde_json::json;

fn suite() {
    let mut reports = Vec::new();
    for case in [Case::Pair, Case::Ramp, Case::Switch, Case::Stiff] {
        for scheme in [Scheme::Explicit, Scheme::Implicit] {
            for windows_per_second in FREQUENCIES {
                for local in LOCAL_COUNTS {
                    if case == Case::Stiff
                        && (local != [2, 4] || ![1, 128].contains(&windows_per_second))
                    {
                        continue;
                    }
                    let plan = Plan {
                        case,
                        scheme,
                        windows_per_second,
                        local,
                    };
                    reports.push(plan.start().unwrap().run());
                }
            }
        }
    }
    let local = [1, 2, 4, 8].map(|n| (n, local_probe(n).unwrap()));
    println!("{}", json!({"reports":reports,"right_domain":local}));
}

fn parse(args: &[String]) -> Option<Plan> {
    let [profile, method, hz, left, right] = args else {
        return None;
    };
    let case = match profile.as_str() {
        "pair" => Case::Pair,
        "ramp" => Case::Ramp,
        "switch" => Case::Switch,
        "stiff" => Case::Stiff,
        _ => return None,
    };
    let scheme = match method.as_str() {
        "explicit" => Scheme::Explicit,
        "implicit" => Scheme::Implicit,
        _ => return None,
    };
    let number = |s: &str| {
        let n = s.parse::<u32>().ok()?;
        (n.to_string() == s).then_some(n)
    };
    Some(Plan {
        case,
        scheme,
        windows_per_second: number(hz)?,
        local: [number(left)?, number(right)?],
    })
}

fn main() {
    let args: Vec<_> = std::env::args().skip(1).collect();
    if args == ["suite"] {
        suite();
        return;
    }
    let Some(sim) = parse(&args).and_then(|p| p.start().ok()) else {
        eprintln!(
            "expected suite or CASE METHOD WINDOWS_PER_S LEFT_STEPS RIGHT_STEPS on a declared grid"
        );
        std::process::exit(2);
    };
    let report = sim.run();
    println!("{}", serde_json::to_string(&report).unwrap());
    if report.failure.is_some() {
        std::process::exit(3);
    }
}
