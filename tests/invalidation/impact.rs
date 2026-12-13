use harmony_impact::{Action, INDEX, PIN, Snapshot};
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;

fn fixture() -> (Value, Snapshot) {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
    let book = serde_json::from_slice(&std::fs::read(root.join(INDEX)).unwrap()).unwrap();
    (book, Snapshot::scan(&root).unwrap())
}
fn notice(book: &Value, files: &[&str]) -> Vec<u8> {
    let notices: Vec<_> = files
        .iter()
        .map(|name| {
            json!({
                "path":name,"sha256_lf":book["sources"][name]["sha256_lf"],"reason":"test only"
            })
        })
        .collect();
    serde_json::to_vec(&json!({"registry_sha256_lf":PIN,"withdrawals":notices})).unwrap()
}

#[test]
fn clean_snapshot() {
    let (_, scan) = fixture();
    let result = scan.plan(None).unwrap();
    assert_eq!((result.sources_checked, result.records_checked), (82, 26));
    assert!(
        result.changes.is_empty()
            && result.pending.is_empty()
            && result.stale.is_empty()
            && result.retained.is_empty()
    );
}

#[test]
fn withdrawal_order_and_repetition() {
    let (book, scan) = fixture();
    let mut members = ["src/exchange.rs", "knowledge/constants/si.json"];
    let result = scan.plan(Some(&notice(&book, &members))).unwrap();
    members.reverse();
    let reverse = scan.plan(Some(&notice(&book, &members))).unwrap();
    assert_eq!(
        serde_json::to_vec(&result).unwrap(),
        serde_json::to_vec(&reverse).unwrap()
    );
    assert_eq!(result.pending.len(), 7);
    assert_eq!(result.retained.len(), 1);
    assert_eq!(result.stale["run:EI-0002@1"].causes.len(), 2);
    assert_eq!(result.stale["run:hydrogen@0.1.0"].causes.len(), 1);
    assert!(scan.plan(None).unwrap().changes.is_empty());
}

#[test]
fn exact_alternatives() {
    let (book, scan) = fixture();
    let id = "conclusion:EI-0001/exclude-uniform-point@1";
    let numeric = "research/evidence/G04.04/audit.json";
    let proof = "research/ecosystem/EI-0001/README.md";
    for (files, groups) in [(vec![numeric], vec![1]), (vec![proof], vec![0])] {
        let result = scan.plan(Some(&notice(&book, &files))).unwrap();
        assert_eq!(result.retained[id].surviving_groups, groups);
        assert!(result.pending.iter().all(|p| p.target != id));
    }
    for files in [
        vec![numeric, proof],
        vec!["docs/spec/feedback/gap-0001.json"],
    ] {
        let result = scan.plan(Some(&notice(&book, &files))).unwrap();
        let task = result.pending.iter().find(|p| p.target == id).unwrap();
        assert_eq!(task.action, Action::Review);
        assert_eq!(task.causes.len(), files.len());
        assert_eq!(task.after.len(), 1);
    }
}

#[test]
fn malformed_notices_cannot_repin() {
    let (book, scan) = fixture();
    let path = "knowledge/constants/codata.json";
    let raw = notice(&book, &[path]);
    let original: Value = serde_json::from_slice(&raw).unwrap();
    for (field, test) in [
        ("reason", json!("")),
        ("reason", json!("\t")),
        ("reason", json!("x".repeat(161))),
        ("reason", json!(true)),
        ("sha256_lf", json!(PIN)),
        ("path", json!("../x")),
        ("updated_sha256", json!(PIN)),
        ("reviewed", json!(true)),
    ] {
        let mut bad = original.clone();
        bad["withdrawals"][0][field] = test;
        assert!(scan.plan(Some(&serde_json::to_vec(&bad).unwrap())).is_err());
    }
    assert!(scan.plan(Some(&notice(&book, &[path, path]))).is_err());
    assert!(scan.plan(Some(&notice(&book, &[]))).is_err());
    assert!(scan.plan(Some(&raw)).is_ok());
}

// Oracle: expand every possible proof to a set of original file leaves once.
// This deliberately trades space for independence from the forward evaluation.
type Proofs<'a> = BTreeMap<&'a str, Vec<BTreeSet<&'a str>>>;
fn expand(book: &Value) -> Proofs<'_> {
    let mut rules = Proofs::new();
    for path in book["sources"].as_object().unwrap().keys() {
        rules.insert(path, vec![BTreeSet::from([path.as_str()])]);
    }
    for node in book["records"].as_array().unwrap() {
        let mut proofs = Vec::new();
        for group in node["alternatives"].as_array().unwrap() {
            let mut product = vec![BTreeSet::new()];
            for parent in group.as_array().unwrap() {
                let ways = &rules[parent.as_str().unwrap()];
                product = product
                    .iter()
                    .flat_map(|x| ways.iter().map(move |y| x | y))
                    .collect();
            }
            proofs.extend(product);
        }
        rules.insert(node["id"].as_str().unwrap(), proofs);
    }
    rules
}

#[test]
fn every_single_and_pair_matches_expanded_support() {
    let (book, scan) = fixture();
    let proofs = expand(&book);
    let paths: Vec<_> = book["sources"]
        .as_object()
        .unwrap()
        .keys()
        .map(String::as_str)
        .collect();
    let mut cases = 0;
    for (i, &first) in paths.iter().enumerate() {
        for &second in &paths[i..] {
            let removed = BTreeSet::from([first, second]);
            let raw = notice(&book, &removed.iter().copied().collect::<Vec<_>>());
            let result = scan.plan(Some(&raw)).unwrap();
            let mut queue = Vec::new();
            for node in book["records"].as_array().unwrap() {
                let id = node["id"].as_str().unwrap();
                let ways = &proofs[id];
                let kept = ways.iter().filter(|set| set.is_disjoint(&removed)).count();
                assert_eq!(result.stale.contains_key(id), kept == 0, "{id} {removed:?}");
                assert_eq!(
                    result.retained.contains_key(id),
                    kept > 0 && kept < ways.len()
                );
                if kept == 0 {
                    let lost: BTreeSet<_> = ways
                        .iter()
                        .flat_map(|x| x.intersection(&removed).map(|p| p.to_string()))
                        .collect();
                    assert_eq!(result.stale[id].causes, lost);
                    if node["kind"] != "binding" {
                        queue.push(id);
                    }
                }
            }
            assert_eq!(
                queue,
                result
                    .pending
                    .iter()
                    .map(|p| p.target.as_str())
                    .collect::<Vec<_>>()
            );
            let mut known = BTreeSet::new();
            for task in result.pending {
                assert!(task.after.is_subset(&known));
                assert_eq!(task.causes, result.stale[&task.target].causes);
                assert!(known.insert(task.id));
            }
            cases += 1;
        }
    }
    assert_eq!(cases, 3403);
}
