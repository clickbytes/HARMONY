//! Offline, single-writer gap histories. One qualified gap per JSONL file.
#![forbid(unsafe_code)]

mod evidence;
mod journal;
mod record;
mod tutorial;
pub use evidence::{Evidence, Grant};
pub use journal::{append, replay_file};
pub use record::*;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::collections::BTreeSet;
pub use tutorial::tutorial;

pub fn sha256(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

#[derive(Clone, Debug, Serialize)]
pub struct Summary {
    pub gap_id: String,
    pub status: Status,
    pub events: usize,
    pub last_sha256: String,
    pub protocol_sha256_lf: String,
    pub diagnosis: Option<Diagnosis>,
    pub severity: Severity,
    pub disposition: Option<Disposition>,
    pub decisions: Vec<String>,
}

#[derive(Debug, Default)]
pub struct Registry {
    events: Vec<Event>,
    seen: BTreeSet<String>,
    last: String,
    decisions: Vec<String>,
    pending: Option<Disposition>,
    diagnosis: Option<Diagnosis>,
    allowed_preview: bool,
    candidate: Option<String>,
    checker: Option<String>,
}

impl Registry {
    pub fn replay(log: &str, book: &Evidence) -> Result<Self, &'static str> {
        if log.len() > MAX_LEDGER || (!log.is_empty() && !log.ends_with('\n')) {
            return Err("unbounded or incomplete ledger");
        }
        let mut registry = Self::default();
        for line in log.lines() {
            registry.apply(line, book)?;
        }
        Ok(registry)
    }

    /// Validate first. A failed operation cannot update the accepted prefix.
    pub fn apply(&mut self, line: &str, book: &Evidence) -> Result<(), &'static str> {
        let e = Event::parse(line)?;
        if self.seen.contains(&e.event_id) {
            return Err("duplicate event id");
        }
        let state = self.events.last().map_or(Status::New, |p| p.to);
        if e.previous_sha256 != self.last || e.from != state {
            return Err("stale predecessor");
        }
        if let Some(prior) = self.events.last()
            && (prior.gap_id != e.gap_id
                || prior.protocol_sha256_lf != e.protocol_sha256_lf
                || e.utc_seconds < prior.utc_seconds)
        {
            return Err("conflicting gap, protocol or clock");
        }
        match (state, &e.action, e.to) {
            (Status::New, Action::Open { .. }, Status::Open)
            | (Status::Open, Action::Triage { .. }, Status::Triaged)
            | (Status::Triaged, Action::Propose { .. }, Status::Proposed)
            | (Status::Proposed | Status::Verified, Action::Return { .. }, Status::Triaged) => {}
            (
                Status::Proposed,
                Action::Verify {
                    candidate_sha256, ..
                },
                Status::Verified,
            ) => {
                if self.candidate.as_ref() == Some(&e.actor) || *candidate_sha256 != self.last {
                    return Err("independent check of the exact proposal required");
                }
            }
            (
                Status::Verified,
                Action::Review {
                    verification_sha256,
                    disposition,
                    ..
                },
                Status::Closed,
            ) => {
                if self.candidate.as_ref() == Some(&e.actor)
                    || self.checker.as_ref() == Some(&e.actor)
                    || self.pending != Some(*disposition)
                    || *verification_sha256 != self.last
                {
                    return Err("separate reviewer and matching verification required");
                }
            }
            (
                Status::Closed,
                Action::Reopen {
                    decision_sha256, ..
                },
                Status::Open,
            ) => {
                if decision_sha256 != &self.last {
                    return Err("wrong prior decision");
                }
            }
            _ => return Err("unlisted transition"),
        }
        // A verification, decision or counterexample needs its own report.
        // Earlier sources can be cited inside that report.
        if matches!(
            e.action,
            Action::Verify { .. } | Action::Review { .. } | Action::Reopen { .. }
        ) && self
            .events
            .iter()
            .any(|prior| prior.evidence_sha256_lf == e.evidence_sha256_lf)
        {
            return Err("new supporting record required");
        }
        let hash = sha256(line.as_bytes());
        book.check(&e, &hash)?;
        match &e.action {
            Action::Triage {
                diagnosis,
                route,
                disclosure,
                ..
            } => {
                self.diagnosis = Some(*diagnosis);
                self.allowed_preview =
                    *route == Route::Local && *disclosure == Disclosure::MetadataOnly;
            }
            Action::Propose { .. } => self.candidate = Some(e.actor.clone()),
            Action::Verify { disposition, .. } => {
                self.checker = Some(e.actor.clone());
                self.pending = Some(*disposition);
            }
            Action::Review { .. } => self.decisions.push(hash.clone()),
            Action::Return { .. } | Action::Reopen { .. } => {
                self.pending = None;
                self.candidate = None;
                self.checker = None;
                if e.to == Status::Open {
                    self.diagnosis = None;
                    self.allowed_preview = false;
                }
            }
            Action::Open { .. } => {}
        }
        self.last = hash;
        self.seen.insert(e.event_id.clone());
        self.events.push(e);
        Ok(())
    }

    pub fn events(&self) -> &[Event] {
        &self.events
    }

    pub fn summary(&self) -> Result<Summary, &'static str> {
        let latest = self.events.last().ok_or("empty ledger")?;
        let Action::Open { severity, .. } = self.events[0].action else {
            return Err("missing opening");
        };
        Ok(Summary {
            gap_id: latest.gap_id.clone(),
            status: latest.to,
            events: self.events.len(),
            last_sha256: self.last.clone(),
            protocol_sha256_lf: latest.protocol_sha256_lf.clone(),
            diagnosis: self.diagnosis,
            severity,
            disposition: if latest.to == Status::Closed {
                self.pending
            } else {
                None
            },
            decisions: self.decisions.clone(),
        })
    }

    /// Deliberately excludes event text, attachments, subjects and filesystem paths.
    pub fn preview(&self) -> Result<serde_json::Value, &'static str> {
        let s = self.summary()?;
        if !self.allowed_preview
            || s.status != Status::Triaged
            || !s.gap_id.starts_with("research:")
        {
            return Err("metadata preview not permitted");
        }
        Ok(
            serde_json::json!({"gap_id":s.gap_id,"status":s.status,"diagnosis":s.diagnosis,
                              "severity":s.severity,"transmission_authorized":false}),
        )
    }
}
