use super::{Error, Receipt, sha256, trace::Progress};
use crate::scenario::{FORMAT, MODEL, Scenario, Unit};
use serde::{Deserialize, Serialize};
use std::fs::File;
use std::io::{Read, Write};
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{SystemTime, UNIX_EPOCH};

const RUN_FORMAT: &str = "harmony.run/1-draft";
const SOLVER: &str = "closed_pair/exact-f64-v1";
const VERSION: &str = env!("CARGO_PKG_VERSION");
const MAX_RECORD: usize = 1024 * 1024;
static SEQUENCE: AtomicU64 = AtomicU64::new(0);

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Manifest {
    format: String,
    run_id: String,
    scenario_id: String,
    scenario_format: String,
    model: String,
    solver: String,
    status: String,
    command: Vec<String>,
    platform: String,
    executable_version: String,
    executable_sha256: String,
    randomness: String,
    input_sha256: String,
    unit: Unit,
    trace_sha256: String,
    rows: u32,
    last_valid_s: f64,
    max_abs_balance_residual: f64,
    balance_unit: Unit,
}

fn platform() -> String {
    format!("{}-{}", std::env::consts::ARCH, std::env::consts::OS)
}

impl Manifest {
    pub fn start(
        case: &Scenario,
        bytes: &[u8],
        command: Vec<String>,
        exe: String,
    ) -> Result<Self, Error> {
        if command.is_empty()
            || serde_json::to_vec(&command)
                .map_err(std::io::Error::other)?
                .len()
                > MAX_RECORD / 2
        {
            return Err(Error::invalid(
                "invalid_command",
                "missing or oversized command",
            ));
        }
        let time = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_err(std::io::Error::other)?
            .as_nanos();
        let nonce = format!(
            "{time:x}-{:x}-{:x}",
            std::process::id(),
            SEQUENCE.fetch_add(1, Ordering::Relaxed)
        );
        Ok(Self {
            format: RUN_FORMAT.into(),
            run_id: nonce,
            scenario_id: case.id().into(),
            scenario_format: FORMAT.into(),
            model: MODEL.into(),
            solver: SOLVER.into(),
            status: "completed".into(),
            command,
            platform: platform(),
            executable_version: VERSION.into(),
            executable_sha256: exe,
            randomness: "none".into(),
            input_sha256: sha256(bytes),
            unit: case.unit(),
            trace_sha256: String::new(),
            rows: 0,
            last_valid_s: 0.,
            max_abs_balance_residual: 0.,
            balance_unit: case.unit(),
        })
    }

    pub fn finish(&mut self, digest: String, progress: &Progress) -> Result<(), Error> {
        self.trace_sha256 = digest;
        self.rows = progress.rows;
        self.last_valid_s = progress
            .last_valid_s
            .ok_or_else(|| Error::calculation("empty_trace", "no data rows"))?;
        self.max_abs_balance_residual = progress.max_residual;
        // Bind metadata to the identifier to detect accidental changes.
        // This is a checksum, never a signature or proof of origin.
        let sum = sha256(&serde_json::to_vec(self).map_err(std::io::Error::other)?);
        self.run_id.push('-');
        self.run_id.push_str(&sum[..32]);
        Ok(())
    }

    pub fn record_failure(
        &self,
        out: &Path,
        progress: &Progress,
        err: &Error,
    ) -> Result<(), Error> {
        let mut failure = serde_json::to_value(self).map_err(std::io::Error::other)?;
        let map = failure
            .as_object_mut()
            .expect("manifest serializes as an object");
        for key in ["trace_sha256", "max_abs_balance_residual", "balance_unit"] {
            map.remove(key);
        }
        failure["status"] = "failed".into();
        failure["rows"] = progress.rows.into();
        failure["last_valid_s"] = progress.last_valid_s.into();
        failure["error_code"] = err.code.into();
        failure["message"] = err.message.clone().into();
        publish(out, &failure)
    }

    pub fn read(path: &Path) -> Result<Self, Error> {
        let mut bytes = Vec::new();
        File::open(path)?
            .take(MAX_RECORD as u64 + 1)
            .read_to_end(&mut bytes)?;
        if bytes.len() > MAX_RECORD || bytes.trim_ascii_start().first() != Some(&b'{') {
            return Err(Error::integrity("missing or oversized run object"));
        }
        let mut record: Self = serde_json::from_slice(&bytes)
            .map_err(|_| Error::integrity("invalid or incomplete run manifest"))?;
        let id = std::mem::take(&mut record.run_id);
        let (prefix, checksum) = id
            .rsplit_once('-')
            .ok_or_else(|| Error::integrity("invalid run ID"))?;
        if id.len() > 96
            || prefix.split('-').count() != 3
            || !prefix.split('-').all(|s| {
                !s.is_empty()
                    && s.bytes()
                        .all(|b| b.is_ascii_digit() || matches!(b, b'a'..=b'f'))
            })
        {
            return Err(Error::integrity("invalid run ID"));
        }
        record.run_id = prefix.to_owned();
        let sum = sha256(&serde_json::to_vec(&record).map_err(std::io::Error::other)?);
        if checksum != &sum[..32] {
            return Err(Error::integrity("manifest checksum mismatch"));
        }
        record.run_id = id;
        Ok(record)
    }

    pub fn check_identity(&self, case: &Scenario, bytes: &[u8], exe: &str) -> Result<(), Error> {
        if self.format != RUN_FORMAT
            || self.status != "completed"
            || self.scenario_id != case.id()
            || self.scenario_format != FORMAT
            || self.model != MODEL
            || self.solver != SOLVER
            || self.command.is_empty()
            || self.platform != platform()
            || self.executable_version != VERSION
            || self.executable_sha256 != exe
            || self.randomness != "none"
            || self.input_sha256 != sha256(bytes)
            || self.unit != case.unit()
            || self.balance_unit != case.unit()
        {
            return Err(Error::integrity(
                "scenario, unit, solver or executable identity mismatch",
            ));
        }
        Ok(())
    }

    pub fn check_trace(&self, digest: &str, progress: &Progress) -> Result<(), Error> {
        if self.trace_sha256 != digest
            || self.rows != progress.rows
            || Some(self.last_valid_s) != progress.last_valid_s
            || self.max_abs_balance_residual != progress.max_residual
        {
            return Err(Error::integrity("trace digest or sample summary mismatch"));
        }
        Ok(())
    }

    pub fn receipt(self) -> Receipt {
        Receipt {
            run_id: self.run_id,
            rows: self.rows,
            unit: self.unit,
        }
    }
}

/// Place the marker only after its complete bytes have been flushed.
/// Refuse an occupied destination even if a different process creates it mid-run.
pub(super) fn publish(out: &Path, record: &impl Serialize) -> Result<(), Error> {
    let tmp = out.join("run.json.tmp");
    let mut file = File::create_new(&tmp)?;
    serde_json::to_writer_pretty(&mut file, record).map_err(std::io::Error::other)?;
    file.write_all(b"\n")?;
    file.sync_all()?;
    drop(file);
    publish_new(&tmp, &out.join("run.json"))?;
    Ok(())
}

#[cfg(windows)]
fn publish_new(source: &Path, destination: &Path) -> std::io::Result<()> {
    use std::os::windows::ffi::OsStrExt;
    // Some supported Windows volumes have no hard links. Unlike std::fs::rename,
    // MoveFileW refuses an existing destination in the same directory.
    #[link(name = "kernel32")]
    unsafe extern "system" {
        fn MoveFileW(existing: *const u16, new: *const u16) -> i32;
    }
    let wide = |path: &Path| {
        path.as_os_str()
            .encode_wide()
            .chain([0])
            .collect::<Vec<_>>()
    };
    let from = wide(source);
    let to = wide(destination);
    // SAFETY: Both NUL-terminated buffers are alive for the synchronous call.
    // The paths share a parent already opened by std::fs (no interior NUL).
    if unsafe { MoveFileW(from.as_ptr(), to.as_ptr()) } == 0 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(())
}

#[cfg(not(windows))]
fn publish_new(source: &Path, destination: &Path) -> std::io::Result<()> {
    std::fs::hard_link(source, destination)?;
    // Publication succeeded even if cleanup of the temporary name fails.
    let _ = std::fs::remove_file(source);
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    #[test]
    fn completion_and_failure_preserve_an_existing_marker() {
        let path = std::env::temp_dir().join(format!(
            "harmony-marker-{}-{}",
            std::process::id(),
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir(&path).unwrap();
        let marker = path.join("run.json");
        fs::write(&marker, b"existing marker").unwrap();
        for status in ["completed", "failed"] {
            assert!(publish(&path, &serde_json::json!({"status": status})).is_err());
            assert_eq!(fs::read(&marker).unwrap(), b"existing marker");
            fs::remove_file(path.join("run.json.tmp")).unwrap();
        }
        fs::remove_file(marker).unwrap();
        fs::remove_dir(path).unwrap();
    }
}
