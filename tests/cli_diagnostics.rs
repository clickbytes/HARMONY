use serde_json::Value;
use std::process::Command;

const PAIR: &str = "knowledge/models/networks/pair.json";
const RAMP: &str = "knowledge/models/networks/ramp.json";
const UPPER: &str = "research/evidence/G15.05/upper.json";
const TABLE: &str = "research/evidence/G15.05/reference.json";

fn diagnose(args: &[&str], exit: i32) -> Value {
    let output = Command::new(env!("CARGO_BIN_EXE_harmony"))
        .arg("diagnose")
        .args(args)
        .arg("--json")
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(exit), "{args:?} {output:?}");
    assert_eq!(output.stderr.is_empty(), exit == 0);
    let doc: Value = serde_json::from_slice(&output.stdout).unwrap();
    if exit == 0 {
        assert_eq!(doc["format"], "harmony.network-diagnostics/1");
        assert_eq!(doc["observations"], 31);
        assert_eq!(doc["evaluations"], 3840);
        assert_eq!(doc["steps_per_second"], 32);
        assert_eq!(doc["stock_accuracy"]["limit_mol"], 5e-10);
        assert_eq!(doc["balance"]["limit_mol"], 2e-12);
    } else {
        assert_eq!(doc["status"], "invalid_input");
        assert!(doc.get("stock_accuracy").is_none());
    }
    doc
}

#[test]
fn three_cases_conserve_but_only_two_meet_the_stock_limit() {
    for case in [PAIR, RAMP, UPPER] {
        let doc = diagnose(&[case, "--reference", TABLE], 0);
        assert_eq!(doc["balance"]["status"], "pass");
        assert!(doc["balance"]["max_error_mol"].as_f64().unwrap() <= 2e-12);
        let stock = &doc["stock_accuracy"];
        let error = stock["max_error_mol"].as_f64().unwrap();
        if case == UPPER {
            assert_eq!(doc["gap_id"], "research:HARMONY/GAP-0002");
            assert_eq!(stock["status"], "fail");
            assert_eq!(stock["seconds"], 1);
            assert_eq!(stock["stock"], "B");
            assert!((error - 1.9339355e-8).abs() < 1e-13);
        } else {
            assert!(doc["gap_id"].is_null());
            assert_eq!(stock["status"], "pass");
            assert!(error <= 5e-10);
        }
    }
}

#[test]
fn absent_reference_is_unknown_even_for_a_known_case() {
    for case in [PAIR, UPPER] {
        for args in [
            &[case][..],
            &[case, "--reference", "target/absent-g1505.json"],
        ] {
            let doc = diagnose(args, 0);
            assert_eq!(doc["stock_accuracy"]["status"], "unknown");
            assert!(doc["stock_accuracy"]["max_error_mol"].is_null());
            assert!(doc["reference_sha256_lf"].is_null());
            assert_eq!(doc["balance"]["status"], "pass");
        }
    }
}

#[test]
fn mismatched_inputs_do_not_receive_a_verdict() {
    diagnose(&[PAIR, "--reference", RAMP], 2);
    diagnose(&["docs/spec/exchange.json", "--reference", TABLE], 2);
    diagnose(&[RAMP, "--steps-per-second", "1"], 2);
    diagnose(&[PAIR, "--reference", TABLE, "--reference", TABLE], 2);
}
