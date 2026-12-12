//! A finite calendar shared by integer events and scheduled pair evolution.
#![forbid(unsafe_code)]
mod pair;
mod queue;

use serde::{Deserialize, Serialize, de::DeserializeOwned};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};

pub const INPUT_LIMIT: usize = 65536;
pub const OUTPUT_LIMIT: usize = 262144;

#[derive(Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Event<A> {
    at_ms: u32,
    priority: u16,
    action: A,
}

#[derive(Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Program<I, A> {
    format: String,
    model: String,
    provenance: String,
    horizon_ms: u32,
    sample_every_ms: u32,
    initial: I,
    events: Vec<Event<A>>,
}

fn parse<I: DeserializeOwned + Serialize, A: DeserializeOwned + Serialize>(
    bytes: &[u8],
    doc: &Value,
) -> Result<Program<I, A>, &'static str> {
    // Parse the original again with a strict typed reader for duplicate names.
    // The shape check also excludes positional structs and object-valued unit tags.
    let mut p: Program<I, A> = serde_json::from_slice(bytes).map_err(|_| "invalid event fields")?;
    if &serde_json::to_value(&p).map_err(|_| "invalid shape")? != doc
        || p.format != "harmony.events/1"
        || p.provenance != "synthetic"
    {
        return Err("unsupported event format, shape or provenance");
    }
    if !(1..=30000).contains(&p.horizon_ms)
        || p.sample_every_ms == 0
        || !p.horizon_ms.is_multiple_of(p.sample_every_ms)
        || p.horizon_ms / p.sample_every_ms > 300
        || p.events.len() > 64
        || p.events.iter().any(|e| e.at_ms > p.horizon_ms)
    {
        return Err("invalid horizon, cadence or event budget");
    }
    let key = |e: &Event<A>| (e.at_ms, e.priority);
    p.events.sort_unstable_by_key(key);
    if p.events.windows(2).any(|w| key(&w[0]) == key(&w[1])) {
        return Err("ambiguous time and priority");
    }
    Ok(p)
}

/// Observation instants are independent of the event calendar. Emit everything
/// strictly before a change, then all simultaneous changes, then that instant.
struct Clock {
    next: u32,
    step: u32,
    end: u32,
}
impl Clock {
    fn new<I, A>(p: &Program<I, A>) -> Self {
        Self {
            next: 0,
            step: p.sample_every_ms,
            end: p.horizon_ms,
        }
    }
    fn before(&mut self, limit: u32) -> impl Iterator<Item = u32> + '_ {
        std::iter::from_fn(move || {
            if self.next >= limit || self.next > self.end {
                return None;
            }
            let t = self.next;
            self.next += self.step;
            Some(t)
        })
    }
}

/// Produce deterministic JSON and a single LF from explicit input bytes.
/// The input hash records file order even when the sorted calendar is identical.
pub fn run(bytes: &[u8]) -> Result<Vec<u8>, &'static str> {
    if bytes.len() > INPUT_LIMIT {
        return Err("input too large");
    }
    let doc: Value = serde_json::from_slice(bytes).map_err(|_| "invalid JSON")?;
    let result = match doc.get("model").and_then(Value::as_str) {
        Some("capacity_one/1") => queue::execute(parse(bytes, &doc)?)?,
        Some("scheduled_pair/1") => pair::execute(parse(bytes, &doc)?)?,
        _ => return Err("unsupported event model"),
    };
    let mut out = serde_json::to_vec(&json!({
        "format":"harmony.event-trace/1","model":doc["model"],"provenance":"synthetic",
        "source_sha256":format!("{:x}",Sha256::digest(bytes)),
        "horizon_ms":doc["horizon_ms"],"sample_every_ms":doc["sample_every_ms"],
        "run":result
    }))
    .map_err(|_| "invalid output")?;
    out.push(b'\n');
    if out.len() > OUTPUT_LIMIT {
        return Err("output too large");
    }
    Ok(out)
}

pub fn replay(bytes: &[u8], expected: &[u8]) -> Result<(), &'static str> {
    if expected.len() > OUTPUT_LIMIT || run(bytes)? != expected {
        return Err("replay differs");
    }
    Ok(())
}
