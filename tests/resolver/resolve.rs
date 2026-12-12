use harmony_registry::{LOCK_SHA256_LF, resolve};
use std::collections::BTreeSet;
use std::path::Path;
use std::process::Command;

fn root() -> &'static Path {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .parent()
        .unwrap()
}

#[test]
fn candidate_sources_implementation_and_evidence_are_mandatory() {
    for case in ["thermal", "exchange"] {
        let report = resolve(root(), case, &[]).unwrap();
        let data = std::fs::read(root().join(format!("tests/knowledge/{case}.json"))).unwrap();
        let manifest: serde_json::Value = serde_json::from_slice(&data).unwrap();
        let find = |name: &str| {
            report
                .sources
                .iter()
                .find(|f| f.path == name)
                .expect("missing candidate dependency")
        };
        for item in manifest["source_refs"]
            .as_array()
            .unwrap()
            .iter()
            .chain([&manifest["implementation"]])
        {
            let pin = find(item["path"].as_str().unwrap());
            assert_eq!(pin.sha256_lf, item["sha256_lf"]);
        }
        for item in manifest["checks"]["evidence"].as_array().unwrap() {
            find(item.as_str().unwrap());
        }
    }
}

#[test]
fn plans_are_deterministic_closed_and_ordered() {
    for case in ["exchange", "thermal", "hydrogen"] {
        let first = resolve(root(), case, &[]).unwrap();
        let second = resolve(root(), case, &[]).unwrap();
        assert_eq!(
            serde_json::to_string(&first).unwrap(),
            serde_json::to_string(&second).unwrap()
        );
        assert_eq!(first.lock_sha256_lf, LOCK_SHA256_LF);
        let mut done = BTreeSet::new();
        let mut used = BTreeSet::new();
        for step in &first.plan.steps {
            assert!(
                step.dependencies
                    .values()
                    .all(|provider| done.contains(provider))
            );
            assert!(done.insert(&step.id));
            used.extend(step.files.iter());
        }
        assert_eq!(used.len(), first.sources.len());
        for source in &first.sources {
            assert!(used.contains(&source.path));
        }
        let mut values = BTreeSet::new();
        for value in &first.values {
            assert!(done.contains(&value.producer));
            assert!(!value.inputs.is_empty());
            for input in &value.inputs {
                if let Some((file, pointer)) = input.split_once('#') {
                    assert!(used.iter().any(|name| name.as_str() == file));
                    let data: serde_json::Value =
                        serde_json::from_slice(&std::fs::read(root().join(file)).unwrap()).unwrap();
                    assert!(data.pointer(pointer).is_some());
                } else if let Some(key) = input.strip_prefix("fact:") {
                    assert!(first.plan.facts.contains_key(key));
                } else {
                    assert!(values.contains(input));
                }
            }
            assert!(values.insert(&value.name));
        }
    }
}

#[test]
fn selects_a_physical_context_and_explains_rejections() {
    let thermal = resolve(root(), "thermal", &["unit=J".into()]).unwrap();
    assert_eq!(thermal.plan.facts["reference_K"], "300");
    assert_eq!(thermal.plan.rejected.len(), 1);
    assert!(thermal.plan.rejected[0].candidate.contains("amount-input"));
    assert!(thermal.plan.rejected[0].reason.contains("case="));
    let err = resolve(root(), "thermal", &["unit=mol".into()]).unwrap_err();
    assert!(err.rejected.iter().any(|r| r.reason.contains("unit=J")));
    let h = resolve(root(), "hydrogen", &["calibration=CODATA-2022".into()]).unwrap();
    assert_eq!(
        h.sources
            .iter()
            .filter(|s| s.path == "knowledge/constants/codata.json")
            .count(),
        1
    );
    assert_eq!(
        h.plan
            .steps
            .iter()
            .filter(|x| x.id.contains("codata-2022"))
            .count(),
        1
    );
    assert_eq!(h.values.last().unwrap().name, "ionization");
    assert!((h.values.last().unwrap().value - 13.59828726413642).abs() < 1e-12);
}

#[test]
fn incompatible_missing_and_unsupported_fail_closed() {
    for (name, constraints) in [
        ("other", vec![]),
        ("hydrogen", vec!["uncertainty=joint"]),
        ("thermal", vec!["reference_K=299"]),
        ("thermal", vec!["unit=J", "unit=mol"]),
        ("exchange", vec!["unit=J"]),
        ("exchange", vec!["ghost=0"]),
        ("thermal", vec!["case=exchange"]),
        ("hydrogen", vec!["n=2"]),
        ("hydrogen", vec!["calibration=CODATA-2018"]),
        ("hydrogen", vec!["unit=eV\n"]),
    ] {
        let args = constraints
            .into_iter()
            .map(String::from)
            .collect::<Vec<_>>();
        assert!(resolve(root(), name, &args).is_err(), "{name} {args:?}");
    }
}

#[test]
fn cli_fails_without_emitting_partial_results() {
    for args in [
        vec![],
        vec!["not-registered"],
        vec!["thermal", "--require", "unit=mol"],
        vec!["thermal", "--profile", "experimental"],
        vec!["hydrogen", "--require", "uncertainty=joint"],
    ] {
        let out = Command::new(env!("CARGO_BIN_EXE_harmony-resolve"))
            .args(args)
            .current_dir(root())
            .output()
            .unwrap();
        assert_eq!(out.status.code(), Some(2));
        assert!(out.stdout.is_empty());
        let err: serde_json::Value = serde_json::from_slice(&out.stderr).unwrap();
        assert!(err["error"].is_string());
        assert!(err.get("values").is_none());
    }
}
