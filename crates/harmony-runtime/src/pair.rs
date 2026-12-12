//! A scheduled change ends a physical interval. Sampling never restarts it.
use crate::{Clock, Program};
use harmony_composer::{
    BALANCE_LIMIT, Binding, Evolution, Parameters, Request, State, Unit, compile,
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

#[derive(Clone, Copy, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Rates {
    forward_per_ks: u16,
    reverse_per_ks: u16,
    meter_mmol_per_s: i16,
}
impl Rates {
    fn validate(self) -> Result<(), &'static str> {
        if self.forward_per_ks > 250
            || self.reverse_per_ks > 250
            || self.meter_mmol_per_s.unsigned_abs() > 250
        {
            return Err("unsupported rate");
        }
        Ok(())
    }
    fn exchange(self) -> Parameters {
        Parameters::Exchange {
            forward_per_s: f64::from(self.forward_per_ks) / 1000.,
            reverse_per_s: f64::from(self.reverse_per_ks) / 1000.,
        }
    }
    fn meter(self) -> Parameters {
        Parameters::Meter {
            mol_per_s: f64::from(self.meter_mmol_per_s) / 1000.,
        }
    }
}

#[derive(Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Initial {
    stock_mmol: [u16; 2],
    rates: Rates,
    cutoff_a_mmol: Option<u16>,
}

fn seconds(t: u32) -> f64 {
    f64::from(t) / 1000.
}

struct Segment {
    start_ms: u32,
    exact_a_umol: Option<i64>,
    initial: State,
    rates: Rates,
}

impl Segment {
    fn at(&self, dt: f64, work: &mut Work) -> Result<State, &'static str> {
        if dt == 0. {
            return Ok(self.initial);
        }
        let mut laws = Vec::with_capacity(2);
        if self.rates.forward_per_ks != 0 || self.rates.reverse_per_ks != 0 {
            laws.push(Binding::new(self.rates.exchange()));
        }
        if self.rates.meter_mmol_per_s != 0 || laws.is_empty() {
            laws.push(Binding::new(self.rates.meter()));
        }
        let req = Request::laboratory(self.initial, dt, laws);
        let plan = compile(&req).map_err(|_| "interval outside composition domain")?;
        // Exact cancellation is decidable for integer inputs even when the
        // floating-point component rates differ in their last bit.
        if self.stationary() {
            work.stationary += 1;
            return Ok(self.initial);
        }
        work.solves += 1;
        let out = plan
            .evolve()
            .map_err(|_| "unsupported precision or inventory")?;
        if (out.after.total() - 1.).abs() > BALANCE_LIMIT {
            return Err("pair balance failed");
        }
        Ok(out.after)
    }

    fn k(&self) -> i64 {
        i64::from(self.rates.forward_per_ks) + i64::from(self.rates.reverse_per_ks)
    }

    fn forcing(&self) -> i64 {
        i64::from(self.rates.reverse_per_ks) - i64::from(self.rates.meter_mmol_per_s)
    }

    fn stationary(&self) -> bool {
        self.exact_a_umol
            .is_some_and(|a| self.k() * a == self.forcing() * 1_000_000)
    }

    // One mmol/s times one millisecond is one micromole. Exact phase
    // information survives a zero-duration event, a fixed point or any
    // pure-meter span. A nonstationary exchange loses this integer witness.
    fn exact_end(&self, span_ms: u32) -> Option<i64> {
        let a = self.exact_a_umol?;
        if span_ms == 0 || self.stationary() {
            Some(a)
        } else if self.k() == 0 {
            Some(a - i64::from(self.rates.meter_mmol_per_s) * i64::from(span_ms))
        } else {
            None
        }
    }

    /// The signed transfer satisfies x'=j-s*x. Only one first passage is
    /// possible on a constant interval. Evaluate the rate AT the threshold
    /// in integers to retain precision for roots near equilibrium.
    fn crossing(&self, threshold_mmol: u16, span_ms: u32) -> Result<Option<f64>, &'static str> {
        let threshold = i64::from(threshold_mmol) * 1000;
        let gap_umol = if let Some(a) = self.exact_a_umol {
            let remaining = a - threshold;
            if remaining <= 0 {
                return Ok(Some(0.));
            }
            if self.k() == 0 {
                let rate = i64::from(self.rates.meter_mmol_per_s);
                if rate <= 0 || remaining > rate * i64::from(span_ms) {
                    return Ok(None);
                }
                // Compare exact integers before converting the event timestamp.
                return Ok(Some(remaining as f64 / (rate * 1000) as f64));
            }
            remaining as f64
        } else {
            let gap = self.initial.stocks[0] - f64::from(threshold_mmol) / 1000.;
            if gap <= BALANCE_LIMIT {
                return Err("ambiguous initial guard");
            }
            gap * 1_000_000.
        };
        let k = self.k();
        let q = k * i64::from(threshold_mmol) - 1000 * self.forcing();
        if q <= 0 || span_ms == 0 {
            return Ok(None);
        }
        let time = if k == 0 {
            gap_umol / q as f64
        } else {
            (gap_umol * k as f64 / (1000. * q as f64)).ln_1p() * 1000. / k as f64
        };
        if !time.is_finite() || time <= 0. {
            return Err("unresolved crossing");
        }
        let span = seconds(span_ms);
        if self.exact_a_umol.is_none() {
            // Sensitivity screen, not an error estimate. With no integer
            // witness, perturb A by the full stock error budget. On a
            // decreasing interval dt_hit/dA = 1 / j(A); use the smaller rate.
            let stock_budget = 2e-12;
            let rate_min = q as f64 * 1e-6 + k as f64 * 1e-3 * (gap_umol * 1e-6 - stock_budget);
            let shift = stock_budget / rate_min;
            if time <= span + shift && shift > 2e-10 {
                return Err("unsupported cutoff conditioning");
            }
        }
        // Reject uncertain order at ANY potential millisecond, independently
        // of which instants the observer requests. Never snap to a sample.
        if time <= span + 2e-10 && (time - (time * 1000.).round() / 1000.).abs() <= 2e-10 {
            return Err("unresolved crossing order");
        }
        Ok((time <= span).then_some(time))
    }
}

#[derive(Default)]
struct Work {
    solves: u32,
    stationary: u32,
}

#[derive(Default)]
struct Trace {
    samples: Vec<Value>,
    events: Vec<Value>,
    work: Work,
}

impl Trace {
    fn emit(&mut self, at_ms: u32, x: State) {
        self.samples
            .push(json!({"at_ms":at_ms,"stock_mol":x.stocks}));
    }
    fn finish(self, t: f64, x: State, why: &str) -> Value {
        json!({"events":self.events,"samples":self.samples,"final":{"seconds":t,"stock_mol":x.stocks},
               "termination":why,"interval_solves":self.work.solves,
               "stationary_evaluations":self.work.stationary})
    }
}

pub(crate) fn execute(p: Program<Initial, Rates>) -> Result<Value, &'static str> {
    let [a, b] = p.initial.stock_mmol;
    if u32::from(a) + u32::from(b) != 1000
        || p.initial
            .cutoff_a_mmol
            .is_some_and(|x| !(1..=1000).contains(&x))
    {
        return Err("invalid amount or terminal guard");
    }
    p.initial.rates.validate()?;
    for e in &p.events {
        e.action.validate()?;
    }
    let cutoff = p.initial.cutoff_a_mmol.map(|m| f64::from(m) / 1000.);
    let mut trace = Trace::default();
    let mut clock = Clock::new(&p);
    let mut segment = Segment {
        start_ms: 0,
        exact_a_umol: Some(i64::from(a) * 1000),
        initial: State {
            unit: Unit::Moles,
            stocks: [f64::from(a) / 1000., f64::from(b) / 1000.],
        },
        rates: p.initial.rates,
    };
    for next in p.events.iter().map(Some).chain(std::iter::once(None)) {
        let end_ms = next.map_or(p.horizon_ms, |e| e.at_ms);
        let span = seconds(end_ms - segment.start_ms);
        let stop = p
            .initial
            .cutoff_a_mmol
            .map(|h| segment.crossing(h, end_ms - segment.start_ms))
            .transpose()?
            .flatten();
        let dt = stop.unwrap_or(span);
        let state = segment.at(dt, &mut trace.work)?;
        // Sampling at a scheduled change is deferred to its right-hand interval.
        // A terminal instant on the grid is emitted once, even at time zero.
        let limit = end_ms + u32::from(stop.is_some() || next.is_none());
        for stamp in clock.before(limit) {
            let offset = seconds(stamp - segment.start_ms);
            if offset > dt {
                break;
            }
            let sampled = if offset == dt {
                state
            } else {
                segment.at(offset, &mut trace.work)?
            };
            trace.emit(stamp, sampled);
        }
        if let Some(t) = stop {
            let time = if t == span {
                seconds(end_ms)
            } else {
                seconds(segment.start_ms) + t
            };
            if t > 0. && (state.stocks[0] - cutoff.unwrap()).abs() > BALANCE_LIMIT {
                return Err("cutoff residual exceeds limit");
            }
            trace.events.push(
                json!({"kind":"cutoff","seconds":time,"before_mol":state.stocks,
                "after_mol":state.stocks,"rates":segment.rates}),
            );
            return Ok(trace.finish(time, state, "cutoff"));
        }
        if cutoff.is_some_and(|h| state.stocks[0] <= h) {
            return Err("unresolved cutoff ordering");
        }
        if let Some(change) = next {
            trace
                .events
                .push(json!({"kind":"rates","seconds":seconds(end_ms),
                "priority":change.priority,"before_mol":state.stocks,"after_mol":state.stocks,
                "before_rates":segment.rates,"after_rates":change.action}));
            segment = Segment {
                start_ms: end_ms,
                exact_a_umol: segment.exact_end(end_ms - segment.start_ms),
                initial: state,
                rates: change.action,
            };
        } else {
            return Ok(trace.finish(seconds(end_ms), state, "horizon"));
        }
    }
    unreachable!("calendar has a horizon")
}
