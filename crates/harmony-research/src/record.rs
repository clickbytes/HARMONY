//! A gap, a task and a simulation run have separate identities.
use serde::{Deserialize, Serialize};

pub const VERSION: &str = "harmony.gap-event/1";
pub const MAX_LINE: usize = 16 * 1024;
pub const MAX_LEDGER: usize = 1024 * 1024;

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    New,
    Open,
    Triaged,
    Proposed,
    Verified,
    Closed,
}

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Diagnosis {
    ImplementationDefect,
    MissingImplementation,
    MissingInput,
    MissingData,
    MissingLaw,
    Representation,
    Scale,
    Inference,
    Numerical,
    Budget,
}

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Severity {
    Blocking,
    Limiting,
    Advisory,
}

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Disposition {
    Remedy,
    BoundedExclusion,
    IdentifiabilityLimit,
}

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Route {
    Local,
    Unmatched,
}

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Disclosure {
    LocalOnly,
    MetadataOnly,
}

#[derive(Clone, Copy, Debug, Deserialize, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Stage {
    Open,
    Triage,
    Propose,
    Verify,
    Return,
    Review,
    Reopen,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum Action {
    Open {
        decision: String,
        scope: String,
        symptom: String,
        severity: Severity,
    },
    Triage {
        diagnosis: Diagnosis,
        checks: Vec<String>,
        alternatives: Vec<String>,
        prior_work: String,
        question: String,
        closure_test: String,
        route: Route,
        routing_reason: String,
        disclosure: Disclosure,
    },
    Propose {
        answer: String,
        assumptions: String,
        prediction: String,
        uncertainty: String,
        limitations: String,
        falsifier: String,
    },
    Verify {
        candidate_sha256: String,
        procedure: String,
        original_result: String,
        controls: Vec<String>,
        deviations: String,
        disposition: Disposition,
    },
    Return {
        failure: String,
        next_check: String,
    },
    Review {
        verification_sha256: String,
        disposition: Disposition,
        scope: String,
        unresolved: String,
        impact: String,
    },
    Reopen {
        decision_sha256: String,
        contrary_evidence: String,
    },
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Event {
    pub format: String,
    pub event_id: String,
    pub gap_id: String,
    pub previous_sha256: String,
    pub from: Status,
    pub to: Status,
    pub utc_seconds: u64,
    pub actor: String,
    pub reason: String,
    pub protocol_sha256_lf: String,
    pub evidence_id: String,
    pub evidence_sha256_lf: String,
    pub action: Action,
}

pub(crate) fn qualified(s: &str) -> bool {
    let Some(tail) = s
        .strip_prefix("research:HARMONY/GAP-")
        .or_else(|| s.strip_prefix("example:HARMONY/GAP-"))
    else {
        return false;
    };
    (4..=16).contains(&tail.len()) && tail.bytes().all(|c| c.is_ascii_digit())
}

pub(crate) fn label(s: &str) -> bool {
    s.len() <= 64
        && s.starts_with(|c: char| c.is_ascii_lowercase())
        && s.bytes()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || matches!(c, b'-' | b'_'))
}

pub(crate) fn digest(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))
}

fn text(s: &str) -> bool {
    !s.trim().is_empty() && s.len() <= 1024 && !s.chars().any(char::is_control)
}
fn distinct(items: &[String], min: usize) -> bool {
    (min..=16).contains(&items.len())
        && items
            .iter()
            .enumerate()
            .all(|(i, s)| text(s) && !items[..i].iter().any(|prev| prev.trim() == s.trim()))
}

impl Action {
    pub fn stage(&self) -> Stage {
        match self {
            Self::Open { .. } => Stage::Open,
            Self::Triage { .. } => Stage::Triage,
            Self::Propose { .. } => Stage::Propose,
            Self::Verify { .. } => Stage::Verify,
            Self::Return { .. } => Stage::Return,
            Self::Review { .. } => Stage::Review,
            Self::Reopen { .. } => Stage::Reopen,
        }
    }

    fn valid(&self) -> bool {
        match self {
            Self::Open {
                decision,
                scope,
                symptom,
                ..
            } => text(decision) && text(scope) && text(symptom),
            Self::Triage {
                checks,
                alternatives,
                prior_work,
                question,
                closure_test,
                routing_reason,
                route,
                disclosure,
                ..
            } => {
                distinct(checks, 1)
                    && distinct(alternatives, 2)
                    && text(prior_work)
                    && text(question)
                    && text(closure_test)
                    && text(routing_reason)
                    && (*route == Route::Local || *disclosure == Disclosure::LocalOnly)
            }
            Self::Propose {
                answer,
                assumptions,
                prediction,
                uncertainty,
                limitations,
                falsifier,
            } => [
                answer,
                assumptions,
                prediction,
                uncertainty,
                limitations,
                falsifier,
            ]
            .iter()
            .all(|s| text(s)),
            Self::Verify {
                candidate_sha256,
                procedure,
                original_result,
                controls,
                deviations,
                ..
            } => {
                digest(candidate_sha256)
                    && text(procedure)
                    && text(original_result)
                    && distinct(controls, 2)
                    && text(deviations)
            }
            Self::Return {
                failure,
                next_check,
            } => text(failure) && text(next_check),
            Self::Review {
                verification_sha256,
                scope,
                unresolved,
                impact,
                ..
            } => digest(verification_sha256) && text(scope) && text(unresolved) && text(impact),
            Self::Reopen {
                decision_sha256,
                contrary_evidence,
            } => digest(decision_sha256) && text(contrary_evidence),
        }
    }
}

impl Event {
    pub fn parse(line: &str) -> Result<Self, &'static str> {
        if line.len() > MAX_LINE || !line.starts_with('{') || line.contains(['\n', '\r']) {
            return Err("expected one bounded JSON object");
        }
        let event: Self = serde_json::from_str(line).map_err(|_| "invalid event structure")?;
        // Keep the typed parse first so duplicate keys are errors. Serde also
        // accepts unit variants as {"name":null}. Require the same JSON shape
        // as a serialized event, including string-only enums at every depth.
        let input: serde_json::Value = serde_json::from_str(line).map_err(|_| "invalid event")?;
        if serde_json::to_value(&event).map_err(|_| "invalid event")? != input
            || event.format != VERSION
            || !qualified(&event.gap_id)
            || !label(&event.event_id)
            || !label(&event.actor)
            || !(event.previous_sha256.is_empty() || digest(&event.previous_sha256))
            || !text(&event.reason)
            || !label(&event.evidence_id)
            || !digest(&event.evidence_sha256_lf)
            || !digest(&event.protocol_sha256_lf)
            || !(946684800..=4102444799).contains(&event.utc_seconds)
            || !event.action.valid()
        {
            return Err("invalid event fields");
        }
        Ok(event)
    }
}
