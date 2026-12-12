//! Independent local clocks with a common, signed boundary transfer.
use super::{Case, Error, TICKS_PER_S, Work};
use harmony_interactions::{Interaction, Parameters, State, Unit};

#[derive(Debug, Copy, Clone, PartialEq, Eq)]
enum Domain {
    Left,
    Right,
}

#[derive(Debug, Copy, Clone)]
pub(super) struct Posting {
    owner: Domain,
    signed_mol: f64,
}

/// Sum in a binary tree. Every share is the same dyadic subdivision of
/// the proposed amount, so each addition is exact for these inputs.
struct Book {
    owner: Domain,
    pieces: [f64; 8],
    used: usize,
}

impl Book {
    fn new(owner: Domain) -> Self {
        Self {
            owner,
            pieces: [0.; 8],
            used: 0,
        }
    }
    fn add(&mut self, amount: f64) {
        self.pieces[self.used] = amount;
        self.used += 1;
    }
    fn finish(mut self) -> Posting {
        let mut n = self.used;
        debug_assert!(n.is_power_of_two());
        while n > 1 {
            n /= 2;
            for i in 0..n {
                self.pieces[i] = self.pieces[2 * i] + self.pieces[2 * i + 1];
            }
        }
        Posting {
            owner: self.owner,
            signed_mol: self.pieces[0],
        }
    }
}

pub(super) fn reconcile(expected: f64, posts: &[Posting]) -> Result<(), Error> {
    let [left, right] = posts else {
        return Err(Error::Ownership);
    };
    if left.owner != Domain::Left || right.owner != Domain::Right {
        return Err(Error::Ownership);
    }
    if !expected.is_finite() || left.signed_mol != -expected || right.signed_mol != expected {
        return Err(Error::MismatchedFlux);
    }
    Ok(())
}

pub(super) fn exchange(stocks: [f64; 2], rates: [f64; 2]) -> f64 {
    Parameters::Exchange {
        forward_per_s: rates[0],
        reverse_per_s: rates[1],
    }
    .contribution(State {
        unit: Unit::Moles,
        stocks,
    })
    .initial_rate
}

pub(super) fn check(values: &[f64]) -> Result<(), Error> {
    if values.iter().all(|v| v.is_finite() && *v >= 0.) {
        Ok(())
    } else {
        Err(Error::InvalidStock)
    }
}

#[derive(Clone, Copy)]
pub(super) struct Window {
    pub start: u32,
    pub end: u32,
    pub transfer: f64,
    pub case: Case,
}

impl Window {
    pub fn left(
        self,
        mut a: f64,
        count: u32,
        work: &mut Work,
    ) -> Result<(f64, f64, Posting), Error> {
        let ticks = (self.end - self.start) / count;
        let dt = f64::from(ticks) / f64::from(TICKS_PER_S);
        let part = -self.transfer / f64::from(count);
        let mut book = Book::new(Domain::Left);
        let mut feed = 0.;
        let mut clock = self.start;
        for _ in 0..count {
            let time = f64::from(clock) / f64::from(TICKS_PER_S) + dt / 2.;
            let amount = if self.case.has_feed() {
                dt * (0.01 + 0.001 * time)
            } else {
                0.
            };
            work.left_steps += 1;
            a += amount + part;
            check(&[a])?;
            feed += amount;
            book.add(part);
            clock += ticks;
        }
        if clock != self.end {
            return Err(Error::Clock);
        }
        Ok((a, feed, book.finish()))
    }

    pub fn right(
        self,
        [mut b, mut c]: [f64; 2],
        count: u32,
        work: &mut Work,
    ) -> Result<([f64; 2], f64, Posting), Error> {
        let ticks = (self.end - self.start) / count;
        let dt = f64::from(ticks) / f64::from(TICKS_PER_S);
        let part = self.transfer / f64::from(count);
        let rates = if self.case.has_feed() {
            [0.12, 0.03]
        } else {
            [0., 0.]
        };
        let mut book = Book::new(Domain::Right);
        let mut bc = 0.;
        let mut clock = self.start;
        for _ in 0..count {
            work.right_steps += 1;
            let guess = dt * exchange([b, c], rates);
            work.bc_evaluations += 1;
            let mid = [b + (part - guess) / 2., c + guess / 2.];
            check(&mid)?;
            let moved = dt * exchange(mid, rates);
            work.bc_evaluations += 1;
            b += part - moved;
            c += moved;
            check(&[b, c])?;
            bc += moved;
            book.add(part);
            clock += ticks;
        }
        if clock != self.end {
            return Err(Error::Clock);
        }
        Ok(([b, c], bc, book.finish()))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn one_owner_and_two_opposite_postings() {
        for expected in [0.125, -0.125] {
            let a = Posting {
                owner: Domain::Left,
                signed_mol: -expected,
            };
            let b = Posting {
                owner: Domain::Right,
                signed_mol: expected,
            };
            assert_eq!(reconcile(expected, &[a, b]), Ok(()));
            for invalid in [
                vec![],
                vec![b],
                vec![a, a],
                vec![b, b],
                vec![b, a],
                vec![a, b, b],
            ] {
                assert_eq!(reconcile(expected, &invalid), Err(Error::Ownership));
            }
            for bad in [0., -expected, 2. * expected, expected.next_up(), f64::NAN] {
                assert_eq!(
                    reconcile(
                        expected,
                        &[
                            a,
                            Posting {
                                signed_mol: bad,
                                ..b
                            }
                        ]
                    ),
                    Err(Error::MismatchedFlux)
                );
            }
        }
    }
}
