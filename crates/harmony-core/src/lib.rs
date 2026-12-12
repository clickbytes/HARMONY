//! Typed two-port contracts for a single closed interval.
//! Interaction laws read a copy of the initial state. Only the engine posts changes.
#![forbid(unsafe_code)]

pub use harmony_core::scenario::Unit;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Side {
    A,
    B,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Frame {
    Laboratory,
    Moving,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Interval {
    pub start_s: f64,
    pub duration_s: f64,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Port {
    pub side: Side,
    pub unit: Unit,
    pub frame: Frame,
    pub interval: Interval,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct State {
    pub unit: Unit,
    /// Stocks in A, B order.
    pub stocks: [f64; 2],
}

impl State {
    pub fn total(self) -> f64 {
        self.stocks[0] + self.stocks[1]
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Flux {
    Exchange,
    Meter,
}

impl Flux {
    pub const fn id(self) -> &'static str {
        match self {
            Self::Exchange => "harmony.exchange/1",
            Self::Meter => "harmony.meter/1",
        }
    }
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Resource {
    State(Side),
    Reservoir(Side),
    Flux(Flux),
    Event,
    Field,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Owner {
    Store(Side),
    Process(Flux),
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Claim {
    pub resource: Resource,
    pub owner: Owner,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Parameters {
    Exchange {
        forward_per_s: f64,
        reverse_per_s: f64,
    },
    Meter {
        mol_per_s: f64,
    },
}

impl Parameters {
    pub const fn flux(self) -> Flux {
        match self {
            Self::Exchange { .. } => Flux::Exchange,
            Self::Meter { .. } => Flux::Meter,
        }
    }
}

/// A request names the exact built-in. The compiler checks both name and parameter type.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Binding<'a> {
    pub id: &'a str,
    pub parameters: Parameters,
}

impl Binding<'static> {
    pub fn new(parameters: Parameters) -> Self {
        Self {
            id: parameters.flux().id(),
            parameters,
        }
    }
}

/// Rate at cumulative transfer x is initial_rate - feedback_per_s * x.
/// Both laws use the orientation A to B.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Contribution {
    pub initial_rate: f64,
    pub feedback_per_s: f64,
    /// Scale of the rounding discarded in the initial difference of two products.
    pub initial_roundoff: f64,
}

pub trait Interaction {
    fn contribution(&self, initial: State) -> Contribution;
}

impl Interaction for Parameters {
    fn contribution(&self, initial: State) -> Contribution {
        match *self {
            Self::Exchange {
                forward_per_s,
                reverse_per_s,
            } => {
                let [a, b] = initial.stocks;
                let left = forward_per_s * a;
                let right = reverse_per_s * b;
                let initial_rate = left - right;
                // Fused residuals recover the discarded parts of each product.
                // Subtract the smaller magnitude from the larger first (FastTwoSum).
                let product_error =
                    forward_per_s.mul_add(a, -left) - reverse_per_s.mul_add(b, -right);
                let subtraction_error = if left >= right {
                    (left - initial_rate) - right
                } else {
                    left - (right + initial_rate)
                };
                Contribution {
                    initial_rate,
                    initial_roundoff: product_error.abs() + subtraction_error.abs(),
                    feedback_per_s: forward_per_s + reverse_per_s,
                }
            }
            Self::Meter { mol_per_s } => Contribution {
                initial_rate: mol_per_s,
                initial_roundoff: 0.,
                feedback_per_s: 0.0,
            },
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Posting {
    pub flux: Flux,
    /// Signed stock changes in A, B order, in the unit of the observation.
    pub changes: [f64; 2],
}

#[derive(Clone, Debug, PartialEq)]
pub struct Observation {
    pub interval: Interval,
    pub before: State,
    pub after: State,
    pub postings: Vec<Posting>,
    pub residual: f64,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    Unit,
    Frame,
    Time,
    Orientation,
    Ownership,
    UnsupportedResource,
    UnknownLaw,
    DuplicateLaw,
    MissingLaw,
    Domain,
    Exhausted,
    Precision,
    Ledger,
}

pub trait Evolution {
    fn evolve(&self) -> Result<Observation, Error>;
}

/// Check an observed result against the compiled contract, including individual postings.
pub trait Invariant {
    fn check(&self, observation: &Observation) -> Result<(), Error>;
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn independent_contributions_share_one_orientation() {
        let x = State {
            stocks: [2., 4.],
            unit: Unit::Moles,
        };
        let exchange = Parameters::Exchange {
            forward_per_s: 0.25,
            reverse_per_s: 0.5,
        };
        let meter = Parameters::Meter { mol_per_s: 0.125 };
        assert_eq!(
            exchange.contribution(x),
            Contribution {
                initial_rate: -1.5,
                feedback_per_s: 0.75,
                initial_roundoff: 0.,
            }
        );
        assert_eq!(
            meter.contribution(x),
            Contribution {
                initial_rate: 0.125,
                feedback_per_s: 0.,
                initial_roundoff: 0.,
            }
        );
        assert_eq!(
            meter.contribution(State {
                stocks: [0., 0.],
                ..x
            }),
            meter.contribution(x)
        );
        assert_ne!(Binding::new(exchange).id, Binding::new(meter).id);
    }
}
