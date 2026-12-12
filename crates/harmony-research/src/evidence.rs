//! Trusted operator configuration is separate from events being replayed.
//! Evidence names in imported events never select a path or a command.
use crate::{
    Event, Stage,
    record::{digest, label, qualified},
    sha256,
};
use serde::Deserialize;
use std::path::{Component, Path};

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Grant {
    pub gap_id: String,
    pub stage: Stage,
    pub actor: String,
    pub evidence_id: String,
    pub evidence_sha256_lf: String,
    pub protocol_sha256_lf: String,
    /// Exact permitted event bytes, excluding the line ending.
    pub event_sha256: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Entry {
    grant: Grant,
    evidence_path: String,
    protocol_path: String,
}

#[derive(Debug, Default)]
pub struct Evidence {
    grants: Vec<Grant>,
}

fn read(root: &Path, rel: &str) -> Result<String, &'static str> {
    if rel.is_empty()
        || rel.contains([':', '\\'])
        || Path::new(rel)
            .components()
            .any(|c| !matches!(c, Component::Normal(_)))
    {
        return Err("invalid catalog path");
    }
    let file = root.join(rel);
    let canonical = file.canonicalize().map_err(|_| "missing evidence")?;
    if canonical != file
        || !canonical.starts_with(root)
        || !canonical.is_file()
        || canonical
            .metadata()
            .map_err(|_| "metadata unavailable")?
            .len()
            > 1024 * 1024
    {
        return Err("invalid evidence location or size");
    }
    std::fs::read_to_string(canonical).map_err(|_| "unreadable evidence")
}

impl Evidence {
    /// Install a separately reviewed authorization. A trusted host supplies the
    /// accepted digest and actual source bytes, never the incoming event.
    pub fn register(
        &mut self,
        grant: Grant,
        protocol: &str,
        evidence: &str,
    ) -> Result<(), &'static str> {
        if !label(&grant.evidence_id)
            || !label(&grant.actor)
            || !qualified(&grant.gap_id)
            || !digest(&grant.event_sha256)
            || self
                .grants
                .iter()
                .any(|g| g.event_sha256 == grant.event_sha256)
            || protocol.trim().is_empty()
            || evidence.trim().is_empty()
            || sha256(protocol.replace("\r\n", "\n").as_bytes()) != grant.protocol_sha256_lf
            || sha256(evidence.replace("\r\n", "\n").as_bytes()) != grant.evidence_sha256_lf
        {
            return Err("unreviewed or inconsistent source");
        }
        self.grants.push(grant);
        Ok(())
    }

    /// The CLI trusts only the catalog packaged with the executable.
    pub fn local(root: &Path) -> Result<Self, &'static str> {
        let root = root.canonicalize().map_err(|_| "missing checkout")?;
        let entries: Vec<Entry> =
            serde_json::from_str(include_str!("../../../research/gaps/catalog.json"))
                .map_err(|_| "invalid compiled catalog")?;
        let mut book = Self::default();
        for entry in entries {
            let protocol = read(&root, &entry.protocol_path)?;
            let evidence = read(&root, &entry.evidence_path)?;
            book.register(entry.grant, &protocol, &evidence)?;
        }
        Ok(book)
    }

    pub(crate) fn check(&self, event: &Event, hash: &str) -> Result<(), &'static str> {
        let ok = self.grants.iter().any(|g| {
            g.event_sha256 == hash
                && g.gap_id == event.gap_id
                && g.actor == event.actor
                && g.evidence_id == event.evidence_id
                && g.evidence_sha256_lf == event.evidence_sha256_lf
                && g.protocol_sha256_lf == event.protocol_sha256_lf
                && g.stage == event.action.stage()
        });
        if !ok {
            return Err("event or evidence lacks reviewed authorization");
        }
        Ok(())
    }
}
