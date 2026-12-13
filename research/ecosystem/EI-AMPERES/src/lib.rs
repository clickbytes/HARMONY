//! Scoped replay of the archived G07.02 decision and its missing-data case.
//! No filesystem path, command, grant or observation is supplied by a request.
use harmony_research::{Diagnosis, Evidence, Grant, Registry, Status, Summary, sha256};
use serde::Deserialize;
use serde_json::{Value, json};
use std::cmp::Reverse;

const GAP: &str = "research:HARMONY/GAP-0004";
const PROTOCOL: &str = include_str!("../protocol.md");
const SCORE: &str = include_str!("../../../evidence/G07.02/evaluation/score.json");
const OBS: &str = include_str!("../../../evidence/G07.03/observations.json");
const LEDGER: &str = include_str!("../events.jsonl");
const GRANTS: &str = include_str!("../grants.json");
const REQUEST: &str = include_str!("../request.json");
const LIMIT_MK: u32 = 303150;
type Result<T> = std::result::Result<T, &'static str>;

fn pin(data: &str, hash: &str) -> Result<()> {
    if sha256(data.replace("\r\n", "\n").as_bytes()) == hash {
        Ok(())
    } else {
        Err("withdrawn or changed artifact")
    }
}

fn registry(log: &str, grants: &str, protocol: &str, score: &str, obs: &str) -> Result<Summary> {
    pin(
        grants,
        "cb52a496e148c4528f64d66ff3d93216210917513966b42fc79beac0dc45ceb1",
    )?;
    let [first, second]: [Grant; 2] = serde_json::from_str(grants).map_err(|_| "invalid grants")?;
    let mut book = Evidence::default();
    let terminal = second.event_sha256.clone();
    book.register(first, protocol, score)?;
    book.register(second, protocol, obs)?;
    let history = Registry::replay(log, &book)?;
    let s = history.summary()?;
    if s.events != 2
        || s.last_sha256 != terminal
        || s.gap_id != GAP
        || s.status != Status::Triaged
        || s.diagnosis != Some(Diagnosis::MissingData)
        || s.disposition.is_some()
        || !s.decisions.is_empty()
        || history.preview().is_ok()
    {
        return Err("unreviewed or incomplete gap");
    }
    Ok(s)
}

/// Bounds on the maximum of the same sampled observable in mK.
/// No conversion of a surface or core reading is assumed here.
pub fn interval(pair: Option<[u32; 2]>) -> Result<&'static str> {
    match pair {
        None => Ok("unknown"),
        Some([l, u]) if l > u => Err("reversed endpoints"),
        Some([_, u]) if u <= LIMIT_MK => Ok("within"),
        Some([l, _]) if l > LIMIT_MK => Ok("above"),
        Some(_) => Ok("unresolved"),
    }
}

#[derive(Deserialize)]
struct Report {
    observed: Study,
}
#[derive(Deserialize)]
struct Study {
    device_qualified: bool,
    missing: Vec<String>,
    combined: Ranking,
}
#[derive(Deserialize)]
struct Ranking {
    choice: [u32; 2],
    rows: Vec<Policy>,
}
#[derive(Deserialize)]
struct Policy {
    mw: u32,
    mv: u32,
    computational_pass: bool,
    bounds: Bounds,
}
#[derive(Deserialize)]
struct Bounds {
    hot_mk: u32,
    low_uwh: u32,
    used_uah: u32,
}

fn choose(r: &Ranking, allowance: u32) -> Option<[u32; 2]> {
    // Adding a nonnegative debit can only remove original passes.
    r.rows
        .iter()
        .filter(|x| {
            x.computational_pass
                && x.bounds
                    .hot_mk
                    .checked_add(allowance)
                    .is_some_and(|t| t <= LIMIT_MK)
        })
        .max_by_key(|x| {
            (
                x.mw,
                x.bounds.low_uwh,
                Reverse(x.bounds.used_uah),
                Reverse(x.mv),
            )
        })
        .map(|x| [x.mw, x.mv])
}
fn sensitivity(study: &Study) -> Result<Value> {
    let r = &study.combined;
    if r.rows.len() != 12
        || study.device_qualified
        || study.missing.len() != 6
        || r.choice != [9000, 3000]
        || choose(r, 0) != Some(r.choice)
    {
        return Err("not the frozen ranking");
    }
    let bound = r
        .rows
        .iter()
        .find(|x| [x.mw, x.mv] == r.choice)
        .ok_or("missing policy")?
        .bounds
        .hot_mk;
    let mut changes = Vec::new();
    let mut last = None;
    for allowance in 0..=2000 {
        let choice = choose(r, allowance);
        if last != choice {
            changes.push(json!({"from_mk":allowance,"choice":choice}));
            last = choice;
        }
    }
    Ok(
        json!({"cases":2001,"upper_mk":bound,"objective_mk":LIMIT_MK,
              "margin_mk":LIMIT_MK-bound,"changes":changes}),
    )
}

fn replay(log: &str, grants: &str, score: &str, obs: &str, request: &str) -> Result<Value> {
    let summary = registry(log, grants, PROTOCOL, score, obs)?;
    pin(
        request,
        "7a0ca19cff6fca3207c0782f36a0b6ddafbc53ab2947d358ca7cbd41eb28ba5e",
    )?;
    let packet: Value = serde_json::from_str(request).map_err(|_| "invalid request")?;
    if packet["gap"] != GAP
        || packet["candidate"]["status"] != "quarantined"
        || packet["transmitted"] != false
        || packet["response"] != Value::Null
    {
        return Err("unauthorized disposition");
    }
    let result: Report = serde_json::from_str(score).map_err(|_| "invalid score")?;
    Ok(
        json!({"gap":summary,"sensitivity":sensitivity(&result.observed)?,
              "empirical_temperature":interval(None)?,"request":packet["disposition"],
              "candidate":packet["candidate"],"transmitted":false}),
    )
}

pub fn audit() -> Result<Value> {
    replay(LEDGER, GRANTS, SCORE, OBS, REQUEST)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn exact_boundary() {
        assert_eq!(interval(None), Ok("unknown"));
        assert_eq!(interval(Some([303124, 303150])), Ok("within"));
        assert_eq!(interval(Some([303150, 303151])), Ok("unresolved"));
        assert_eq!(interval(Some([303151, 303152])), Ok("above"));
        assert!(interval(Some([303151, 303150])).is_err());
    }
    #[test]
    fn refuse_loss_or_silent_promotion() {
        let first = format!("{}\n", LEDGER.lines().next().unwrap());
        for candidate in [
            first,
            LEDGER.replace("missing_data", "numerical"),
            LEDGER.replace("codex", "other"),
            LEDGER.replace("local_only", "metadata_only"),
            LEDGER.trim_end().to_owned(),
        ] {
            assert!(replay(&candidate, GRANTS, SCORE, OBS, REQUEST).is_err());
        }
        assert!(replay(LEDGER, "[]", SCORE, OBS, REQUEST).is_err());
        assert!(registry(LEDGER, GRANTS, "other", SCORE, OBS).is_err());
        assert!(replay(LEDGER, GRANTS, "", OBS, REQUEST).is_err());
        assert!(replay(LEDGER, GRANTS, SCORE, "", REQUEST).is_err());
        for altered in [
            REQUEST.replace("false", "true"),
            REQUEST.replace("quarantined", "ready"),
            REQUEST.replace("9000", "2160"),
            REQUEST.replace("AMPERES", "unknown"),
        ] {
            assert!(replay(LEDGER, GRANTS, SCORE, OBS, &altered).is_err());
        }
    }
    #[test]
    fn margin_is_conditional() {
        let report: Report = serde_json::from_str(SCORE).unwrap();
        let r = &report.observed.combined;
        assert_eq!(choose(r, 26), Some([9000, 3000]));
        assert_eq!(choose(r, 27), Some([7000, 3000]));
        assert_eq!(choose(r, u32::MAX), None);
        assert_eq!(audit().unwrap()["candidate"]["device_qualified"], false);
    }
    #[test]
    fn global_ledger_has_no_implicit_authority() {
        let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
        let book = Evidence::local(&root).unwrap();
        assert!(Registry::replay(LEDGER, &book).is_err());
    }
}
