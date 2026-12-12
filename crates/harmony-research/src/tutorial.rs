use crate::sha256;
use serde_json::{Value, json};

const EXAMPLE: &str = "f2027bea3bcf93fdd55fc9568590dd5553d354b1979c8c379d96c2ed14ac9a49";
const DIRECTORY: &str = "aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473";

/// Import only the immutable, local-only quantitative tutorial, never a live event.
pub fn tutorial(snapshot: &str, directory: &str) -> Result<Value, &'static str> {
    if sha256(snapshot.replace("\r\n", "\n").as_bytes()) != EXAMPLE
        || sha256(directory.replace("\r\n", "\n").as_bytes()) != DIRECTORY
    {
        return Err("unreviewed snapshot or directory");
    }
    let doc: Value = serde_json::from_str(snapshot).map_err(|_| "invalid tutorial")?;
    let projects: Value = serde_json::from_str(directory).map_err(|_| "invalid directory")?;
    let route = &doc["routing"];
    let mut ids = std::collections::BTreeSet::new();
    for p in projects["projects"].as_array().ok_or("missing directory")? {
        let id = p["id"].as_str().ok_or("missing project")?;
        if !ids.insert(id) {
            return Err("duplicate project");
        }
    }
    let primary = route["primary"].as_str().ok_or("missing primary")?;
    let mut names = std::collections::BTreeSet::from([primary]);
    for adviser in route["advisers"].as_array().ok_or("missing advisers")? {
        if !names.insert(adviser.as_str().ok_or("invalid adviser")?) {
            return Err("duplicate recipient");
        }
    }
    if !names.is_subset(&ids)
        || names.contains("GERG")
        || !projects["projects"].as_array().unwrap().iter().any(|p| {
            p["id"] == primary
                && p["categories"]
                    .as_array()
                    .is_some_and(|cats| cats.contains(&doc["category"]))
        })
    {
        return Err("invalid suggested route");
    }
    let fixture = &doc["fixture"];
    let f = |name: &str| fixture[name].as_f64().ok_or("missing parameter");
    let t = f("time_s")?;
    let endpoint = |k: f64| (-k * t).exp();
    let lower_bound = |slow, fast| (endpoint(slow) - endpoint(fast)).abs() / 2.;
    let initial = f("initial_a_mol")?;
    let slow = f("slow_per_s")?;
    let bound = initial * lower_bound(slow, f("fast_per_s")?);
    if initial * lower_bound(slow, slow) != 0. {
        return Err("equal-rate control failed");
    }
    let c = &doc["comparison"];
    if doc["format"] != "harmony.gap/1-draft.2"
        || doc["namespace"] != "example"
        || doc["origin"] != "HARMONY"
        || doc["id"] != "GAP-0001"
        || doc["disclosure"]["mode"] != "local_only"
        || c["unit"] != "mol"
        || c["operator"] != "<="
        || c["limit"] != 0.01
        || (bound - c["value"].as_f64().ok_or("missing comparison")?).abs() > 1e-14
    {
        return Err("incompatible tutorial comparison");
    }
    Ok(
        json!({"gap_id":"example:HARMONY/GAP-0001","status":"triaged","disclosure":"local_only",
        "bound_mol":bound,"limit_mol":0.01,"excludes_common_point":bound>0.01,
        "transmission_authorized":false,"live_count":0}),
    )
}
