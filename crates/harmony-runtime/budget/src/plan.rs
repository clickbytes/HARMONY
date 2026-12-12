//! This version has exactly two physical workloads and one sampling convention.
use serde::{Deserialize, Serialize};
use std::mem::size_of;

#[derive(Clone, Copy, Deserialize, Serialize)]
enum Format {
    #[serde(rename = "harmony.budget/1")]
    V1,
}

#[derive(Clone, Copy, Deserialize, Serialize)]
#[serde(rename_all = "snake_case")]
pub(crate) enum Workload {
    Pair,
    Switch,
}

#[derive(Clone, Copy, Deserialize, Serialize)]
#[serde(rename_all = "snake_case")]
pub(crate) enum Method {
    Anchored,
    Split,
}

#[derive(Clone, Copy, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Limits {
    state_bytes: u64,
    interactions: u64,
    workspace_bytes: u64,
    pub steps: u64,
    pub evaluations: u64,
    pub output_bytes: u64,
    pub wall_ms: u64,
}

#[derive(Clone, Copy, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Job {
    format: Format,
    workload: Workload,
    method: Method,
    sample_ms: u32,
    pub limits: Limits,
}

#[derive(Clone, Copy, Serialize)]
pub(crate) struct Plan {
    pub job: Job,
    pub horizon_ms: u32,
    pub switch_ms: Option<u32>,
    pub sample_ms: u32,
    pub method: Method,
    state_bytes: u64,
    interactions: u64,
    workspace_bytes: u64,
    pub rows: u64,
    pub steps: u64,
    pub evaluations: u64,
    pub output_bytes: u64,
}

impl Plan {
    pub fn parse(raw: &[u8]) -> Result<Self, &'static str> {
        // Typed decoding catches duplicate names. A second check excludes positional
        // arrays that serde also accepts for structs.
        let job: Job = serde_json::from_slice(raw).map_err(|_| "invalid_request")?;
        let original: serde_json::Value =
            serde_json::from_slice(raw).map_err(|_| "invalid_request")?;
        if serde_json::to_value(job).map_err(|_| "invalid_request")? != original {
            return Err("invalid_shape");
        }
        let (horizon_ms, switch_ms): (u32, Option<u32>) = match job.workload {
            Workload::Pair => (30_000, None),
            Workload::Switch => (15_000, Some(7500)),
        };
        let sample_ms = job.sample_ms;
        if sample_ms == 0 || !horizon_ms.is_multiple_of(sample_ms) {
            return Err("invalid_sample_clock");
        }
        let intervals = u64::from(horizon_ms / sample_ms);
        let steps = intervals + u64::from(switch_ms.is_some_and(|t| !t.is_multiple_of(sample_ms)));
        let rows = intervals + 1;
        // The range check above bounds all counts by 30,001 rows and 60,000 calls.
        Ok(Self {
            job,
            horizon_ms,
            switch_ms,
            sample_ms,
            method: job.method,
            state_bytes: size_of::<[f64; 2]>() as u64,
            interactions: 1,
            workspace_bytes: size_of::<crate::engine::Engine>() as u64,
            steps,
            rows,
            evaluations: steps
                * match job.method {
                    Method::Anchored => 1,
                    Method::Split => 2,
                },
            output_bytes: 8 + crate::engine::ROW_BYTES as u64 * rows + 32,
        })
    }

    pub fn preflight(&self) -> Result<(), &'static str> {
        let q = self.job.limits;
        for (required, limit, code) in [
            (self.state_bytes, q.state_bytes, "state_bytes"),
            (self.interactions, q.interactions, "interactions"),
            (self.workspace_bytes, q.workspace_bytes, "workspace_bytes"),
            (self.steps, q.steps, "steps"),
            (self.evaluations, q.evaluations, "evaluations"),
            (self.output_bytes, q.output_bytes, "output_bytes"),
        ] {
            if required > limit {
                return Err(code);
            }
        }
        Ok(())
    }
}
