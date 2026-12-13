//! Read-only, version-bound replay planning for the reviewed consumer table.
#![forbid(unsafe_code)]
use harmony_research::sha256;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Read;
use std::path::Path;

pub const INDEX: &str = "registry/consumers.json";
pub const PIN: &str = "6ef6feed179047989d2c04662058ea77c77749df286aa9a6dd8c786c9c8f07a9";
pub const MAX_NOTICE: usize = 32768;
const MAX_FILE: u64 = 2 << 20;
type Result<T> = std::result::Result<T, &'static str>;

#[derive(Debug, Deserialize, Serialize, Clone, Copy, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Role {
    Artifact,
    Context,
    Calibration,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Source {
    role: Role,
    sha256_lf: String,
}

#[derive(Deserialize)]
#[serde(rename_all = "snake_case")]
enum Kind {
    Binding,
    Run,
    Conclusion,
    Display,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Record {
    id: String,
    kind: Kind,
    alternatives: Vec<Vec<String>>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Registry {
    format: String,
    revision: String,
    sources: BTreeMap<String, Source>,
    records: Vec<Record>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Withdrawal {
    path: String,
    sha256_lf: String,
    reason: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Notice {
    registry_sha256_lf: String,
    withdrawals: Vec<Withdrawal>,
}

#[derive(Debug, Serialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Condition {
    Withdrawn,
    Changed,
    Unavailable,
}

#[derive(Debug, Serialize)]
pub struct Change {
    pub role: Role,
    pub expected_sha256_lf: String,
    pub observed_sha256_lf: Option<String>,
    pub condition: Condition,
    // Preserve an explicit notice even when the file is also changed or missing.
    pub withdrawal_reason: Option<String>,
}

#[derive(Debug, Serialize, PartialEq, Eq)]
pub struct Impact {
    pub blocking_parents: BTreeSet<String>,
    pub causes: BTreeSet<String>,
    /// Zero-based sufficient groups which are still intact.
    pub surviving_groups: Vec<usize>,
}

#[derive(Serialize, Debug, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum Action {
    Replay,
    RebuildDisplay,
    Review,
}

#[derive(Debug, Serialize, PartialEq, Eq)]
pub struct Pending {
    pub id: String,
    pub action: Action,
    pub target: String,
    pub causes: BTreeSet<String>,
    pub after: BTreeSet<String>,
}

#[derive(Debug, Serialize)]
pub struct Report {
    pub format: &'static str,
    pub revision: String,
    pub registry_sha256_lf: &'static str,
    pub sources_checked: usize,
    pub records_checked: usize,
    pub changes: BTreeMap<String, Change>,
    pub stale: BTreeMap<String, Impact>,
    pub retained: BTreeMap<String, Impact>,
    pub pending: Vec<Pending>,
}

// Only the fixed registry and its authenticated file names reach this reader.
// The caller chooses a stable checkout root. Do not follow indirect members.
fn read(root: &Path, path: &str) -> Option<String> {
    let mut file = root.to_path_buf();
    for part in path.split('/') {
        if part.is_empty() || matches!(part, "." | "..") || part.contains(['\\', ':']) {
            return None;
        }
        file.push(part);
        let meta = fs::symlink_metadata(&file).ok()?;
        if meta.is_symlink() {
            return None;
        }
        #[cfg(windows)]
        {
            use std::os::windows::fs::MetadataExt;
            if meta.file_attributes() & 0x400 != 0 {
                return None;
            }
        }
    }
    if !file.is_file() || file.canonicalize().ok()? != file {
        return None;
    }
    let mut data = String::new();
    fs::File::open(&file)
        .ok()?
        .take(MAX_FILE + 1)
        .read_to_string(&mut data)
        .ok()?;
    (data.len() as u64 <= MAX_FILE).then(|| data.replace("\r\n", "\n"))
}

fn withdrawals(data: &[u8], registry: &Registry) -> Result<BTreeMap<String, String>> {
    if data.len() > MAX_NOTICE {
        return Err("notice too large");
    }
    // Struct deserializers also accept positional tuples. Require JSON objects
    // and deserialize the original bytes again to reject duplicate fields.
    let shape: serde_json::Value = serde_json::from_slice(data).map_err(|_| "invalid JSON")?;
    if !shape
        .get("withdrawals")
        .and_then(|v| v.as_array())
        .is_some_and(|items| items.iter().all(|v| v.is_object()))
    {
        return Err("expected withdrawal objects");
    }
    let notice: Notice = serde_json::from_slice(data).map_err(|_| "unexpected notice fields")?;
    if notice.registry_sha256_lf != PIN
        || notice.withdrawals.is_empty()
        || notice.withdrawals.len() > registry.sources.len()
    {
        return Err("stale registry or invalid withdrawal count");
    }
    let mut result = BTreeMap::new();
    for w in notice.withdrawals {
        let source = registry.sources.get(&w.path).ok_or("unknown source")?;
        if source.sha256_lf != w.sha256_lf {
            return Err("wrong source revision");
        }
        if !(1..=160).contains(&w.reason.len())
            || w.reason.trim() != w.reason
            || !w.reason.bytes().all(|v| v == b' ' || v.is_ascii_graphic())
        {
            return Err("invalid reason");
        }
        if result.insert(w.path, w.reason).is_some() {
            return Err("duplicate withdrawal");
        }
    }
    Ok(result)
}

/// A snapshot cannot change during analysis. Obtain a fresh one for a new check.
pub struct Snapshot {
    registry: Registry,
    observed: BTreeMap<String, Option<String>>,
}

impl Snapshot {
    pub fn scan(root: &Path) -> Result<Self> {
        let root = root.canonicalize().map_err(|_| "missing checkout")?;
        let data = read(&root, INDEX).ok_or("unavailable consumer table")?;
        if sha256(data.as_bytes()) != PIN {
            return Err("unreviewed consumer table");
        }
        let registry: Registry = serde_json::from_str(&data).map_err(|_| "bad registry")?;
        if registry.format != "harmony.consumers/1" {
            return Err("wrong format");
        }
        // Every member is earlier in the table. Reject unresolved, forward and
        // cyclic references, even in a currently unused alternative.
        let mut known: BTreeSet<_> = registry.sources.keys().collect();
        for row in &registry.records {
            if row.alternatives.is_empty()
                || row
                    .alternatives
                    .iter()
                    .any(|g| g.is_empty() || g.iter().any(|p| !known.contains(p)))
                || !known.insert(&row.id)
            {
                return Err("invalid support graph");
            }
        }
        let observed = registry
            .sources
            .keys()
            .map(|name| {
                (
                    name.clone(),
                    read(&root, name).map(|s| sha256(s.as_bytes())),
                )
            })
            .collect();
        Ok(Self { registry, observed })
    }

    /// Plan only. Never change the inventory, accepted state or local evidence.
    pub fn plan(&self, notice: Option<&[u8]>) -> Result<Report> {
        let reg = &self.registry;
        let mut notices = match notice {
            Some(data) => withdrawals(data, reg)?,
            None => BTreeMap::new(),
        };
        let mut changes = BTreeMap::new();
        for (path, source) in &reg.sources {
            let withdrawal_reason = notices.remove(path);
            let observed = &self.observed[path];
            let condition = match observed {
                None => Condition::Unavailable,
                Some(digest) if digest != &source.sha256_lf => Condition::Changed,
                Some(_) if withdrawal_reason.is_some() => Condition::Withdrawn,
                _ => continue,
            };
            changes.insert(
                path.clone(),
                Change {
                    role: source.role,
                    expected_sha256_lf: source.sha256_lf.clone(),
                    observed_sha256_lf: observed.clone(),
                    condition,
                    withdrawal_reason,
                },
            );
        }
        // Bind tasks to the whole incident, not merely a mutable target name.
        let key = sha256(&serde_json::to_vec(&(PIN, &changes)).map_err(|_| "incident encoding")?);
        let mut stale: BTreeMap<String, Impact> = BTreeMap::new();
        let mut retained = BTreeMap::new();
        let mut pending = Vec::new();
        let mut upstream: BTreeMap<String, BTreeSet<String>> = BTreeMap::new();
        for row in &reg.records {
            let mut lost = BTreeSet::new();
            let mut causes = BTreeSet::new();
            let mut after = BTreeSet::new();
            let mut surviving_groups = Vec::new();
            for (i, group) in row.alternatives.iter().enumerate() {
                let mut supported = true;
                for name in group {
                    if changes.contains_key(name) {
                        causes.insert(name.clone());
                    } else if let Some(prior) = stale.get(name) {
                        causes.extend(prior.causes.iter().cloned());
                        after.extend(upstream[name].iter().cloned());
                    } else {
                        continue;
                    }
                    lost.insert(name.clone());
                    supported = false;
                }
                if supported {
                    surviving_groups.push(i);
                }
            }
            if lost.is_empty() {
                continue;
            }
            let impact = Impact {
                blocking_parents: lost,
                causes,
                surviving_groups,
            };
            if !impact.surviving_groups.is_empty() {
                retained.insert(row.id.clone(), impact);
                continue;
            }
            let action = match row.kind {
                Kind::Run => Some(Action::Replay),
                Kind::Conclusion => Some(Action::Review),
                Kind::Display => Some(Action::RebuildDisplay),
                Kind::Binding => None,
            };
            let wait_for = if let Some(action) = action {
                let id = format!("pending:{key}/{}", row.id);
                pending.push(Pending {
                    id: id.clone(),
                    action,
                    target: row.id.clone(),
                    causes: impact.causes.clone(),
                    after,
                });
                BTreeSet::from([id])
            } else {
                after
            };
            upstream.insert(row.id.clone(), wait_for);
            stale.insert(row.id.clone(), impact);
        }
        Ok(Report {
            format: "harmony.replay-plan/1",
            revision: reg.revision.clone(),
            registry_sha256_lf: PIN,
            sources_checked: reg.sources.len(),
            records_checked: reg.records.len(),
            changes,
            stale,
            retained,
            pending,
        })
    }
}
