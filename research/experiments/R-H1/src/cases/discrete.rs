//! A scalar relation and a one-event capacity rule. Execution is owned by the engine.
use super::*;

pub fn circuit(source: f64, [r1, r2]: [f64; 2]) -> Model {
    Model {
        layout: Layout {
            relation: "source -> R1 -> R2 -> return",
            state: &[("current", "A")],
            observations: &[
                ("drop_1", "V"),
                ("drop_2", "V"),
                ("power_1", "W"),
                ("power_2", "W"),
                ("source", "W"),
            ],
            checks: &[(("loop", "V"), 2e-12), (("signed_power", "W"), 2e-12)],
        },
        clock: Clock {
            hz: 1,
            end: 0,
            stride: 1,
        },
        rule: Rule::Linear {
            coefficient: r1 + r2,
            rhs: source,
        },
        observe: Box::new(move |_, state| {
            let &[i] = state.real()? else {
                return Err("wrong circuit state");
            };
            let (u, w) = (r1 * i, r2 * i);
            let (p, q, s) = (u * i, w * i, -source * i);
            Ok(Readings {
                values: vec![u, w, p, q, s],
                residuals: vec![u + w - source, p + q + s],
            })
        }),
    }
}

fn transition(before: &[u32], code: i8) -> Result<Vec<u32>> {
    // All counters start at zero and the engine admits at most 64 events.
    let &[n, a, r, d] = before else {
        return Err("wrong counter layout");
    };
    match (code, n) {
        (1, 0) => Ok(vec![1, a + 1, r, d]),
        (1, 1) => Ok(vec![1, a + 1, r + 1, d]),
        (-1, 1) => Ok(vec![0, a, r, d + 1]),
        (-1, 0) => Err("departure from empty queue"),
        _ => Err("invalid transition"),
    }
}

pub fn queue(end: u32, events: Vec<Event>) -> Model {
    Model {
        layout: Layout {
            relation: "arrival -> single slot -> departure",
            state: &[
                ("occupancy", "count"),
                ("arrivals", "count"),
                ("rejected", "count"),
                ("departures", "count"),
            ],
            observations: &[],
            checks: &[(("accounted", "count"), 0.)],
        },
        clock: Clock {
            hz: 1000,
            end,
            stride: 500,
        },
        rule: Rule::Calendar {
            initial: vec![0; 4],
            events,
            jump: transition,
        },
        observe: Box::new(|_, state| {
            let &[n, a, r, d] = state.count()? else {
                return Err("wrong counter layout");
            };
            if n > 1 {
                return Err("capacity exceeded");
            }
            Ok(Readings {
                values: vec![],
                residuals: vec![f64::from(a) - f64::from(n + r + d)],
            })
        }),
    }
}
