//! Experimental representation for R-H1. No domain dispatch or file access.
use serde::Serialize;

pub type Result<T> = std::result::Result<T, &'static str>;
pub type Field = (&'static str, &'static str);
pub type Rate = Box<dyn Fn(f64, &[f64]) -> Vec<f64>>;
pub type Jump = fn(&[u32], i8) -> Result<Vec<u32>>;
pub type Observe = Box<dyn Fn(f64, &State) -> Result<Readings>>;

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum State {
    Real(Vec<f64>),
    Count(Vec<u32>),
}

impl State {
    pub fn real(&self) -> Result<&[f64]> {
        match self {
            Self::Real(x) => Ok(x),
            Self::Count(_) => Err("expected real state"),
        }
    }

    pub fn count(&self) -> Result<&[u32]> {
        match self {
            Self::Count(x) => Ok(x),
            Self::Real(_) => Err("expected integer state"),
        }
    }
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Event {
    pub tick: u32,
    pub priority: u32,
    pub code: i8,
}

pub enum Rule {
    Flow {
        initial: Vec<f64>,
        rate: Rate,
    },
    Linear {
        coefficient: f64,
        rhs: f64,
    },
    Calendar {
        initial: Vec<u32>,
        events: Vec<Event>,
        jump: Jump,
    },
}

#[derive(Debug, Serialize)]
pub struct Readings {
    pub values: Vec<f64>,
    pub residuals: Vec<f64>,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Clock {
    pub hz: u32,
    pub end: u32,
    pub stride: u32,
}

#[derive(Debug, Serialize)]
pub struct Layout {
    pub relation: &'static str,
    pub state: &'static [Field],
    pub observations: &'static [Field],
    pub checks: &'static [(Field, f64)],
}

pub struct Model {
    pub layout: Layout,
    pub clock: Clock,
    pub rule: Rule,
    pub observe: Observe,
}

#[derive(Debug, Serialize)]
pub struct Sample {
    pub tick: u32,
    pub state: State,
    pub readings: Readings,
}

#[derive(Debug, Serialize)]
pub struct Change {
    pub event: Event,
    pub before: Vec<u32>,
    pub after: Vec<u32>,
}

#[derive(Debug, Default, Serialize)]
pub struct Work {
    pub derivative_calls: u32,
    pub scalar_solves: u32,
    pub transitions: u32,
    pub projections: u32,
}

#[derive(Debug, Serialize)]
pub struct Trace {
    pub layout: Layout,
    pub clock: Clock,
    pub samples: Vec<Sample>,
    pub changes: Vec<Change>,
    pub work: Work,
}

fn vector(x: &[f64], size: usize) -> Result<()> {
    if x.len() != size || x.iter().any(|v| !v.is_finite()) {
        return Err("invalid real vector");
    }
    Ok(())
}

fn rk4(x: &[f64], t: f64, h: f64, rate: &Rate) -> Result<Vec<f64>> {
    let eval = |time, at: &[f64]| -> Result<Vec<f64>> {
        vector(at, x.len())?;
        let d = rate(time, at);
        vector(&d, x.len())?;
        Ok(d)
    };
    let stage =
        |d: &[f64], dt| -> Vec<f64> { x.iter().zip(d).map(|(&v, &k)| v + dt * k).collect() };
    let half = h / 2.;
    let a = eval(t, x)?;
    let b = eval(t + half, &stage(&a, half))?;
    let c = eval(t + half, &stage(&b, half))?;
    let d = eval(t + h, &stage(&c, h))?;
    let next: Vec<_> = (0..x.len())
        .map(|i| x[i] + h * ((a[i] + 2. * (b[i] + c[i]) + d[i]) / 6.))
        .collect();
    vector(&next, x.len())?;
    Ok(next)
}

fn check_layout(layout: &Layout) -> Result<()> {
    let mut names = std::collections::BTreeSet::new();
    if layout.relation.is_empty() || layout.state.is_empty() || layout.checks.is_empty() {
        return Err("incomplete layout");
    }
    for (name, unit) in layout
        .state
        .iter()
        .chain(layout.observations)
        .chain(layout.checks.iter().map(|(f, _)| f))
    {
        if name.is_empty() || unit.is_empty() || !names.insert(name) {
            return Err("unidentified or duplicate field");
        }
    }
    if layout
        .checks
        .iter()
        .any(|(_, limit)| !limit.is_finite() || *limit < 0.)
    {
        return Err("invalid limit");
    }
    Ok(())
}

pub fn run(model: Model) -> Result<Trace> {
    let Model {
        layout,
        clock,
        mut rule,
        observe,
    } = model;
    check_layout(&layout)?;
    let Clock { hz, end, stride } = clock;
    if hz == 0 || end > 32768 || stride == 0 || !end.is_multiple_of(stride) || end / stride >= 512 {
        return Err("invalid or excessive clock");
    }
    let n = layout.state.len();
    let mut work = Work::default();
    let mut state = match &mut rule {
        Rule::Flow { initial, .. } => {
            vector(initial, n)?;
            State::Real(initial.clone())
        }
        Rule::Linear { coefficient, rhs } => {
            if n != 1 || end != 0 || !coefficient.is_finite() || *coefficient <= 0. {
                return Err("unsupported scalar relation");
            }
            let solution = *rhs / *coefficient;
            if !solution.is_finite() || (*rhs != 0. && !solution.is_normal()) {
                return Err("unresolved linear solution");
            }
            work.scalar_solves = 1;
            State::Real(vec![solution])
        }
        Rule::Calendar {
            initial, events, ..
        } => {
            if initial.len() != n || events.len() > 64 || events.iter().any(|e| e.tick > end) {
                return Err("invalid calendar");
            }
            events.sort_unstable_by_key(|e| (e.tick, e.priority));
            if events
                .windows(2)
                .any(|p| p[0].tick == p[1].tick && p[0].priority == p[1].priority)
            {
                return Err("ambiguous time and priority");
            }
            State::Count(initial.clone())
        }
    };
    let h = 1. / f64::from(hz);
    let mut samples = Vec::new();
    let mut changes = Vec::new();
    for tick in 0..=end {
        let t = f64::from(tick) / f64::from(hz);
        if let Rule::Calendar { events, jump, .. } = &rule {
            while let Some(&event) = events.get(changes.len()).filter(|e| e.tick == tick) {
                let before = state.count()?;
                let after = jump(before, event.code)?;
                if after.len() != n {
                    return Err("changed integer layout");
                }
                changes.push(Change {
                    event,
                    before: before.to_vec(),
                    after: after.clone(),
                });
                state = State::Count(after);
                work.transitions += 1;
            }
        }
        if tick.is_multiple_of(stride) {
            let readings = observe(t, &state)?;
            vector(&readings.values, layout.observations.len())?;
            vector(&readings.residuals, layout.checks.len())?;
            for (residual, (_, limit)) in readings.residuals.iter().zip(layout.checks) {
                if residual.abs() > *limit {
                    return Err("invariant violated");
                }
            }
            work.projections += 1;
            samples.push(Sample {
                tick,
                state: state.clone(),
                readings,
            });
        }
        if tick < end
            && let Rule::Flow { rate, .. } = &rule
        {
            state = State::Real(rk4(state.real()?, t, h, rate)?);
            work.derivative_calls += 4;
        }
    }
    Ok(Trace {
        layout,
        clock,
        samples,
        changes,
        work,
    })
}
