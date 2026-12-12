//! Offline closed-pair execution. The only paths used by verification
//! are the caller's directory and fixed record names.
mod manifest;
mod trace;

use crate::scenario::{InputError, MAX_INPUT_BYTES, Scenario, Unit};
use manifest::{Manifest, publish};
use sha2::{Digest, Sha256};
use std::fs::{self, File};
use std::io::{self, BufReader, BufWriter, Read, Write};
use std::path::Path;

#[derive(Debug)]
pub struct Error {
    pub code: &'static str,
    pub message: String,
    pub field: Option<&'static str>,
    pub exit: u8,
}

impl Error {
    pub fn invalid(code: &'static str, message: impl Into<String>) -> Self {
        Self {
            code,
            message: message.into(),
            field: None,
            exit: 2,
        }
    }

    fn calculation(code: &'static str, message: impl Into<String>) -> Self {
        Self {
            code,
            message: message.into(),
            field: None,
            exit: 4,
        }
    }

    fn integrity(message: impl Into<String>) -> Self {
        Self::calculation("verification_failed", message)
    }

    pub fn status(&self) -> &'static str {
        match self.exit {
            2 => "invalid_input",
            3 => "io_error",
            _ => "simulation_error",
        }
    }
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}: {}", self.code, self.message)
    }
}

impl std::error::Error for Error {}

impl From<io::Error> for Error {
    fn from(error: io::Error) -> Self {
        let code = if error.kind() == io::ErrorKind::AlreadyExists {
            "already_exists"
        } else {
            "io"
        };
        Self {
            code,
            message: error.to_string(),
            field: None,
            exit: 3,
        }
    }
}

impl From<InputError> for Error {
    fn from(error: InputError) -> Self {
        Self {
            code: error.code,
            message: error.message,
            field: Some(error.field),
            exit: 2,
        }
    }
}

#[derive(Debug)]
pub struct Receipt {
    pub run_id: String,
    pub rows: u32,
    pub unit: Unit,
}

fn sha256(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

fn executable_hash() -> Result<String, Error> {
    let mut file = File::open(std::env::current_exe()?)?;
    let mut hash = Sha256::new();
    io::copy(&mut file, &mut hash)?;
    Ok(format!("{:x}", hash.finalize()))
}

fn input_bytes(input: &Path) -> Result<Vec<u8>, Error> {
    let mut bytes = Vec::new();
    File::open(input)?
        .take(MAX_INPUT_BYTES as u64 + 1)
        .read_to_end(&mut bytes)?;
    if bytes.len() > MAX_INPUT_BYTES {
        return Err(Error::invalid("input_limit", "scenario exceeds 64 KiB"));
    }
    Ok(bytes)
}

pub fn validate(input: &Path) -> Result<Scenario, Error> {
    Ok(Scenario::parse(&input_bytes(input)?)?)
}

/// Reserve a fresh directory only after complete validation. Never reuse
/// an interrupted run. Retain the last confirmed row count on failure.
pub fn run(input: &Path, out: &Path, command: Vec<String>) -> Result<Receipt, Error> {
    let bytes = input_bytes(input)?;
    let case = Scenario::parse(&bytes)?;
    let mut manifest = Manifest::start(&case, &bytes, command, executable_hash()?)?;
    if let Some(parent) = out.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::create_dir(out)?;
    let mut progress = trace::Progress::default();
    let mut write = || -> Result<(), Error> {
        let mut snapshot = File::create_new(out.join("scenario.json"))?;
        snapshot.write_all(&bytes)?;
        snapshot.sync_all()?;
        let mut file = BufWriter::new(File::create_new(out.join("trace.csv"))?);
        let digest = trace::generate(&case, &mut progress, |line| {
            file.write_all(line)?;
            Ok(())
        })?;
        file.flush()?;
        file.get_ref().sync_all()?;
        manifest.finish(digest, &progress)?;
        publish(out, &manifest)?;
        Ok(())
    };
    if let Err(mut failure) = write() {
        if let Err(record_error) = manifest.record_failure(out, &progress, &failure) {
            failure
                .message
                .push_str(&format!(" (failure record unavailable: {record_error})"));
        }
        return Err(failure);
    }
    Ok(manifest.receipt())
}

fn regular(path: &Path) -> Result<(), Error> {
    if !fs::symlink_metadata(path).is_ok_and(|info| info.is_file()) {
        return Err(Error::integrity(format!(
            "missing or nonregular artifact: {}",
            path.display()
        )));
    }
    Ok(())
}

/// Recompute the trace and check the complete record with this executable.
/// Pass the original input separately to also check caller intent.
pub fn verify(dir: &Path, original: Option<&Path>) -> Result<Receipt, Error> {
    if !fs::symlink_metadata(dir)?.is_dir() {
        return Err(Error::integrity("expected a run directory"));
    }
    for name in ["run.json", "scenario.json", "trace.csv"] {
        regular(&dir.join(name))?;
    }
    let record = Manifest::read(&dir.join("run.json"))?;
    let bytes =
        input_bytes(&dir.join("scenario.json")).map_err(|e| Error::integrity(e.to_string()))?;
    if let Some(source) = original
        && input_bytes(source)? != bytes
    {
        return Err(Error::integrity(
            "the original scenario differs from the snapshot",
        ));
    }
    let case = Scenario::parse(&bytes).map_err(|e| Error::integrity(e.to_string()))?;
    record.check_identity(&case, &bytes, &executable_hash()?)?;
    let mut file = BufReader::new(File::open(dir.join("trace.csv"))?);
    let mut progress = trace::Progress::default();
    let mut row = Vec::new();
    let digest = trace::generate(&case, &mut progress, |expected| {
        row.resize(expected.len(), 0);
        file.read_exact(&mut row)
            .map_err(|_| Error::integrity("truncated trace"))?;
        if expected != row {
            return Err(Error::integrity("trace differs from exact replay"));
        }
        Ok(())
    })?;
    if file.read(&mut [0u8; 1])? != 0 {
        return Err(Error::integrity("trailing trace data"));
    }
    record.check_trace(&digest, &progress)?;
    Ok(record.receipt())
}
