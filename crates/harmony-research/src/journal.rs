use crate::{Evidence, MAX_LEDGER, Registry, Summary};
use std::fs::{File, OpenOptions};
use std::io::{Read, Seek, SeekFrom, Write};
use std::path::Path;

fn read(file: &mut File) -> Result<String, &'static str> {
    let mut log = String::new();
    file.take((MAX_LEDGER + 1) as u64)
        .read_to_string(&mut log)
        .map_err(|_| "invalid ledger bytes")?;
    if log.len() > MAX_LEDGER {
        return Err("ledger size limit");
    }
    Ok(log)
}

fn open(path: &Path, write: bool) -> Result<File, &'static str> {
    if !path.symlink_metadata().is_ok_and(|m| m.is_file()) {
        return Err("expected ordinary ledger file");
    }
    let file = OpenOptions::new()
        .read(true)
        .write(write)
        .open(path)
        .map_err(|_| "cannot open ledger")?;
    file.try_lock().map_err(|_| "cannot lock ledger")?;
    Ok(file)
}

pub fn replay_file(path: &Path, book: &Evidence) -> Result<Registry, &'static str> {
    let mut file = open(path, false)?;
    Registry::replay(&read(&mut file)?, book)
}

/// The caller chooses a trusted local file. Never derive paths from event text.
/// All validation precedes writing. A torn last line fails closed on the next read.
pub fn append(path: &Path, line: &str, book: &Evidence) -> Result<Summary, &'static str> {
    let mut handle = match path.try_exists().map_err(|_| "cannot inspect ledger")? {
        true => Some(open(path, true)?),
        false => None,
    };
    let log = match handle.as_mut() {
        Some(file) => read(file)?,
        None => String::new(),
    };
    if line.len() >= MAX_LEDGER || log.len() + line.len() + 1 > MAX_LEDGER {
        return Err("ledger size limit");
    }
    let mut registry = Registry::replay(&log, book)?;
    registry.apply(line, book)?;
    let result = registry.summary()?;
    let mut file = if let Some(file) = handle {
        file
    } else {
        let new = OpenOptions::new()
            .create_new(true)
            .write(true)
            .read(true)
            .open(path)
            .map_err(|_| "cannot create ledger")?;
        new.try_lock().map_err(|_| "cannot lock new ledger")?;
        new
    };
    if file
        .seek(SeekFrom::End(0))
        .map_err(|_| "cannot inspect length")?
        != log.len() as u64
    {
        return Err("ledger changed during append");
    }
    file.write_all(format!("{line}\n").as_bytes())
        .and_then(|_| file.sync_all())
        .map_err(|_| "append incomplete, inspect local file")?;
    Ok(result)
}
