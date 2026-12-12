use super::*;
use std::cell::Cell;
use std::io;

fn make(method: Method) -> Engine {
    let raw = include_str!("../../research/benchmarks/pair.json");
    let source = raw.replace(
        "anchored",
        match method {
            Method::Anchored => "anchored",
            Method::Split => "split",
        },
    );
    let plan = Plan::parse(source.as_bytes()).unwrap();
    // Unit controls use a synthetic digest and can lower quotas after admission.
    plan.preflight().unwrap();
    Engine::new(plan, &[0; 32])
}

fn now() -> Duration {
    Duration::ZERO
}

#[test]
fn stops_before_an_unfunded_step() {
    let mut engine = make(Method::Anchored);
    engine.plan.job.limits.steps = 3;
    let mut bytes = Vec::new();
    assert_eq!(engine.stream(&mut bytes, &now), Err("steps"));
    assert_eq!(engine.usage.steps, 3);
    assert_eq!(engine.usage.evaluations, 3);
    assert_eq!(engine.usage.rows, 4);
    assert_eq!(engine.usage.last_valid.unwrap().at_ms, 3000);
    assert_eq!(bytes.len(), 8 + 4 * 20);
}

#[test]
fn cannot_spend_half_an_extra_step() {
    let mut engine = make(Method::Split);
    engine.plan.job.limits.evaluations = 3;
    let mut bytes = Vec::new();
    assert_eq!(engine.stream(&mut bytes, &now), Err("evaluations"));
    assert_eq!(engine.usage.steps, 2);
    assert_eq!(engine.usage.evaluations, 3);
    assert_eq!(engine.usage.rows, 2);
    assert_eq!(engine.usage.last_valid.unwrap().at_ms, 1000);
    assert_eq!(engine.position.at_ms, 1000);
    assert_eq!(bytes.len(), 8 + 2 * 20);
}

#[test]
fn quota_never_splits_a_row_or_digest() {
    for limit in 0..660 {
        let mut engine = make(Method::Anchored);
        engine.plan.job.limits.output_bytes = limit;
        let mut bytes = Vec::new();
        assert_eq!(engine.stream(&mut bytes, &now), Err("output_bytes"));
        let rows = (limit.saturating_sub(8) / 20).min(31);
        let count = if limit < 8 { 0 } else { 8 + rows * 20 };
        assert_eq!(engine.usage.trace_bytes, count);
        assert_eq!(bytes.len() as u64, count);
        assert_eq!(engine.usage.rows, rows);
        assert_eq!(
            engine.usage.last_valid.map(|p| p.at_ms),
            rows.checked_sub(1).map(|i| i as u32 * 1000)
        );
    }
}

struct Fragmented<'a> {
    accepted: &'a Cell<usize>,
    block_after: usize,
    zero: bool,
    interrupted: bool,
    bytes: Vec<u8>,
}
impl Write for Fragmented<'_> {
    fn write(&mut self, data: &[u8]) -> io::Result<usize> {
        if self.interrupted {
            self.interrupted = false;
            return Err(ErrorKind::Interrupted.into());
        }
        let count = (self.block_after - self.bytes.len()).min(3).min(data.len());
        if count == 0 && !self.zero {
            return Err(ErrorKind::Other.into());
        }
        self.bytes.extend_from_slice(&data[..count]);
        self.accepted.set(self.bytes.len());
        Ok(count)
    }
    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

#[test]
fn short_writes_preserve_progress_and_account_for_failed_bytes() {
    let mut expected = Vec::new();
    make(Method::Anchored).stream(&mut expected, &now).unwrap();
    for zero in [true, false] {
        for block_after in 0..=660 {
            let mut engine = make(Method::Anchored);
            let accepted = Cell::new(0);
            let mut sink = Fragmented {
                accepted: &accepted,
                block_after,
                zero,
                interrupted: true,
                bytes: Vec::new(),
            };
            let result = engine.stream(&mut sink, &now);
            if block_after == 660 {
                result.unwrap();
            } else {
                assert_eq!(result, Err("trace_io"));
            }
            assert_eq!(sink.bytes, expected[..block_after]);
            assert_eq!(engine.usage.trace_bytes, block_after as u64);
            let rows = (block_after.saturating_sub(8) / 20).min(31);
            assert_eq!(engine.usage.rows, rows as u64);
            assert_eq!(
                engine.usage.last_valid.map(|p| p.at_ms),
                rows.checked_sub(1).map(|i| i as u32 * 1000)
            );
        }
    }
}

#[test]
fn deadline_mid_write_preserves_the_previous_sample() {
    let mut engine = make(Method::Split);
    let accepted = Cell::new(0);
    let mut sink = Fragmented {
        accepted: &accepted,
        block_after: 660,
        zero: false,
        interrupted: false,
        bytes: Vec::new(),
    };
    let elapsed = || {
        if accepted.get() >= 51 {
            Duration::from_secs(10)
        } else {
            Duration::ZERO
        }
    };
    assert_eq!(engine.stream(&mut sink, &elapsed), Err("wall_ms"));
    assert_eq!(engine.usage.trace_bytes, 51);
    assert_eq!(engine.usage.rows, 2);
    assert_eq!(engine.usage.last_valid.unwrap().at_ms, 1000);
    assert_eq!(engine.usage.evaluations, 4);
}

#[test]
fn deadlines_are_exclusive_and_include_the_final_digest() {
    let mut engine = make(Method::Anchored);
    let mut bytes = Vec::new();
    assert_eq!(
        engine.stream(&mut bytes, &|| Duration::from_secs(10)),
        Err("wall_ms")
    );
    assert!(bytes.is_empty());
    let accepted = Cell::new(0);
    let mut sink = Fragmented {
        accepted: &accepted,
        block_after: 660,
        zero: false,
        interrupted: false,
        bytes: Vec::new(),
    };
    let elapsed = || {
        if accepted.get() == 660 {
            Duration::from_secs(10)
        } else {
            Duration::from_millis(9999)
        }
    };
    assert_eq!(engine.stream(&mut sink, &elapsed), Err("wall_ms"));
    assert_eq!(engine.usage.trace_bytes, 660);
    assert_eq!(engine.usage.rows, 31);
}
