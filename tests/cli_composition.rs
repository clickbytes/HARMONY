//! Public composition contracts. Compare against Decimal in the G15.02 replay.
use serde_json::Value;
use std::process::Command;

fn call(args: &[&str], code: i32) -> Vec<u8> {
    let output = Command::new(env!("CARGO_BIN_EXE_harmony"))
        .args(args)
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(code), "{args:?} {output:?}");
    assert_eq!(output.stderr.is_empty(), code == 0);
    output.stdout
}

#[test]
fn metered_run_has_one_internal_transfer_per_law_and_observation() {
    let raw = call(&["compose", "metered"], 0);
    assert_eq!(
        raw,
        call(&["compose", "metered", "--root", ".", "--json"], 0)
    );
    let report: Value = serde_json::from_slice(&raw).unwrap();
    assert_eq!(report["format"], "harmony.composition/1");
    assert_eq!(report["registry_input"], "exchange");
    assert_eq!(report["registry_endpoint_comparison"], false);
    assert_eq!(report["scalar_comparison"], false);
    assert_eq!(report["prescribed_mol_per_s"], 0.01);
    let samples = report["samples"].as_array().unwrap();
    assert_eq!(samples.len(), 31);
    for (t, row) in samples.iter().enumerate() {
        let ledger = row["postings"].as_array().unwrap();
        assert_eq!(row["seconds"], t);
        assert!(row["kelvin"].is_null());
        assert_eq!(ledger.len(), 2);
        assert_eq!(ledger[0]["law"], "harmony.exchange/1");
        assert_eq!(ledger[1]["law"], "harmony.meter/1");
        for entry in ledger {
            let changes = &entry["changes"];
            assert_eq!(changes[0].as_f64().unwrap(), -changes[1].as_f64().unwrap());
        }
        let meter = ledger[1]["changes"][1].as_f64().unwrap();
        assert!((meter - 0.01 * t as f64).abs() <= 2e-12);
        let b = row["stocks"][1].as_f64().unwrap();
        assert!((b - meter - ledger[0]["changes"][1].as_f64().unwrap()).abs() <= 2e-12);
        assert!((row["stocks"][0].as_f64().unwrap() + b - 1.).abs() <= 2e-12);
    }
    let b = samples[30]["stocks"][1].as_f64().unwrap();
    assert!((b - 0.8 * (1. - (-6.0_f64).exp())).abs() <= 2e-12);
}

#[test]
fn unforced_cases_have_no_meter_and_only_heat_has_temperatures() {
    for case in ["exchange", "thermal"] {
        let report: Value = serde_json::from_slice(&call(&["compose", case, "--json"], 0)).unwrap();
        assert_eq!(report["registry_input"], case);
        assert_eq!(report["scalar_comparison"], true);
        assert_eq!(report["registry_endpoint_comparison"], false);
        assert!(report["prescribed_mol_per_s"].is_null());
        assert_eq!(report["samples"].as_array().unwrap().len(), 31);
        for row in report["samples"].as_array().unwrap() {
            assert_eq!(row["postings"].as_array().unwrap().len(), 1);
            assert_eq!(row["postings"][0]["law"], "harmony.exchange/1");
            assert_eq!(row["kelvin"].is_array(), case == "thermal");
        }
    }
}

#[test]
fn composition_refuses_bad_sources_and_ambiguous_controls_without_partial_results() {
    for args in [
        &["compose"][..],
        &["compose", "unknown"],
        &["compose", "metered", "metered"],
        &["compose", "thermal", "--meter", "0.01"],
        &["compose", "exchange", "--steps-per-second", "32"],
        &["compose", "metered", "--out", "archive"],
        &["compose", "metered", "--root"],
        &["compose", "metered", "--root", "Cargo.toml"],
    ] {
        assert!(call(args, 2).is_empty());
        let json = [args, &["--json"]].concat();
        let err: Value = serde_json::from_slice(&call(&json, 2)).unwrap();
        assert_eq!(err["status"], "invalid_input");
        assert!(err.get("samples").is_none());
    }
}
