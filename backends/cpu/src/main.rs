//! Independent, closed trajectory batches in a stable output order.
#![forbid(unsafe_code)]
use harmony_quantum::{DRIVES, Spin, preparations};
use std::io::{self, Write};

#[derive(Clone, Copy)]
enum Batch {
    Gravity,
    Spin,
}
type Run<T> = Result<T, &'static str>;

impl Batch {
    fn count(self) -> usize {
        match self {
            Self::Gravity => 8,
            Self::Spin => 35,
        }
    }
    fn trajectory(self, i: usize) -> Run<Vec<u8>> {
        let mut bytes = match self {
            Self::Gravity => {
                let orbit = harmony_gravity::simulate(i as u8, 131072).map_err(|_| "orbit")?;
                serde_json::to_vec(&orbit)
            }
            Self::Spin => {
                let w = DRIVES[i / 7];
                let initial = preparations()[i % 7];
                let frames = Spin::new(w, 4096)
                    .map_err(|_| "drive")?
                    .trajectory(initial, 32)
                    .map_err(|_| "trajectory")?;
                serde_json::to_vec(&(w, 4096_u32, initial, frames))
            }
        }
        .map_err(|_| "encoding")?;
        bytes.push(b'\n');
        Ok(bytes)
    }
}

fn run(batch: Batch, workers: usize) -> Run<Vec<Vec<u8>>> {
    if !matches!(workers, 1 | 2 | 4) {
        return Err("workers");
    }
    let mut records = vec![Vec::new(); batch.count()];
    let group = |lane: usize| -> Run<Vec<_>> {
        (lane..batch.count())
            .step_by(workers)
            .map(|id| batch.trajectory(id).map(|data| (id, data)))
            .collect()
    };
    if workers == 1 {
        for (i, data) in group(0)? {
            records[i] = data;
        }
    } else {
        std::thread::scope(|scope| -> Run<()> {
            let tasks: Vec<_> = (0..workers)
                .map(|lane| scope.spawn(move || group(lane)))
                .collect();
            for task in tasks {
                for (i, data) in task.join().map_err(|_| "worker")?? {
                    records[i] = data;
                }
            }
            Ok(())
        })?;
    }
    if records.iter().any(Vec::is_empty)
        || records.iter().map(Vec::len).sum::<usize>() > 2 * 1024 * 1024
    {
        return Err("incomplete or oversized output");
    }
    Ok(records)
}

fn execute() -> Run<()> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    let [profile, count] = args.as_slice() else {
        return Err("expected profile and workers");
    };
    let batch = match profile.to_str() {
        Some("gravity") => Batch::Gravity,
        Some("spin") => Batch::Spin,
        _ => return Err("profile"),
    };
    let workers = match count.to_str() {
        Some("1") => 1,
        Some("2") => 2,
        Some("4") => 4,
        _ => return Err("workers"),
    };
    let records = run(batch, workers)?;
    let stdout = io::stdout();
    let mut stream = io::BufWriter::new(stdout.lock());
    for record in &records {
        stream.write_all(record).map_err(|_| "write")?;
    }
    stream.flush().map_err(|_| "flush")
}
fn main() {
    if let Err(message) = execute() {
        eprintln!("{message}");
        std::process::exit(2);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn bounded_parallelism() {
        for workers in [0, 3, 8, usize::MAX] {
            assert!(run(Batch::Spin, workers).is_err());
        }
    }
    #[test]
    fn exact_order() {
        let one = run(Batch::Spin, 1).unwrap();
        assert_eq!(one.len(), 35);
        assert_eq!(one, run(Batch::Spin, 2).unwrap());
        assert_eq!(one, run(Batch::Spin, 4).unwrap());
    }
}
