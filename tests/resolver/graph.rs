//! Synthetic in-memory graph mutations. The public loader never accepts these.
use crate::plan::Lock;
use serde_json::{Value, json};

fn fixture() -> Value {
    serde_json::from_str(include_str!("../../registry/models.lock.json")).unwrap()
}

fn run(data: Value, name: &str) -> Result<crate::Plan, crate::Failure> {
    let lock: Lock = serde_json::from_value(data).unwrap();
    lock.plan(name, &[])
}

#[test]
fn rejects_broken_edges_even_on_an_inactive_branch() {
    let mut bad = fixture();
    bad["nodes"][0]["requires"][1]["one_of"][1] = json!("knowledge:HARMONY/heat-input@9.9.9");
    assert!(
        run(bad, "exchange")
            .unwrap_err()
            .error
            .contains("unresolved")
    );
    let mut cycle = fixture();
    cycle["nodes"][3]["requires"][0] =
        json!({"capability":"pair-replay","one_of":["knowledge:HARMONY/pair-replay@0.1.0"]});
    assert!(run(cycle, "exchange").unwrap_err().error.contains("cycle"));
    let mut tag = fixture();
    tag["nodes"][0]["requires"][1]["capability"] = json!("temperature");
    assert!(
        run(tag, "exchange")
            .unwrap_err()
            .error
            .contains("wrong capability")
    );
}

#[test]
fn identity_integrity_and_profile() {
    let mut data = fixture();
    data["nodes"][2]["profile"] = json!("hypothesis");
    assert!(
        run(data.clone(), "exchange")
            .unwrap_err()
            .rejected
            .iter()
            .any(|r| r.reason.contains("hypothesis disabled"))
    );
    let thermal = run(data, "thermal").unwrap();
    assert!(
        thermal
            .rejected
            .iter()
            .any(|r| r.reason.contains("hypothesis disabled"))
    );
    let mut root = fixture();
    root["nodes"][0]["profile"] = json!("hypothesis");
    assert!(
        run(root, "thermal")
            .unwrap_err()
            .error
            .contains("hypothesis disabled")
    );
    for id in [
        "knowledge:HARMONY/amount-input@0.1.0",
        "bad",
        "knowledge:HARMONY/a@latest",
        "knowledge:HARMONY/a@00.01.02",
        "knowledge:HARMONY/a@1.2.3\n",
    ] {
        let mut malformed = fixture();
        malformed["nodes"][3]["id"] = json!(id);
        assert!(
            run(malformed, "exchange")
                .unwrap_err()
                .error
                .contains("identity")
        );
    }
    let mut data = fixture();
    data["nodes"][0]["requires"][1]["one_of"] = json!([]);
    assert!(run(data, "thermal").is_err());
    let mut data = fixture();
    data["sources"][0]["path"] = json!("../private");
    assert!(run(data, "thermal").is_err());
}

#[test]
fn backtracks_across_later_requirements_without_leaking_trial_state() {
    // Both inputs now fit locally. Only the second agrees with the late check.
    let mut data = fixture();
    data["nodes"][2]["facts"] = json!(["mode=first", "leak=forbidden"]);
    data["nodes"][3]["facts"] = json!(["mode=second", "case=thermal"]);
    data["nodes"][1]["facts"] = json!(["mode=second"]);
    data["nodes"][0]["requires"]
        .as_array_mut()
        .unwrap()
        .reverse();
    let plan = run(data, "thermal").unwrap();
    assert_eq!(plan.facts["mode"], "second");
    assert!(!plan.facts.contains_key("leak"));
    assert!(
        plan.rejected
            .iter()
            .any(|r| r.reason.contains("mode=second"))
    );
    assert!(!plan.steps.iter().any(|s| s.id.contains("amount-input")));
}

#[test]
fn exact_versions_cannot_mix() {
    let mut data = fixture();
    data["nodes"][5]["id"] = json!("knowledge:HARMONY/thermal-rate@0.2.0");
    data["nodes"][3]["requires"][1]["one_of"][0] = data["nodes"][5]["id"].clone();
    assert!(
        run(data, "thermal")
            .unwrap_err()
            .rejected
            .iter()
            .any(|r| r.reason.contains("version conflict"))
    );
}

#[test]
fn node_storage_order_cannot_change_priority() {
    let mut data = fixture();
    let expected = serde_json::to_string(&run(data.clone(), "thermal").unwrap()).unwrap();
    data["nodes"].as_array_mut().unwrap().reverse();
    assert_eq!(
        expected,
        serde_json::to_string(&run(data, "thermal").unwrap()).unwrap()
    );
}

#[test]
fn serde_rejects_unknown_fields_and_duplicate_keys() {
    let mut data = fixture();
    data["nodes"][1]["command"] = json!("inert");
    assert!(serde_json::from_value::<Lock>(data).is_err());
    let text = include_str!("../../registry/models.lock.json");
    let duplicate = text.replacen(
        "\"format\":",
        "\"format\":\"harmony.models/1\",\"format\":",
        1,
    );
    assert!(serde_json::from_str::<Lock>(&duplicate).is_err());
}
