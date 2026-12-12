//! Offline resolution of a small, reviewed HARMONY lock and its fixed controls.
#![forbid(unsafe_code)]

mod evaluate;
mod plan;

pub use evaluate::Value;
pub use plan::{Failure, Plan, Rejection, Source, Step};
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};
use std::io::Read;
use std::path::Path;

pub const LOCK_SHA256_LF: &str = "73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374";
const LOCK_FILE: &str = "registry/models.lock.json";
const MAX_BYTES: u64 = 1 << 20;

#[derive(Debug, Serialize)]
pub struct Report {
    pub format: &'static str,
    pub target: String,
    pub profile: &'static str,
    pub lock_sha256_lf: &'static str,
    pub plan: Plan,
    pub sources: Vec<Source>,
    pub values: Vec<Value>,
}

#[cfg(test)]
#[path = "../../../tests/resolver/graph.rs"]
mod graph_tests;

/// File names come only from the lock whose digest is part of this binary.
/// Treat the caller-selected checkout as stable throughout a read.
fn read(root: &Path, name: &str, expected: &str) -> Result<String, String> {
    let path = root.join(name);
    let canonical = path
        .canonicalize()
        .map_err(|_| format!("missing source {name}"))?;
    if canonical != path || !canonical.is_file() {
        return Err(format!("indirect or non-file source {name}"));
    }
    let mut text = String::new();
    std::fs::File::open(canonical)
        .and_then(|f| f.take(MAX_BYTES + 1).read_to_string(&mut text))
        .map_err(|_| format!("unreadable source {name}"))?;
    if text.len() as u64 > MAX_BYTES {
        return Err(format!("oversized source {name}"));
    }
    let text = text.replace("\r\n", "\n");
    let actual = format!("{:x}", Sha256::digest(text.as_bytes()));
    if actual != expected {
        return Err(format!(
            "stale source {name}: expected {expected}, found {actual}"
        ));
    }
    Ok(text)
}

/// Resolve the plan first, then verify every selected source exactly once.
/// A stale selected artifact fails the request instead of triggering fallback.
/// All data for evaluation come from these retained, digest-checked bytes.
pub fn resolve(root: &Path, target: &str, constraints: &[String]) -> Result<Report, Failure> {
    let root = root
        .canonicalize()
        .map_err(|_| "missing checkout root".to_owned())?;
    let text = read(&root, LOCK_FILE, LOCK_SHA256_LF)?;
    let lock: plan::Lock =
        serde_json::from_str(&text).map_err(|e| format!("invalid registry: {e}"))?;
    let plan = lock.plan(target, constraints)?;
    let result = (|| {
        let needed: BTreeSet<_> = plan.steps.iter().flat_map(|s| s.files.iter()).collect();
        let mut files = BTreeMap::new();
        let mut sources = Vec::new();
        for src in lock.sources.iter().filter(|s| needed.contains(&s.path)) {
            files.insert(src.path.clone(), read(&root, &src.path, &src.sha256_lf)?);
            sources.push(src.clone());
        }
        let values = evaluate::run(target, &plan, &files)?;
        Ok::<_, String>((sources, values))
    })();
    let (sources, values) = match result {
        Ok(result) => result,
        Err(error) => {
            return Err(Failure {
                error,
                rejected: plan.rejected,
            });
        }
    };
    Ok(Report {
        format: "harmony.resolution/1",
        target: target.into(),
        profile: "reference",
        lock_sha256_lf: LOCK_SHA256_LF,
        plan,
        sources,
        values,
    })
}
