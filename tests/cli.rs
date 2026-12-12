use serde_json::Value;
use sha2::{Digest, Sha256};
use std::fs;
use std::path::PathBuf;
use std::process::Command;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{SystemTime, UNIX_EPOCH};

const BIN: &str = env!("CARGO_BIN_EXE_harmony");
const SOURCE: &[u8] = include_bytes!("../docs/spec/exchange.json");
const THERMAL: &[u8] = include_bytes!("../docs/spec/thermal.json");

struct Consumer(PathBuf);

impl Consumer {
    fn new() -> Self {
        static N: AtomicU64 = AtomicU64::new(0);
        let dir = std::env::temp_dir().join(format!(
            "harmony consumer {} {} {}",
            std::process::id(),
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos(),
            N.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir(&dir).unwrap();
        Self(dir)
    }

    fn call(&self, args: &[&str], exit: i32) -> Value {
        let output = Command::new(BIN)
            .current_dir(&self.0)
            .args(args)
            .arg("--json")
            .output()
            .unwrap();
        assert_eq!(output.status.code(), Some(exit), "{args:?} {output:?}");
        let record: Value = serde_json::from_slice(&output.stdout).unwrap();
        assert_eq!(record["format"], "harmony.status/1-draft");
        if exit != 0 {
            assert_eq!(
                record["status"],
                match exit {
                    2 => "invalid_input",
                    3 => "io_error",
                    4 => "simulation_error",
                    _ => unreachable!(),
                }
            );
            assert!(record["error_code"].is_string() && record["message"].is_string());
            assert!(!output.stderr.is_empty());
        } else {
            assert!(output.stderr.is_empty());
        }
        record
    }

    fn run(&self, input: &[u8]) -> Value {
        fs::write(self.0.join("source file.json"), input).unwrap();
        self.call(&["run", "source file.json", "--out", "results here"], 0)
    }
}

impl Drop for Consumer {
    fn drop(&mut self) {
        if self.0.parent() == Some(std::env::temp_dir().as_path()) {
            fs::remove_dir_all(&self.0).unwrap();
        }
    }
}

#[test]
fn fresh_runs_outside_checkout_verify_each_artifact() {
    for (input, unit, expected) in [(SOURCE, "mol", 1.), (THERMAL, "J", 20.)] {
        let user = Consumer::new();
        let receipt = user.run(input);
        assert_eq!(receipt["status"], "completed");
        let dir = user.0.join("results here");
        let manifest = fs::read(dir.join("run.json")).unwrap();
        let record: Value = serde_json::from_slice(&manifest).unwrap();
        let trace = fs::read(dir.join("trace.csv")).unwrap();
        assert_eq!(receipt["run_id"], record["run_id"]);
        assert_eq!(record["unit"], unit);
        assert_eq!(record["balance_unit"], unit);
        assert_eq!(record["status"], "completed");
        assert_eq!(record["rows"], 31);
        assert_eq!(record["last_valid_s"], 30.);
        assert_eq!(
            record["trace_sha256"],
            format!("{:x}", Sha256::digest(&trace))
        );
        assert_eq!(
            record["input_sha256"],
            format!("{:x}", Sha256::digest(input))
        );
        assert_eq!(
            record["executable_sha256"],
            format!("{:x}", Sha256::digest(fs::read(BIN).unwrap()))
        );
        assert_eq!(fs::read(dir.join("scenario.json")).unwrap(), input);
        assert_eq!(fs::read(user.0.join("source file.json")).unwrap(), input);
        assert!(!dir.join("run.json.tmp").exists());
        let samples = std::str::from_utf8(&trace)
            .unwrap()
            .lines()
            .collect::<Vec<_>>();
        assert_eq!(samples[0], format!("seconds,a_{unit},b_{unit}"));
        assert_eq!(samples.len(), 32);
        for (i, row) in samples[1..].iter().enumerate() {
            let values = row
                .split(',')
                .map(|x| x.parse::<f64>().unwrap())
                .collect::<Vec<_>>();
            assert_eq!(values.len(), 3);
            assert_eq!(values[0], i as f64);
            assert!((values[1] + values[2] - expected).abs() < 1e-13);
        }
        let status = user.call(&["validate", "source file.json"], 0);
        assert_eq!(status["status"], "valid");
        assert_eq!(status["rows"], 31);
        let verified = user.call(
            &["verify", "results here", "--input", "source file.json"],
            0,
        );
        assert_eq!(verified["status"], "verified");
        assert_eq!(verified["run_id"], receipt["run_id"]);
        user.call(&["run", "source file.json", "--out", "results here"], 3);
        assert_eq!(fs::read(dir.join("run.json")).unwrap(), manifest);
        assert_eq!(fs::read(dir.join("trace.csv")).unwrap(), trace);
    }
}

#[test]
fn errors_precede_output_reservation() {
    let user = Consumer::new();
    let args = ["run", "bad.json", "--out", "nested/run"];
    user.call(&args, 3);
    for input in [
        include_str!("fixtures/invalid/duplicate.json"),
        include_str!("fixtures/invalid/missing-unit.json"),
        include_str!("fixtures/invalid/unknown.json"),
        include_str!("fixtures/invalid/domain.json"),
        include_str!("fixtures/invalid/unit.json"),
        include_str!("fixtures/invalid/underflow.json"),
        r#"{"format": "unfinished"#,
    ] {
        fs::write(user.0.join("bad.json"), input).unwrap();
        user.call(&args, 2);
        assert!(!user.0.join("nested").exists());
    }
    for args in [
        &["run", "bad.json"][..],
        &["validate", "bad.json", "--json"],
        &["bogus"],
        &[],
    ] {
        user.call(args, 2);
    }
}

#[test]
fn partial_or_modified_runs_are_never_verified() {
    let user = Consumer::new();
    user.run(SOURCE);
    let verify = ["verify", "results here"];
    let dir = user.0.join("results here");
    let marker = dir.join("run.json");
    let csv = dir.join("trace.csv");
    let snapshot = dir.join("scenario.json");
    let manifest = fs::read_to_string(&marker).unwrap();
    let original = fs::read(&csv).unwrap();
    fs::rename(&marker, dir.join("run.json.tmp")).unwrap();
    user.call(&verify, 4);
    fs::rename(dir.join("run.json.tmp"), &marker).unwrap();
    for new in [
        original[..original.len() / 2].to_vec(),
        [&original[..], b"X"].concat(),
        vec![],
    ] {
        fs::write(&csv, new).unwrap();
        user.call(&verify, 4);
    }
    fs::write(&csv, &original).unwrap();
    for bad in [
        manifest.replace("\"completed\"", "\"failed\""),
        manifest.replace("\"rows\": 31", "\"rows\": 32"),
        manifest.replace("\"mol\"", "\"J\""),
        manifest.replacen('{', "{\"rows\":31,", 1),
        manifest.replacen('{', "{\"extra\":true,", 1),
        "[]".into(),
    ] {
        assert_ne!(bad, manifest);
        fs::write(&marker, bad).unwrap();
        user.call(&verify, 4);
    }
    fs::write(&marker, &manifest).unwrap();
    fs::write(&snapshot, THERMAL).unwrap();
    user.call(&verify, 4);
    fs::write(&snapshot, SOURCE).unwrap();
    fs::write(user.0.join("source file.json"), THERMAL).unwrap();
    user.call(
        &["verify", "results here", "--input", "source file.json"],
        4,
    );
    user.call(&verify, 0);
}

#[test]
fn no_overwrite_even_for_concurrent_callers() {
    let user = Consumer::new();
    fs::write(user.0.join("input.json"), SOURCE).unwrap();
    let start = || {
        Command::new(BIN)
            .current_dir(&user.0)
            .args(["run", "input.json", "--out", "same", "--json"])
            .stdout(std::process::Stdio::piped())
            .stderr(std::process::Stdio::piped())
            .spawn()
            .unwrap()
    };
    let first = start();
    let second = start();
    let mut exits = [first, second].map(|p| p.wait_with_output().unwrap().status.code().unwrap());
    exits.sort();
    assert_eq!(exits, [0, 3]);
    user.call(&["verify", "same"], 0);
}
