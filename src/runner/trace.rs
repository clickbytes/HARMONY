use super::Error;
use crate::scenario::Scenario;
use sha2::{Digest, Sha256};
use std::fmt::Write;

#[derive(Default)]
pub(super) struct Progress {
    pub rows: u32,
    pub last_valid_s: Option<f64>,
    pub max_residual: f64,
}

/// Stream the canonical bytes to a writer or a verifier. No user-supplied
/// expression, filename or command in a manifest participates in replay.
pub(super) fn generate(
    case: &Scenario,
    progress: &mut Progress,
    mut emit: impl FnMut(&[u8]) -> Result<(), Error>,
) -> Result<String, Error> {
    let mut hash = Sha256::new();
    let mut line = String::with_capacity(96);
    let mut send = |line: &str| {
        emit(line.as_bytes())?;
        hash.update(line.as_bytes());
        Ok::<(), Error>(())
    };
    writeln!(line, "{}", case.unit().header()).unwrap();
    send(&line)?;
    let [a0, b0] = case.initial();
    for i in 0..case.rows() {
        let sample = case.sample(i).ok_or_else(|| {
            Error::calculation("numeric_domain", format!("unsupported sample {i}"))
        })?;
        let [a, b] = sample.stocks;
        let residual = ((a + b) - (a0 + b0)).abs();
        line.clear();
        // Debug formatting uses round-trip precision and scientific notation
        // for extreme values. Writing to a String is infallible.
        writeln!(line, "{:?},{a:?},{b:?}", sample.seconds).unwrap();
        send(&line)?;
        progress.rows += 1;
        progress.max_residual = progress.max_residual.max(residual);
        progress.last_valid_s = Some(sample.seconds);
    }
    Ok(format!("{:x}", hash.finalize()))
}
