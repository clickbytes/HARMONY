use harmony_runtime::{INPUT_LIMIT, OUTPUT_LIMIT, replay, run};
use serde_json::{Value, json};
const DEPART: &[u8] = include_bytes!("../../knowledge/models/queue/departure-first.json");
const ARRIVE: &[u8] = include_bytes!("../../knowledge/models/queue/arrival-first.json");
const SWITCH: &[u8] = include_bytes!("../../knowledge/models/queue/switch.json");
const CROSS: &[u8] = include_bytes!("../../knowledge/models/queue/crossing.json");
const TIE: &[u8] = include_bytes!("../../knowledge/models/queue/tie.json");

fn parse(bytes: &[u8]) -> Value {
    serde_json::from_slice(bytes).unwrap()
}
fn exec(data: &Value) -> Value {
    let raw = serde_json::to_vec(data).unwrap();
    let result = run(&raw).unwrap();
    replay(&raw, &result).unwrap();
    parse(&result)["run"].take()
}
fn reject(data: &Value) {
    assert!(run(&serde_json::to_vec(data).unwrap()).is_err());
}
fn n(x: &Value) -> f64 {
    x.as_f64().unwrap()
}

#[test]
fn priority_and_replay_are_explicit() {
    for (source, count, rejected) in [(DEPART, 1, 0), (ARRIVE, 0, 1)] {
        let mut v = parse(source);
        let result = exec(&v);
        assert_eq!(
            result["final"],
            json!({"occupancy":count,"rejected":rejected,"arrivals":2,"departures":1})
        );
        assert_eq!(result["events"][0]["before"]["occupancy"], 0);
        assert_eq!(result["samples"][0]["state"]["occupancy"], 1);
        assert_eq!(result["samples"][2]["state"], result["final"]);
        assert_eq!(result["events"][1]["after"], result["events"][2]["before"]);
        v["events"].as_array_mut().unwrap().reverse();
        assert_eq!(exec(&v), result);
        let trace = run(source).unwrap();
        assert!(trace.len() < OUTPUT_LIMIT);
        assert!(replay(&serde_json::to_vec(&v).unwrap(), &trace).is_err());
        assert!(replay(source, &trace[1..]).is_err());
    }
}

#[test]
fn reject_ties_and_unavailable_departures() {
    let mut v = parse(DEPART);
    v["events"][1]["priority"] = json!(0);
    reject(&v);
    v["events"] = json!([{"at_ms":0,"priority":0,"action":"depart"}]);
    reject(&v);
    v["events"] = json!([]);
    assert_eq!(exec(&v)["final"]["occupancy"], 0);
    v["initial"]["capacity"] = json!(2);
    reject(&v);
}

#[test]
fn two_intervals_and_observation_cadence() {
    let mut v = parse(SWITCH);
    let result = exec(&v);
    let at_switch = 0.25 + 0.75 * (-1.5_f64).exp();
    let end = 0.75 + (at_switch - 0.75) * (-1.5_f64).exp();
    assert!((n(&result["events"][0]["before_mol"][0]) - at_switch).abs() < 2e-12);
    assert!((n(&result["final"]["stock_mol"][0]) - end).abs() < 2e-12);
    assert_eq!(result["events"][0]["seconds"], 7.5);
    v["sample_every_ms"] = json!(500);
    let denser = exec(&v);
    assert_eq!(denser["samples"].as_array().unwrap().len(), 31);
    assert_eq!(denser["events"], result["events"]);
    assert_eq!(denser["final"], result["final"]);
    assert_eq!(
        denser["samples"][15]["stock_mol"],
        denser["events"][0]["before_mol"]
    );
}

#[test]
fn first_passage_can_disappear_between_samples() {
    let without = exec(&parse(SWITCH));
    for row in without["samples"].as_array().unwrap() {
        assert!(n(&row["stock_mol"][0]) > 0.5);
    }
    let stopped = exec(&parse(CROSS));
    assert_eq!(stopped["samples"].as_array().unwrap().len(), 2);
    assert_eq!(stopped["events"].as_array().unwrap().len(), 1);
    assert_eq!(stopped["events"][0]["kind"], "cutoff");
    assert!((n(&stopped["final"]["seconds"]) - 5. * 3f64.ln()).abs() < 2e-10);
    assert!((n(&stopped["final"]["stock_mol"][0]) - 0.5).abs() < 2e-12);
}

#[test]
fn cutoff_precedes_scheduled_action_even_at_zero() {
    let mut v = parse(TIE);
    for t in [3, 0] {
        if t == 0 {
            v["initial"]["cutoff_a_mmol"] = json!(1000);
            v["events"][0]["at_ms"] = json!(0);
        }
        let r = exec(&v);
        assert_eq!(r["termination"], "cutoff");
        assert_eq!(n(&r["final"]["seconds"]), t as f64);
        assert_eq!(r["events"].as_array().unwrap().len(), 1);
        assert_eq!(r["events"][0]["kind"], "cutoff");
        assert_eq!(r["samples"].as_array().unwrap().len(), t + 1);
        assert_eq!(r["samples"][t]["stock_mol"], r["final"]["stock_mol"]);
    }
}

#[test]
fn after_switch_or_unreachable() {
    let mut v = parse(CROSS);
    let first = v["initial"]["rates"].clone();
    v["initial"]["rates"] = v["events"][0]["action"].clone();
    v["events"][0]["action"] = first;
    let r = exec(&v);
    let x = 0.75 + 0.25 * (-1.5f64).exp();
    let t = 7.5 + 5. * ((x - 0.25) / 0.25).ln();
    assert_eq!(r["events"][0]["kind"], "rates");
    assert_eq!(r["events"][1]["kind"], "cutoff");
    assert!((n(&r["final"]["seconds"]) - t).abs() < 2e-10);
    v["initial"]["cutoff_a_mmol"] = json!(200);
    assert_eq!(exec(&v)["termination"], "horizon");
}

#[test]
fn refuse_overdraw_and_unreachable_invalid_input() {
    let mut v = parse(TIE);
    v["events"][0]["action"]["meter_mmol_per_s"] = json!(251);
    reject(&v);
    v["events"] = json!([]);
    v["initial"]["cutoff_a_mmol"] = Value::Null;
    v["initial"]["rates"]["meter_mmol_per_s"] = json!(250);
    reject(&v);
    v["initial"]["cutoff_a_mmol"] = json!(125);
    let r = exec(&v);
    assert_eq!(r["final"]["seconds"], 3.5);
    assert_eq!(r["final"]["stock_mol"], json!([0.125, 0.875]));
}

#[test]
fn integer_cutoff_precedes_reversal_at_non_dyadic_amounts() {
    for (a, rate, cut, t) in [
        (1000, 11, 945, 5000),
        (1000, 13, 935, 5000),
        (10, 1, 9, 1000),
        (1000, 100, 900, 1000),
    ] {
        let mut v = parse(TIE);
        v["initial"]["stock_mmol"] = json!([a, 1000 - a]);
        v["initial"]["rates"]["meter_mmol_per_s"] = json!(rate);
        v["initial"]["cutoff_a_mmol"] = json!(cut);
        v["events"][0]["at_ms"] = json!(t);
        v["events"][0]["action"]["meter_mmol_per_s"] = json!(-1);
        let result = exec(&v);
        assert_eq!(result["termination"], "cutoff");
        assert_eq!(result["events"].as_array().unwrap().len(), 1);
        assert_eq!(
            result["samples"].as_array().unwrap().last().unwrap()["at_ms"],
            t
        );
    }
}

#[test]
fn near_equilibrium_and_exact_cancellation() {
    let mut v = parse(CROSS);
    v["events"] = json!([]);
    v["horizon_ms"] = json!(30000);
    v["initial"] = json!({"stock_mmol":[984,16],"rates":{"forward_per_ks":209,"reverse_per_ks":242,
        "meter_mmol_per_s":219},"cutoff_a_mmol":51});
    let result = exec(&v);
    assert!((n(&result["final"]["seconds"]) - 28.713691611683068).abs() < 2e-10);
    v["initial"] = json!({"stock_mmol":[920,80],"rates":{"forward_per_ks":232,"reverse_per_ks":68,
        "meter_mmol_per_s":-208},"cutoff_a_mmol":919});
    for step in [100, 1000, 5000, 10000, 30000] {
        v["sample_every_ms"] = json!(step);
        let run = exec(&v);
        assert_eq!(run["termination"], "horizon");
        assert_eq!(run["interval_solves"], 0);
        assert_eq!(run["stationary_evaluations"], 30000 / step);
        assert!(
            run["samples"]
                .as_array()
                .unwrap()
                .iter()
                .all(|s| s["stock_mol"] == json!([0.92, 0.08]))
        );
    }
}

#[test]
fn strict_bytes_and_shapes() {
    assert!(run(&vec![b' '; INPUT_LIMIT + 1]).is_err());
    let text = std::str::from_utf8(ARRIVE).unwrap();
    for invalid in [
        text.replace("\"arrive\"", "{\"arrive\":null}"),
        text.replacen("\"capacity\"", "\"capacity\":1,\"capacity\"", 1),
        text.replacen("\"occupancy\": 0", "\"occupancy\": 0.0", 1),
    ] {
        assert_ne!(text, invalid);
        assert!(run(invalid.as_bytes()).is_err());
    }
    let mut v = parse(SWITCH);
    v["initial"]
        .as_object_mut()
        .unwrap()
        .remove("cutoff_a_mmol");
    reject(&v);
    v = parse(DEPART);
    for (field, val) in [
        ("sample_every_ms", json!(0)),
        ("sample_every_ms", json!(1)),
        ("horizon_ms", json!(1001)),
        ("horizon_ms", json!(500)),
        ("playback", json!(4)),
    ] {
        let mut bad = v.clone();
        bad[field] = val;
        reject(&bad);
    }
}
