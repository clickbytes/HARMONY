use serde_json::Value;
use std::io::Write;
use std::process::{Command, Stdio};

fn refused(args: &[&str], input: &[u8], code: &str) {
    let mut child = Command::new(env!("CARGO_BIN_EXE_harmony"))
        .arg("history")
        .args(args)
        .arg("--json")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(input).unwrap();
    let output = child.wait_with_output().unwrap();
    assert_eq!(output.status.code(), Some(2));
    assert!(!output.stderr.is_empty());
    let data: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(data["error_code"], code);
    assert_eq!(data["status"], "invalid_input");
    assert!(data.get("observations").is_none());
}

#[test]
fn no_fallback_to_a_default_record() {
    for data in [
        &b""[..],
        b"{}",
        b"\xff",
        b"{\"pooled_mol\":1e-18}",
        &[32; 65537],
    ] {
        refused(&["pooled"], data, "history_input");
    }
}

#[test]
fn reject_unsupported_observers_and_off_clock_times() {
    for args in [
        &["all"][..],
        &["resolved", "--at", "12"],
        &["carry-over", "--at", "060"],
        &["pooled", "--at", "-1"],
        &["pooled", "--file", "scenario.json"],
    ] {
        refused(args, b"", "history_options");
    }
}
