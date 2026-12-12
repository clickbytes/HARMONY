//! Post-review diagnostic only. Keep both rate encodings and the original tolerance.
use serde_json::{Value, json};

fn main() {
    let source: Value =
        serde_json::from_str(include_str!("../../../docs/spec/thermal.json")).unwrap();
    let context: Value =
        serde_json::from_str(include_str!("../../../examples/thermal/context.json")).unwrap();
    let csv = include_str!("../../../research/runs/thermal/trace.csv");
    let g = context["conductance_W_per_K"].as_f64().unwrap();
    let computed = [0, 1].map(|i| g / context["heat_capacity_J_per_K"][i].as_f64().unwrap());
    let literal = ["a_to_b", "b_to_a"].map(|k| source["rates_per_s"][k].as_f64().unwrap());
    let mut cases = Vec::new();
    for (label, [forward, reverse]) in [("stored", literal), ("derived", computed)] {
        let mut peak = 0f64;
        let mut changed = Vec::new();
        let mut count = 0;
        for (i, line) in csv.lines().skip(1).enumerate() {
            let input: Vec<f64> = line.split(',').map(|s| s.parse().unwrap()).collect();
            assert_eq!(input.len(), 3);
            assert_eq!(input[0], i as f64);
            let actual = harmony_core::exchange(20., 0., forward, reverse, input[0]).unwrap();
            let original = [input[1], input[2]];
            if actual.map(f64::to_bits) != original.map(f64::to_bits) {
                changed.push(i);
            }
            for (a, b) in actual.into_iter().zip(original) {
                peak = peak.max((a - b).abs());
            }
            count += 1;
        }
        assert_eq!(count, 31);
        assert!(peak <= 1e-12);
        cases.push(json!({"source":label,"rates_per_s":[forward,reverse],
            "reverse_bits":format!("{:016x}",reverse.to_bits()),"sample_count":count,
            "changed_seconds":changed,"peak_j":peak}));
    }
    println!("{}", json!({"profiles":cases,"scope":"diagnostic only"}));
}
