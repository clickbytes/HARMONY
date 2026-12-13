//! Public CLI controls. The high-precision comparison lives in the G15.01 replay.
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::fs;
use std::path::PathBuf;
use std::process::Command;

const RAMP: &str = include_str!("../knowledge/models/networks/ramp.json");
const PAIR: &str = include_str!("../knowledge/models/networks/pair.json");

struct Case(PathBuf);

impl Case {
    fn new(name: &str) -> Self {
        let path =
            std::env::temp_dir().join(format!("harmony network {name} {}", std::process::id()));
        fs::create_dir(&path).unwrap();
        Self(path)
    }

    fn call(&self, input: &str, args: &[&str], exit: i32) -> Vec<u8> {
        fs::write(self.0.join("case.json"), input).unwrap();
        let out = Command::new(env!("CARGO_BIN_EXE_harmony"))
            .current_dir(&self.0)
            .args(args)
            .output()
            .unwrap();
        assert_eq!(out.status.code(), Some(exit), "{args:?} {out:?}");
        assert_eq!(out.stderr.is_empty(), exit == 0);
        assert_eq!(fs::read_dir(&self.0).unwrap().count(), 1);
        assert_eq!(fs::read_to_string(self.0.join("case.json")).unwrap(), input);
        if exit != 0 && args.contains(&"--json") {
            let error: Value = serde_json::from_slice(&out.stdout).unwrap();
            assert_eq!(error["format"], "harmony.status/1-draft");
            assert_eq!(error["status"], "invalid_input");
        }
        out.stdout
    }
}

impl Drop for Case {
    fn drop(&mut self) {
        let _ = fs::remove_file(self.0.join("case.json"));
        let _ = fs::remove_dir(&self.0);
    }
}

const VALIDATE: &[&str] = &["validate", "case.json", "--json"];
const RUN: &[&str] = &["run", "case.json", "--steps-per-second", "32", "--json"];

#[test]
fn routes_by_format_and_preserves_input_identity() {
    let case = Case::new("dispatch");
    for (input, id, total) in [(RAMP, "ramp", 1.75), (PAIR, "pair", 1.0)] {
        let receipt: Value = serde_json::from_slice(&case.call(input, VALIDATE, 0)).unwrap();
        assert_eq!(receipt["format"], "harmony.network-validation/1");
        assert_eq!(receipt["id"], id);
        assert_eq!(receipt["rows"], 31);
        assert_eq!(receipt["end_s"], 30);
        assert_eq!(receipt["unit"], "mol");
        let bytes = case.call(input, RUN, 0);
        assert_eq!(bytes, case.call(input, &RUN[..4], 0));
        let result: Value = serde_json::from_slice(&bytes).unwrap();
        assert_eq!(result["format"], "harmony.network-comparison/1");
        assert_eq!(
            result["input_sha256"],
            format!("{:x}", Sha256::digest(input))
        );
        let trajectory = &result["trajectory"];
        assert_eq!(trajectory["id"], id);
        assert_eq!(trajectory["evaluations"], 3840);
        let rows = trajectory["samples"].as_array().unwrap();
        assert_eq!(rows.len(), 31);
        assert!((rows[30]["total_mol"].as_f64().unwrap() - total).abs() <= 2e-12);
    }
    let text = case.call(RAMP, &VALIDATE[..2], 0);
    assert!(String::from_utf8(text).unwrap().contains("valid ramp"));
}

#[test]
fn rejects_ambiguous_documents_and_preserves_numeric_tokens() {
    let case = Case::new("parser");
    for input in [
        RAMP.replace("network/1", "network/2"),
        RAMP.replace("network/1", "scenario/1-draft"),
        RAMP.replacen('{', r#"{"format":"harmony.network/1","#, 1),
        RAMP.replacen('{', r#"{"format":"harmony.scenario/1-draft","#, 1),
        RAMP.replace("0.15", r#"0.15,"a_to_b":0.2"#),
        RAMP.replace("0.15", "1e-500"),
        RAMP.replace("0.15", "1e500"),
        RAMP.replace("\"mol\"", "\"J\""),
        RAMP.replace("0.001", "-0.001"),
        format!("[{RAMP}]"),
        format!("{RAMP}{}", " ".repeat(65537)),
    ] {
        case.call(&input, VALIDATE, 2);
        case.call(&input, RUN, 2);
    }
}

#[test]
fn rejects_mixed_modes_and_unreviewed_resolutions_without_writing() {
    let case = Case::new("modes");
    for input in [
        include_str!("../docs/spec/exchange.json"),
        include_str!("../docs/spec/thermal.json"),
    ] {
        case.call(input, RUN, 2);
    }
    case.call(RAMP, &["run", "case.json", "--out", "archive", "--json"], 2);
    case.call(RAMP, &[RUN, &["--out", "archive"]].concat(), 2);
    case.call(RAMP, &[RUN, &["--json"]].concat(), 2);
    for step in ["0", "3", "64", "-1", "1.5", "+1", "01", "4294967296"] {
        case.call(
            RAMP,
            &["run", "case.json", "--steps-per-second", step, "--json"],
            2,
        );
    }
    assert!(case.call(RAMP, &["run", "case.json"], 2).is_empty());
}
