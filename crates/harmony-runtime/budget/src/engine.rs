//! Fixed working set. Emit rows one at a time and charge calls before executing them.
use crate::plan::{Method, Plan};
use harmony_core::exchange;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::io::{ErrorKind, Write};
use std::time::Duration;

pub(crate) const ROW_BYTES: usize = 20;
const MAGIC: &[u8; 8] = b"HARM035\n";
type Check = Result<(), &'static str>;

#[derive(Clone, Copy, Serialize, Debug, PartialEq)]
pub(crate) struct State {
    at_ms: u32,
    stock_mol: [f64; 2],
}

#[derive(Default, Clone, Copy, Serialize, Debug)]
pub(crate) struct Usage {
    steps: u64,
    evaluations: u64,
    rows: u64,
    trace_bytes: u64,
    last_valid: Option<State>,
}

pub(crate) struct Engine {
    plan: Plan,
    pub usage: Usage,
    position: State,
    anchor: State,
    rates: [f64; 2],
    hash: Sha256,
    row: [u8; ROW_BYTES],
}

pub(crate) fn time_left(plan: &Plan, elapsed: Duration) -> Check {
    if elapsed >= Duration::from_millis(plan.job.limits.wall_ms) {
        return Err("wall_ms");
    }
    Ok(())
}

impl Engine {
    pub fn new(plan: Plan, input_sha: &[u8; 32]) -> Self {
        let initial = State {
            at_ms: 0,
            stock_mol: [1., 0.],
        };
        let mut hash = Sha256::new();
        hash.update(input_sha);
        Self {
            plan,
            position: initial,
            anchor: initial,
            rates: [0.15, 0.05],
            usage: Usage::default(),
            hash,
            row: [0; ROW_BYTES],
        }
    }

    fn call(
        &mut self,
        stocks: [f64; 2],
        seconds: f64,
        elapsed: &impl Fn() -> Duration,
    ) -> Result<[f64; 2], &'static str> {
        time_left(&self.plan, elapsed())?;
        if self.usage.evaluations >= self.plan.job.limits.evaluations {
            return Err("evaluations");
        }
        self.usage.evaluations += 1;
        let result = exchange(stocks[0], stocks[1], self.rates[0], self.rates[1], seconds)
            .ok_or("numerical_refusal")?;
        time_left(&self.plan, elapsed())?;
        if (result[0] + result[1] - 1.).abs() > 2e-12 {
            return Err("balance");
        }
        Ok(result)
    }

    fn advance(&mut self, at_ms: u32, elapsed: &impl Fn() -> Duration) -> Check {
        time_left(&self.plan, elapsed())?;
        if self.usage.steps >= self.plan.job.limits.steps {
            return Err("steps");
        }
        self.usage.steps += 1;
        let stock_mol = match self.plan.method {
            Method::Anchored => {
                let t = f64::from(at_ms - self.anchor.at_ms) / 1000.;
                self.call(self.anchor.stock_mol, t, elapsed)?
            }
            Method::Split => {
                let half = f64::from(at_ms - self.position.at_ms) / 2000.;
                let first = self.call(self.position.stock_mol, half, elapsed)?;
                self.call(first, half, elapsed)?
            }
        };
        self.position = State { at_ms, stock_mol };
        if Some(at_ms) == self.plan.switch_ms {
            self.anchor = self.position;
            self.rates.swap(0, 1);
        }
        Ok(())
    }

    // Charge an incomplete underlying write, but do not credit it as a valid row.
    fn transfer(
        &mut self,
        out: &mut impl Write,
        mut bytes: &[u8],
        elapsed: &impl Fn() -> Duration,
    ) -> Check {
        let q = self.plan.job.limits;
        if bytes.len() as u64 > q.output_bytes.saturating_sub(self.usage.trace_bytes) {
            return Err("output_bytes");
        }
        while !bytes.is_empty() {
            time_left(&self.plan, elapsed())?;
            match out.write(bytes) {
                Ok(n) if n > 0 && n <= bytes.len() => {
                    self.usage.trace_bytes += n as u64;
                    bytes = &bytes[n..];
                }
                Err(e) if e.kind() == ErrorKind::Interrupted => continue,
                Err(e) if e.kind() == ErrorKind::InvalidData => return Err("trace_mismatch"),
                _ => return Err("trace_io"),
            }
        }
        Ok(())
    }

    fn sample(&mut self, out: &mut impl Write, elapsed: &impl Fn() -> Duration) -> Check {
        let State {
            at_ms,
            stock_mol: [a, b],
        } = self.position;
        self.row[..4].copy_from_slice(&at_ms.to_le_bytes());
        self.row[4..12].copy_from_slice(&a.to_le_bytes());
        self.row[12..].copy_from_slice(&b.to_le_bytes());
        let row = self.row;
        self.transfer(out, &row, elapsed)?;
        self.hash.update(row);
        self.usage.rows += 1;
        self.usage.last_valid = Some(self.position);
        time_left(&self.plan, elapsed())
    }

    pub fn stream(&mut self, out: &mut impl Write, elapsed: &impl Fn() -> Duration) -> Check {
        self.transfer(out, MAGIC, elapsed)?;
        self.hash.update(MAGIC);
        self.sample(out, elapsed)?;
        for index in 1..self.plan.rows {
            let at = index as u32 * self.plan.sample_ms;
            if let Some(change) = self.plan.switch_ms
                && self.position.at_ms < change
                && change < at
            {
                self.advance(change, elapsed)?;
            }
            self.advance(at, elapsed)?;
            self.sample(out, elapsed)?;
        }
        let digest = std::mem::take(&mut self.hash).finalize();
        self.transfer(out, &digest, elapsed)?;
        if self.usage.steps != self.plan.steps
            || self.usage.evaluations != self.plan.evaluations
            || self.usage.trace_bytes != self.plan.output_bytes
            || self.usage.rows != self.plan.rows
            || self.position.at_ms != self.plan.horizon_ms
        {
            return Err("plan_mismatch");
        }
        time_left(&self.plan, elapsed())
    }
}

#[cfg(test)]
#[path = "../../../../tests/budgets/guards.rs"]
mod guards;
