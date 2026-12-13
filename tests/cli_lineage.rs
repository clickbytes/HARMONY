use serde_json::{Value, json};
use std::process::Command;

fn trace(args: &[&str], code: i32) -> Value {
    let output = Command::new(env!("CARGO_BIN_EXE_harmony"))
        .arg("trace")
        .args(args)
        .arg("--json")
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(code), "{args:?} {output:?}");
    assert_eq!(output.stderr.is_empty(), code == 0);
    let doc: Value = serde_json::from_slice(&output.stdout).unwrap();
    if code == 0 {
        assert_eq!(doc["format"], "harmony.lineage/1");
        assert_eq!(doc["independent_prediction"], false);
    } else {
        assert_eq!(doc["status"], "invalid_input");
        assert!(doc.get("result").is_none());
    }
    doc
}

#[test]
fn reference_origins_and_synthetic_binding() {
    let h = trace(&["hartree"], 0);
    assert_eq!(h["nodes"]["alpha"]["origin"], "measurement_adjustment");
    assert_eq!(h["nodes"]["m_e"]["source"], "CODATA-2022");
    assert_eq!(h["nodes"]["c"]["origin"], "definition");
    assert_eq!(h["result"]["unit"], "J");
    assert!((h["result"]["value"].as_f64().unwrap() / 4.359744722158896e-18 - 1.).abs() < 2e-15);
    let d = trace(&["diffusion", "--root", "."], 0);
    assert_eq!(d["binding"]["graph_numerical_inputs"], 0);
    assert_eq!(
        d["binding"]["required_conditions"]
            .as_array()
            .unwrap()
            .len(),
        3
    );
    assert_eq!(d["binding"]["assumptions"].as_array().unwrap().len(), 4);
    assert_eq!(d["nodes"]["rms_nm"]["origin"], "synthetic");
    assert!(d["nodes"]["diffusivity_um2_per_s"]["u"].is_null());
    assert_eq!(d["result"]["unit"], "s");
    assert!((d["result"]["value"].as_f64().unwrap() - 0.002).abs() <= 1e-16);
}

#[test]
fn no_substitute_for_any_missing_premise() {
    for (case, n) in [("hartree", 3), ("diffusion", 11)] {
        let doc = trace(&[case], 0);
        let ids = doc["required"].as_array().unwrap();
        assert_eq!(ids.len(), n);
        assert_eq!(doc["status"], "derived");
        for id in ids {
            let name = id.as_str().unwrap();
            let missing = trace(&[case, "--without", name], 0);
            assert_eq!(missing["status"], "unresolved");
            assert_eq!(missing["missing"], json!([id]));
            assert!(!missing["provided"].as_array().unwrap().contains(id));
            assert!(missing["nodes"].get(name).is_none());
            assert_eq!(missing["result"], Value::Null);
        }
    }
}

#[test]
fn selection_can_leak_a_target_without_evaluation_inputs() {
    for (name, selected) in [
        ("alpha-pair", json!(["alpha", "tab_p"])),
        ("alpha-copy", json!(["alpha"])),
    ] {
        let doc = trace(&[name], 0);
        assert_eq!(doc["path"]["online"], json!([]));
        assert_eq!(doc["path"]["selection"], selected);
        assert_eq!(doc["target_leakage"], true);
        assert_eq!(doc["status"], "isolated");
        assert_eq!(doc["result"], Value::Null);
    }
}

#[test]
fn no_candidate_promotion_or_ambiguous_request() {
    for args in [
        &["alpha-pair", "--without", "alpha"][..],
        &["alpha-copy", "--predict"],
        &["hartree", "--without", "other"],
        &["diffusion", "--without", "rms_nm", "--without", "rms_nm"],
        &["unknown"],
        &["hartree", "--root", "Cargo.toml"],
        &["diffusion", "--root"],
        &["diffusion", "--json"],
    ] {
        trace(args, 2);
    }
}
