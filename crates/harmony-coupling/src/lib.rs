//! Fixed synthetic partition of the HARMONY amount network. One AB interface.
//! A trial is evaluated from a copied checkpoint and only a valid window commits.
#![forbid(unsafe_code)]

mod domains;
use domains::{Window, check, exchange, reconcile};
use serde::Serialize;

pub const TICKS_PER_S: u32 = 1024;
pub const SWITCH_TICK: u32 = 15 * TICKS_PER_S / 2;
pub const INTERFACE_TOL_MOL: f64 = 2e-15;
pub const BALANCE_TOL_MOL: f64 = 2e-12;
pub const MAX_TRIALS: u32 = 24;
pub const FREQUENCIES: [u32; 8] = [1, 2, 4, 8, 16, 32, 64, 128];
pub const LOCAL_COUNTS: [[u32; 2]; 4] = [[1, 1], [2, 4], [4, 2], [8, 8]];

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Case {
    Pair,
    Ramp,
    Switch,
    Stiff,
}

impl Case {
    fn end_tick(self) -> u32 {
        if self == Case::Switch {
            15 * TICKS_PER_S
        } else {
            30 * TICKS_PER_S
        }
    }
    fn has_feed(self) -> bool {
        matches!(self, Case::Ramp | Case::Stiff)
    }
    fn twentieths(self, switched: bool) -> [i32; 2] {
        match self {
            Case::Switch if switched => [1, 3],
            Case::Stiff => [300, 100],
            _ => [3, 1],
        }
    }

    fn ab(self, switched: bool) -> [f64; 2] {
        self.twentieths(switched).map(|k| f64::from(k) / 20.)
    }

    // The first audit exposed false passes from subtracting two rounded
    // transfers. Compare the trapezoid residual for the stated decimal
    // rates and actual binary64 endpoint states in exact integer arithmetic.
    fn residual(
        self,
        old: Frame,
        end: u32,
        after: [f64; 2],
        transfer: f64,
    ) -> Result<(bool, f64), Error> {
        const SCALE: i128 = 1i128 << 88;
        const DEN: i128 = 40 * TICKS_PER_S as i128 * SCALE;
        // Exact gate of 2 / 10^15 mol. Integer division floors the bound.
        const MAX_NUM: i128 = 2 * DEN / 1_000_000_000_000_000;
        let encode = |value: f64| -> Result<i128, Error> {
            let scaled = value * SCALE as f64;
            if !value.is_finite() || value.abs() > 64. || scaled.fract() != 0. {
                return Err(Error::ResidualResolution);
            }
            Ok(scaled as i128)
        };
        // At most 300 twentieths per second, 1024 ticks and four stocks
        // bounded by 64 mol. All intermediate magnitudes are below 2^117.
        let [forward, reverse] = self.twentieths(old.switched).map(i128::from);
        let a = encode(old.stocks_mol[0])? + encode(after[0])?;
        let b = encode(old.stocks_mol[1])? + encode(after[1])?;
        let num = (i128::from(end - old.tick) * (forward * a - reverse * b)
            - 40 * i128::from(TICKS_PER_S) * encode(transfer)?)
        .abs();
        Ok((num <= MAX_NUM, num as f64 / DEN as f64))
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Scheme {
    Explicit,
    Implicit,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Error {
    Clock,
    Ownership,
    MismatchedFlux,
    InvalidStock,
    InterfaceNotConverged,
    ResidualResolution,
    Balance,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
pub struct Plan {
    pub case: Case,
    pub scheme: Scheme,
    pub windows_per_second: u32,
    pub local: [u32; 2],
}

impl Plan {
    pub fn start(self) -> Result<Simulation, Error> {
        if !FREQUENCIES.contains(&self.windows_per_second) || !LOCAL_COUNTS.contains(&self.local) {
            return Err(Error::Clock);
        }
        Ok(Simulation {
            plan: self,
            frame: Frame {
                tick: 0,
                stocks_mol: [1., 0., 0.],
                ab_mol: 0.,
                bc_mol: 0.,
                feed_mol: 0.,
                switched: false,
            },
            work: Work::default(),
            windows: 0,
            peaks: Peaks::default(),
        })
    }
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize)]
pub struct Work {
    pub trials: u32,
    pub left_steps: u32,
    pub right_steps: u32,
    pub ab_evaluations: u32,
    pub bc_evaluations: u32,
    pub reconciliations: u32,
}

impl Work {
    fn add(&mut self, other: Self) {
        self.trials += other.trials;
        self.left_steps += other.left_steps;
        self.right_steps += other.right_steps;
        self.ab_evaluations += other.ab_evaluations;
        self.bc_evaluations += other.bc_evaluations;
        self.reconciliations += other.reconciliations;
    }
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize)]
pub struct Peaks {
    pub balance_mol: f64,
    pub trial_count: u32,
    /// Absent for explicit coupling, which performs no fixed point solve.
    pub committed_residual_mol: Option<f64>,
}

#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct Frame {
    pub tick: u32,
    pub stocks_mol: [f64; 3],
    pub ab_mol: f64,
    pub bc_mol: f64,
    pub feed_mol: f64,
    pub switched: bool,
}

impl Frame {
    fn balance(self) -> Result<f64, Error> {
        let [a, b, c] = self.stocks_mol;
        check(&[a, b, c, self.feed_mol])?;
        let residuals = [
            a - 1. - self.feed_mol + self.ab_mol,
            b - self.ab_mol + self.bc_mol,
            c - self.bc_mol,
            a + b + c - 1. - self.feed_mol,
        ];
        if residuals
            .iter()
            .any(|r| !r.is_finite() || r.abs() > BALANCE_TOL_MOL)
        {
            return Err(Error::Balance);
        }
        Ok(residuals.into_iter().map(f64::abs).fold(0., f64::max))
    }
}

/// A complete checkpoint. The internal fields cannot be edited by a caller.
#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct Simulation {
    plan: Plan,
    frame: Frame,
    work: Work,
    windows: u32,
    peaks: Peaks,
}

#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct Failure {
    pub error: Error,
    pub end_tick: u32,
    pub work: Work,
    pub last_residual_mol: Option<f64>,
}

#[derive(Clone, Copy, Debug, PartialEq, Serialize)]
pub struct Step {
    pub frame: Frame,
    pub signed_transfer_mol: f64,
    pub work: Work,
    /// Approaching state under the old rates, only at the discontinuity.
    pub before_switch: Option<Frame>,
    pub residual_mol: Option<f64>,
}

impl Simulation {
    pub fn frame(self) -> Frame {
        self.frame
    }
    pub fn work(self) -> Work {
        self.work
    }

    pub fn advance(&mut self) -> Result<Option<Step>, Failure> {
        self.advance_checked(MAX_TRIALS, false)
    }

    fn advance_checked(&mut self, cap: u32, mismatch: bool) -> Result<Option<Step>, Failure> {
        let start = self.frame.tick;
        if start == self.plan.case.end_tick() {
            return Ok(None);
        }
        let stride = TICKS_PER_S / self.plan.windows_per_second;
        let mut end = (start / stride + 1) * stride;
        if self.plan.case == Case::Switch && !self.frame.switched {
            end = end.min(SWITCH_TICK);
        }
        let mut attempt = Failure {
            error: Error::InterfaceNotConverged,
            end_tick: end,
            work: Work::default(),
            last_residual_mol: None,
        };
        let staged = self.trials(&mut attempt, cap, mismatch);
        match staged {
            Ok((next, step)) => {
                *self = next;
                Ok(Some(step))
            }
            Err(error) => Err(Failure { error, ..attempt }),
        }
    }
    fn trials(
        self,
        attempt: &mut Failure,
        cap: u32,
        mismatch: bool,
    ) -> Result<(Self, Step), Error> {
        let Plan {
            case,
            scheme,
            local: [left_steps, right_steps],
            ..
        } = self.plan;
        let old = self.frame;
        let end = attempt.end_tick;
        let dt = f64::from(end - old.tick) / f64::from(TICKS_PER_S);
        let rates = case.ab(old.switched);
        let [a, b, c] = old.stocks_mol;
        let initial = dt * exchange([a, b], rates);
        let mut transfer = initial;
        let work = &mut attempt.work;
        work.ab_evaluations += 1;
        for _ in 0..cap {
            work.trials += 1;
            let window = Window {
                start: old.tick,
                end,
                transfer,
                case,
            };
            let (new_a, feed, debit) = window.left(a, left_steps, work)?;
            // A private negative control exercises the real commit path.
            let right_window = if mismatch {
                Window {
                    transfer: transfer.next_up(),
                    ..window
                }
            } else {
                window
            };
            let ([new_b, new_c], bc, credit) = right_window.right([b, c], right_steps, work)?;
            work.reconciliations += 1;
            reconcile(transfer, &[debit, credit])?;
            if scheme == Scheme::Implicit {
                let target = (initial + dt * exchange([new_a, new_b], rates)) / 2.;
                work.ab_evaluations += 1;
                let (converged, residual) = case.residual(old, end, [new_a, new_b], transfer)?;
                attempt.last_residual_mol = Some(residual);
                if !converged {
                    transfer = target;
                    continue;
                }
            }
            let mut frame = Frame {
                tick: end,
                stocks_mol: [new_a, new_b, new_c],
                ab_mol: old.ab_mol + transfer,
                bc_mol: old.bc_mol + bc,
                feed_mol: old.feed_mol + feed,
                switched: old.switched,
            };
            let balance = frame.balance()?;
            let before_switch = if case == Case::Switch && end == SWITCH_TICK {
                let before = frame;
                frame.switched = true;
                Some(before)
            } else {
                None
            };
            let mut next = self;
            next.frame = frame;
            next.windows += 1;
            next.work.add(*work);
            next.peaks.trial_count = next.peaks.trial_count.max(work.trials);
            next.peaks.balance_mol = next.peaks.balance_mol.max(balance);
            if let Some(value) = attempt.last_residual_mol {
                next.peaks.committed_residual_mol =
                    Some(next.peaks.committed_residual_mol.unwrap_or(0.).max(value));
            }
            return Ok((
                next,
                Step {
                    frame,
                    signed_transfer_mol: transfer,
                    work: *work,
                    before_switch,
                    residual_mol: attempt.last_residual_mol,
                },
            ));
        }
        Err(Error::InterfaceNotConverged)
    }

    /// Retain integer-second samples plus the one event. The checkpoint at a
    /// failed window is returned separately from the work of the failed attempt.
    pub fn run(mut self) -> Report {
        let start = self;
        let mut samples = vec![self.frame];
        let mut before_switch = None;
        let failure = loop {
            match self.advance() {
                Ok(Some(step)) => {
                    if step.before_switch.is_some() {
                        before_switch = step.before_switch;
                    }
                    if self.frame.tick.is_multiple_of(TICKS_PER_S) || step.before_switch.is_some() {
                        samples.push(self.frame);
                    }
                }
                Ok(None) => break None,
                Err(failure) => break Some(failure),
            }
        };
        Report {
            start,
            samples,
            before_switch,
            committed: self,
            failure,
        }
    }
}

#[derive(Debug, PartialEq, Serialize)]
pub struct Report {
    pub start: Simulation,
    pub samples: Vec<Frame>,
    pub before_switch: Option<Frame>,
    pub committed: Simulation,
    pub failure: Option<Failure>,
}

/// Independent local-clock check with the same right-domain stepper as the coupled run.
pub fn local_probe(substeps: u32) -> Result<[f64; 2], Error> {
    if ![1, 2, 4, 8].contains(&substeps) {
        return Err(Error::Clock);
    }
    let w = Window {
        start: 0,
        end: TICKS_PER_S,
        transfer: 0.15,
        case: Case::Ramp,
    };
    let (end, _, _) = w.right([0., 0.], substeps, &mut Work::default())?;
    Ok(end)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn near_threshold_requires_exact_comparison() {
        let old = Frame {
            tick: 5376,
            stocks_mol: [0.5123958849160672, 0.48760411508393264, 0.],
            ab_mol: 0.,
            bc_mol: 0.,
            feed_mol: 0.,
            switched: false,
        };
        let after = [0.49959608565187086, 0.5004039143481291];
        let transfer = 0.012799799264196452;
        let (pass, r) = Case::Pair.residual(old, 5632, after, transfer).unwrap();
        assert!(!pass && r > INTERFACE_TOL_MOL);
        assert_eq!(
            Case::Pair.residual(old, 5632, after, 1e-50),
            Err(Error::ResidualResolution)
        );
        assert_eq!(
            Case::Pair.residual(old, 5632, [65., 0.], transfer),
            Err(Error::ResidualResolution)
        );
    }

    #[test]
    fn reject_before_commit() {
        let mut sim = Plan {
            case: Case::Switch,
            scheme: Scheme::Implicit,
            windows_per_second: 1,
            local: [2, 4],
        }
        .start()
        .unwrap();
        for _ in 0..7 {
            sim.advance().unwrap();
        }
        let before = serde_json::to_vec(&sim).unwrap();
        let mut checkpoint = sim;
        let failed = sim.advance_checked(MAX_TRIALS, true).unwrap_err();
        assert_eq!(failed.error, Error::MismatchedFlux);
        assert_eq!(failed.work.reconciliations, 1);
        assert_eq!(serde_json::to_vec(&sim).unwrap(), before);
        let limited = sim.advance_checked(1, false).unwrap_err();
        assert_eq!(limited.error, Error::InterfaceNotConverged);
        assert_eq!(limited.end_tick, SWITCH_TICK);
        assert!(limited.last_residual_mol.unwrap() > INTERFACE_TOL_MOL);
        assert_eq!(serde_json::to_vec(&sim).unwrap(), before);
        let retry = sim.advance().unwrap().unwrap();
        assert!(retry.frame.switched);
        assert_eq!(retry, checkpoint.advance().unwrap().unwrap());
    }
}
