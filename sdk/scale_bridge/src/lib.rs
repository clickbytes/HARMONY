//! Two-cell restrictions and unweighted sets of admissible initial states.
//! The integer grid is an input representation. It imposes no rounding on
//! evolved quantities or on the continuous EI-0001 error guarantee.
#![forbid(unsafe_code)]

mod closure;
pub use closure::*;
use harmony_reduction_pair::{Experiment, Information, PPM};
pub use harmony_reduction_pair::{Rates, Reading};

/// Two ordered cells with integrated stocks. In the thermal profile the
/// amounts are excess energies above the same 300 K reference.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Cells {
    Chemical { a_umol: [u32; 2], b_umol: [u32; 2] },
    Thermal { excess_mj: [u32; 2] },
}

/// The restricted state never includes a preparation label.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Total {
    Chemical { a_umol: u32, b_umol: u32 },
    Thermal { excess_mj: u32 },
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Constraint {
    Unobserved,
    /// Only for one mole of A, initially no B. The fraction is in ppm.
    FirstFraction(Reading),
    FirstEnergyMillijoules {
        lower: u32,
        upper: u32,
    },
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    Overflow,
    IncompatibleConstraint,
    InvalidBounds,
    OutsideEnsemble,
    UnsupportedSpace,
    UnsupportedTime,
    UnsupportedEnergy,
    UnsupportedModel,
    UnsupportedPreparation,
    UnsupportedObservable,
    MissingLocalState,
    PointExcluded { minimax_fmol: [u64; 2] },
    Unresolved,
}

fn combine([a, b]: [u32; 2]) -> Result<u32, Error> {
    a.checked_add(b).ok_or(Error::Overflow)
}

impl Cells {
    pub fn restrict(self) -> Result<Total, Error> {
        match self {
            Cells::Chemical { a_umol, b_umol } => Ok(Total::Chemical {
                a_umol: combine(a_umol)?,
                b_umol: combine(b_umol)?,
            }),
            Cells::Thermal { excess_mj } => Ok(Total::Thermal {
                excess_mj: combine(excess_mj)?,
            }),
        }
    }
}

/// A discrete set, without a prior or a preferred member. Storage is constant
/// even for two stocks of u32::MAX, where there are 2^64 allocations.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Ensemble {
    total: Total,
    constraint: Constraint,
    // Range of A or thermal excess in cell 1. B has no additional constraint.
    first: [u32; 2],
}

impl Total {
    /// Enumerate admissible preparations, never a recovered microstate.
    pub fn prolong(self, constraint: Constraint) -> Result<Ensemble, Error> {
        use Constraint::*;
        let first = match (self, constraint) {
            (Self::Chemical { a_umol, .. }, Unobserved) => [0, a_umol],
            (Self::Thermal { excess_mj }, Unobserved) => [0, excess_mj],
            (Self::Thermal { excess_mj }, FirstEnergyMillijoules { lower, upper }) => {
                if lower > upper || upper > excess_mj {
                    return Err(Error::InvalidBounds);
                }
                [lower, upper]
            }
            (
                Self::Chemical {
                    a_umol: 1_000_000,
                    b_umol: 0,
                },
                FirstFraction(r),
            ) => {
                // Only the input span is used. It is independent of kinetics.
                // With exactly one mole of A, one ppm corresponds to one micromole.
                const _: () = assert!(PPM == 1_000_000);
                Experiment::new(Rates::Equal)
                    .assess(Information::Additional(r))
                    .slow_fraction_ppm
            }
            _ => return Err(Error::IncompatibleConstraint),
        };
        Ok(Ensemble {
            total: self,
            constraint,
            first,
        })
    }
}

impl Ensemble {
    pub fn total(self) -> Total {
        self.total
    }

    pub fn constraint(self) -> Constraint {
        self.constraint
    }

    fn columns(self) -> u128 {
        match self.total {
            Total::Chemical { b_umol, .. } => u128::from(b_umol) + 1,
            Total::Thermal { .. } => 1,
        }
    }

    pub fn cardinality(self) -> u128 {
        (u128::from(self.first[1] - self.first[0]) + 1) * self.columns()
    }

    /// Zero-based ordering by the first cell's A then B, or its energy.
    /// No allocation or iteration over preceding members is needed.
    pub fn member(self, index: u128) -> Result<Cells, Error> {
        if index >= self.cardinality() {
            return Err(Error::OutsideEnsemble);
        }
        // Construction and the index check prove quotient and remainder fit.
        let first = self.first[0] + (index / self.columns()) as u32;
        Ok(match self.total {
            Total::Chemical { a_umol, b_umol } => {
                let b = (index % self.columns()) as u32;
                Cells::Chemical {
                    a_umol: [first, a_umol - first],
                    b_umol: [b, b_umol - b],
                }
            }
            Total::Thermal { excess_mj } => Cells::Thermal {
                excess_mj: [first, excess_mj - first],
            },
        })
    }
}
