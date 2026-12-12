//! Fixed synthetic case only. The evaluator's hidden preparation never enters assess().
#![forbid(unsafe_code)]
use harmony_reduction_pair::{Decision, Experiment, Information, PPM, Rates, Reading};
use harmony_research::tutorial;
use serde_json::{Value, json};

const SNAPSHOT: &str = include_str!("../../../../docs/spec/feedback/gap-0001.json");
const DIRECTORY: &str = include_str!("../../../../docs/spec/feedback/capabilities.json");

fn ppm(text: &str) -> Result<u32, &'static str> {
    if text.len() > 7
        || !text.bytes().all(|b| b.is_ascii_digit())
        || (text.len() > 1 && text.starts_with('0'))
    {
        return Err("expected canonical integer ppm");
    }
    text.parse().map_err(|_| "missing or invalid ppm")
}

fn evaluate(rates: Rates) -> Result<Value, &'static str> {
    let experiment = Experiment::new(rates);
    let assessment = experiment.assess(Information::Pooled);
    let grid = (0..=1000)
        .map(|i| experiment.fine(i * 1000))
        .collect::<Result<Vec<_>, _>>()?;
    Ok(json!({"assessment":assessment,"evaluation_grid":grid}))
}

fn sweep(experiment: Experiment) -> Result<Value, &'static str> {
    let mut counts = [0u32; 3];
    let mut last = 0;
    let mut transitions = vec![];
    for radius in 0..=PPM {
        let reading = Reading::new(PPM / 2, radius)?;
        let result = experiment.assess(Information::Additional(reading));
        let code = match result.decision {
            Decision::PointWithinLimit => 0,
            Decision::Unresolved => 1,
            Decision::PointExcluded => 2,
        };
        if code < last {
            return Err("decision reversed as uncertainty grew");
        }
        if code != last || radius == 0 {
            transitions.push(result);
        }
        counts[code] += 1;
        last = code;
    }
    Ok(
        json!({"center_ppm":PPM/2,"within":counts[0],"unresolved":counts[1],
              "excluded":counts[2],"transitions":transitions}),
    )
}

fn run(args: &[String]) -> Result<Value, &'static str> {
    let experiment = Experiment::new(Rates::Unequal);
    match args {
        [cmd] if cmd == "replay" => {
            let before = tutorial(SNAPSHOT, DIRECTORY)?;
            let original = evaluate(Rates::Unequal)?;
            let control = evaluate(Rates::Equal)?;
            let measurements = sweep(experiment)?;
            let after = tutorial(SNAPSHOT, DIRECTORY)?;
            let repeated = evaluate(Rates::Unequal)?;
            if before != after || original != repeated {
                return Err("original replay drift");
            }
            Ok(json!({"before":before,"unequal":original,"equal":control,
                      "sweep":measurements,"after":after,"matched_replay":true}))
        }
        [cmd, center, error] if cmd == "reading-ppm" => {
            let reading = Reading::new(ppm(center)?, ppm(error)?)?;
            Ok(json!(experiment.assess(Information::Additional(reading))))
        }
        [cmd] if cmd == "pooled" => Ok(json!(experiment.assess(Information::Pooled))),
        _ => Err("expected replay, pooled or reading-ppm CENTER ABSOLUTE_ERROR"),
    }
}

fn main() {
    match run(&std::env::args().skip(1).collect::<Vec<_>>()) {
        Ok(result) => println!("{result}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn immutable_local_only() {
        let result = tutorial(SNAPSHOT, DIRECTORY).unwrap();
        assert_eq!(result["transmission_authorized"], false);
        assert_eq!(result["live_count"], 0);
        assert!(tutorial(SNAPSHOT, &format!("{DIRECTORY} ")).is_err());
        for mutation in [
            SNAPSHOT.replace("\"mol\"", "\"J\""),
            SNAPSHOT.replace("<=", ">="),
            SNAPSHOT.replace("[0, 0.5, 1]", "[0.5]"),
            SNAPSHOT.replace("local_only", "public"),
        ] {
            assert_ne!(mutation, SNAPSHOT);
            assert!(tutorial(&mutation, DIRECTORY).is_err());
        }
    }
    #[test]
    fn refuse_bad_readings() {
        for value in [
            "01", "+1", "-1", "1e5", "1.0", "", "NaN", "1 ", " 1", "3%", "01000000", "１",
        ] {
            assert!(ppm(value).is_err());
        }
        assert!(run(&["pooled".into(), "500000".into()]).is_err());
        assert!(run(&["reading-ppm".into(), "0".into()]).is_err());
    }
}
