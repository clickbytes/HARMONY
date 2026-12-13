//! Selection for one observable of the reviewed two-cell experiment at 1 s.
//! A price is a calibration quote, never a hard real-time guarantee.
#![forbid(unsafe_code)]
pub use harmony_reduction_pair::Rates;
use harmony_reduction_pair::{Experiment, FMOL_PER_MOL, Information, LIMIT_FMOL, Reading};
use serde::Serialize;

#[derive(Clone, Copy, PartialEq, Eq, Debug, Serialize)]
pub enum Target {
    Total,
    RemainingA,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Serialize)]
pub enum Tolerance {
    Tight,
    Loose,
}

impl Tolerance {
    pub fn fmol(self) -> u64 {
        match self {
            Self::Tight => 1000,
            Self::Loose => LIMIT_FMOL,
        }
    }
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Query {
    rates: Rates,
    target: Target,
    tolerance: Tolerance,
    // None reveals only the total. There is deliberately no field for truth.
    reading_ppm: Option<[u32; 2]>,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Serialize)]
pub enum Error {
    Unassigned,
    Price,
    Ineligible,
    Numerical,
}

impl Query {
    pub fn new(
        rates: Rates,
        target: Target,
        tolerance: Tolerance,
        reading_ppm: Option<[u32; 2]>,
    ) -> Result<Self, Error> {
        if let Some([p, r]) = reading_ppm {
            match (p, r) {
                (p, 0)
                    if p <= 1_000_000 && (p.is_multiple_of(15625) || matches!(p, 1 | 999999)) => {}
                (500000, 1 | 30000 | 31437 | 31438 | 40000 | 500000)
                | (0 | 1_000_000, 1 | 60000) => {}
                _ => return Err(Error::Unassigned),
            }
        }
        Ok(Self {
            rates,
            target,
            tolerance,
            reading_ppm,
        })
    }
    fn info(self) -> Information {
        match self.reading_ppm {
            Some([p, r]) => Information::Additional(Reading::new(p, r).expect("checked range")),
            None => Information::Pooled,
        }
    }
    fn exact(self) -> Option<u32> {
        match self.reading_ppm {
            Some([p, 0]) => Some(p),
            _ => None,
        }
    }
    pub fn target(self) -> Target {
        self.target
    }
    pub fn rates(self) -> Rates {
        self.rates
    }
    pub fn exact_ppm(self) -> Option<u32> {
        self.exact()
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Serialize)]
#[repr(usize)]
pub enum Method {
    Invariant,
    Grouped,
    Enclosure,
    Resolved,
}

pub const METHODS: [Method; 4] = [
    Method::Invariant,
    Method::Grouped,
    Method::Enclosure,
    Method::Resolved,
];

#[derive(Clone, Copy, PartialEq, Eq, Debug, Serialize)]
pub enum Gate {
    Eligible,
    WrongObservable,
    UnequalRates,
    NeedsExactSplit,
    PointExcluded,
    Unresolved,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Prices([u64; 4]);

impl Prices {
    pub fn new(raw: [u64; 4]) -> Result<Self, Error> {
        if raw.contains(&0) {
            return Err(Error::Price);
        }
        Ok(Self(raw))
    }
    pub fn table(self) -> [u64; 4] {
        self.0
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Serialize)]
pub enum Outcome {
    Selected,
    OverBudget,
    NoSupportedPoint,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Choice {
    pub outcome: Outcome,
    pub method: Option<Method>,
    pub quote: Option<u64>,
    pub tied_mask: u8,
    pub information_excludes_point: bool,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Eligibility {
    pub gates: [Gate; 4],
    pub error_fmol: Option<[u64; 2]>,
}

impl Eligibility {
    fn select(self, prices: Prices, budget: u64) -> Choice {
        let mut chosen = None;
        let mut quote = None;
        let mut tied_mask = 0;
        for method in METHODS {
            let i = method as usize;
            let price = prices.0[i];
            if self.gates[i] != Gate::Eligible || price > budget {
                continue;
            }
            if quote.is_none_or(|q| price < q) {
                chosen = Some(method);
                quote = Some(price);
                tied_mask = 1 << i;
            } else if Some(price) == quote {
                tied_mask |= 1 << i;
            }
        }
        let outcome = if chosen.is_some() {
            Outcome::Selected
        } else if self.gates.contains(&Gate::Eligible) {
            Outcome::OverBudget
        } else {
            Outcome::NoSupportedPoint
        };
        Choice {
            outcome,
            method: chosen,
            quote,
            tied_mask,
            information_excludes_point: self.gates[Method::Enclosure as usize]
                == Gate::PointExcluded,
        }
    }
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Answer {
    pub amount_mol: f64,
    pub max_balance_mol: f64,
}

fn mol(fmol: u64) -> f64 {
    fmol as f64 / FMOL_PER_MOL as f64
}

#[derive(Debug)]
pub struct Selector {
    equal: Experiment,
    unequal: Experiment,
}

impl Default for Selector {
    fn default() -> Self {
        Self {
            equal: Experiment::new(Rates::Equal),
            unequal: Experiment::new(Rates::Unequal),
        }
    }
}

impl Selector {
    fn model(&self, q: Query) -> Experiment {
        match q.rates {
            Rates::Equal => self.equal,
            Rates::Unequal => self.unequal,
        }
    }
    pub fn eligibility(&self, q: Query) -> Eligibility {
        use Gate::*;
        let bounds = (q.target == Target::RemainingA)
            .then(|| self.model(q).assess(q.info()).minimax_error_fmol);
        let enclosure = match bounds {
            Some([_, hi]) if hi <= q.tolerance.fmol() => Eligible,
            Some([lo, _]) if lo > q.tolerance.fmol() => PointExcluded,
            Some(_) => Unresolved,
            None => Eligible,
        };
        Eligibility {
            gates: [
                if q.target == Target::Total {
                    Eligible
                } else {
                    WrongObservable
                },
                if q.rates == Rates::Equal {
                    Eligible
                } else {
                    UnequalRates
                },
                enclosure,
                if q.exact().is_some() {
                    Eligible
                } else {
                    NeedsExactSplit
                },
            ],
            error_fmol: bounds,
        }
    }
    pub fn decide(&self, q: Query, prices: Prices, budget: u64) -> (Eligibility, Choice) {
        let e = self.eligibility(q);
        (e, e.select(prices, budget))
    }
    pub fn choose(&self, q: Query, prices: Prices, budget: u64) -> Choice {
        self.decide(q, prices, budget).1
    }

    /// Evaluate only with the supplied information. Direct calls still check
    /// applicability, including the particular error bound on a species point.
    pub fn evaluate(&self, q: Query, method: Method) -> Result<Answer, Error> {
        let answer = match method {
            Method::Invariant if q.target == Target::Total => Answer {
                amount_mol: 1.,
                max_balance_mol: 0.,
            },
            Method::Grouped if q.rates == Rates::Equal => {
                let [a, b] = harmony_core::exchange(1., 0., 1., 0., 1.).ok_or(Error::Numerical)?;
                Answer {
                    amount_mol: if q.target == Target::Total { a + b } else { a },
                    max_balance_mol: (a + b - 1.).abs(),
                }
            }
            Method::Enclosure => {
                let evidence = self.model(q).assess(q.info());
                let [lo, hi] = evidence.remaining_a_fmol;
                if q.target == Target::Total {
                    // The endpoints have different complementary B amounts.
                    // Do not add two independent extrema.
                    let paired = |a| mol(a) + mol(FMOL_PER_MOL - a);
                    Answer {
                        amount_mol: paired(lo),
                        max_balance_mol: (paired(lo) - 1.).abs().max((paired(hi) - 1.).abs()),
                    }
                } else {
                    if evidence.minimax_error_fmol[1] > q.tolerance.fmol() {
                        return Err(Error::Ineligible);
                    }
                    let point = evidence.supported_point_fmol.ok_or(Error::Numerical)?;
                    let a = mol(point);
                    Answer {
                        amount_mol: a,
                        max_balance_mol: (a + mol(FMOL_PER_MOL - point) - 1.).abs(),
                    }
                }
            }
            Method::Resolved => {
                let p = q.exact().ok_or(Error::Ineligible)?;
                let prepared = self.model(q).fine(p).map_err(|_| Error::Numerical)?;
                let [a, b] = prepared.pooled_mol;
                Answer {
                    amount_mol: if q.target == Target::Total { a + b } else { a },
                    max_balance_mol: prepared
                        .residuals_mol
                        .into_iter()
                        .map(f64::abs)
                        .fold(0., f64::max),
                }
            }
            _ => return Err(Error::Ineligible),
        };
        if !answer.max_balance_mol.is_finite()
            || answer.max_balance_mol > 1e-12
            || !(0.0..=1.0 + 1e-12).contains(&answer.amount_mol)
        {
            return Err(Error::Numerical);
        }
        Ok(answer)
    }
    pub fn answer(
        &self,
        q: Query,
        prices: Prices,
        budget: u64,
    ) -> Result<(Choice, Option<Answer>), Error> {
        let choice = self.choose(q, prices, budget);
        let value = choice.method.map(|m| self.evaluate(q, m)).transpose()?;
        Ok((choice, value))
    }
}
