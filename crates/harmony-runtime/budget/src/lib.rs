//! Cooperative execution budget for two frozen, synthetic exchange workloads.
#![forbid(unsafe_code)]
mod engine;
mod plan;

use engine::{Engine, Usage, time_left};
use plan::Plan;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::fs::{self, File};
use std::io::{self, Read, Write};
use std::path::Path;
use std::time::{Duration, Instant};

const REQUEST_CAP: u64 = 4096;
const TRACE: &str = "trace.bin";
const MARKER: &str = "complete";

#[derive(Clone, Copy)]
pub enum Action<'a> {
    Plan,
    Run(&'a Path),
    Verify(&'a Path),
}

#[derive(Serialize)]
pub struct Report {
    format: &'static str,
    pub status: &'static str,
    operation: &'static str,
    verify_read_bytes: u64,
    pub reason: Option<&'static str>,
    request_sha256: Option<String>,
    plan: Option<Plan>,
    usage: Usage,
    elapsed_ns: u128,
}

fn regular(path: &Path) -> Result<u64, &'static str> {
    let m = fs::symlink_metadata(path).map_err(|_| "missing_file")?;
    if !m.is_file() {
        return Err("not_regular");
    }
    Ok(m.len())
}

// Compare with a streamed regeneration. A matching digest alone cannot pass.
struct Compare<'a> {
    file: File,
    bytes_read: &'a mut u64,
}

impl Compare<'_> {
    fn read_counted(&mut self, data: &mut [u8]) -> io::Result<usize> {
        let n = self.file.read(data)?;
        *self.bytes_read += n as u64;
        Ok(n)
    }
}

impl Write for Compare<'_> {
    fn write(&mut self, expected: &[u8]) -> io::Result<usize> {
        let mut buf = [0; 32];
        let count = expected.len().min(buf.len());
        let n = self.read_counted(&mut buf[..count])?;
        if n == 0 || buf[..n] != expected[..n] {
            return Err(io::ErrorKind::InvalidData.into());
        }
        Ok(n)
    }
    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

fn produce(
    out: &Path,
    engine: &mut Engine,
    plan: &Plan,
    elapsed: &impl Fn() -> Duration,
) -> Result<(), &'static str> {
    time_left(plan, elapsed())?;
    fs::create_dir(out).map_err(|_| "reserve_directory")?;
    time_left(plan, elapsed())?;
    let mut trace = File::create_new(out.join(TRACE)).map_err(|_| "trace_create")?;
    engine.stream(&mut trace, elapsed)?;
    trace.sync_all().map_err(|_| "trace_sync")?;
    drop(trace);
    // The marker is one exclusive empty-file creation. No partial payload can
    // masquerade as a complete marker and there is no fallible second write.
    time_left(plan, elapsed())?;
    File::create_new(out.join(MARKER)).map_err(|_| "publish")?;
    Ok(())
}

fn replay(
    out: &Path,
    bytes_read: &mut u64,
    engine: &mut Engine,
    plan: &Plan,
    elapsed: &impl Fn() -> Duration,
) -> Result<(), &'static str> {
    if !fs::symlink_metadata(out).is_ok_and(|m| m.is_dir()) {
        return Err("missing_directory");
    }
    let marker = out.join(MARKER);
    let path = out.join(TRACE);
    if regular(&marker)? != 0 || regular(&path)? != plan.output_bytes {
        return Err("invalid_record");
    }
    let mut trace = Compare {
        file: File::open(path).map_err(|_| "trace_read")?,
        bytes_read,
    };
    engine.stream(&mut trace, elapsed)?;
    if trace.read_counted(&mut [0]).map_err(|_| "trace_read")? != 0 || regular(&marker)? != 0 {
        return Err("invalid_record");
    }
    time_left(plan, elapsed())
}

fn attempt(
    request: &Path,
    action: Action<'_>,
    report: &mut Report,
    elapsed: &impl Fn() -> Duration,
) -> Result<&'static str, &'static str> {
    let n = regular(request)?;
    if n > REQUEST_CAP {
        return Err("request_bytes");
    }
    let mut raw = Vec::with_capacity(n as usize);
    File::open(request)
        .and_then(|f| f.take(REQUEST_CAP + 1).read_to_end(&mut raw))
        .map_err(|_| "request_io")?;
    if raw.len() as u64 > REQUEST_CAP {
        return Err("request_bytes");
    }
    let digest = Sha256::digest(&raw);
    report.request_sha256 = Some(format!("{digest:x}"));
    let plan = Plan::parse(&raw)?;
    report.plan = Some(plan);
    plan.preflight()?;
    time_left(&plan, elapsed())?;
    if matches!(action, Action::Plan) {
        return Ok("planned");
    }
    let mut engine = Engine::new(plan, &digest.into());
    let result = match action {
        Action::Plan => unreachable!(),
        Action::Run(out) => produce(out, &mut engine, &plan, elapsed).map(|_| "completed"),
        Action::Verify(out) => replay(
            out,
            &mut report.verify_read_bytes,
            &mut engine,
            &plan,
            elapsed,
        )
        .map(|_| "verified"),
    };
    report.usage = engine.usage;
    result
}

/// All outcomes expose work already spent. The terminal marker is the only
/// publication point. Always verify against a retained, trusted request.
pub fn execute(request: &Path, action: Action<'_>) -> Report {
    let start = Instant::now();
    let elapsed = || {
        Instant::now()
            .checked_duration_since(start)
            .unwrap_or(Duration::MAX)
    };
    let mut report = Report {
        format: "harmony.budget-report/1",
        operation: match action {
            Action::Plan => "plan",
            Action::Run(_) => "run",
            Action::Verify(_) => "verify",
        },
        verify_read_bytes: 0,
        status: "refused",
        reason: None,
        request_sha256: None,
        plan: None,
        usage: Usage::default(),
        elapsed_ns: 0,
    };
    match attempt(request, action, &mut report, &elapsed) {
        Ok(status) => report.status = status,
        Err(reason) => report.reason = Some(reason),
    }
    report.elapsed_ns = elapsed().as_nanos();
    report
}
