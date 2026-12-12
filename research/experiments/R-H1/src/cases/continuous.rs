//! Instantaneous rates and observable checks only.
use super::*;
use harmony_interactions::{Interaction, Parameters, State, Unit};

fn transfer(rates: [f64; 2], stocks: [f64; 2]) -> f64 {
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

fn material_clock(hz: u32) -> Clock {
    Clock {
        hz,
        end: 30 * hz,
        stride: hz,
    }
}

pub fn pair([a0, b0]: [f64; 2], rates: [f64; 2], hz: u32) -> Model {
    Model {
        layout: Layout {
            relation: "A <-> B",
            state: &[("A", "mol"), ("B", "mol"), ("AB", "mol")],
            observations: &[("total", "mol")],
            checks: &[
                (("balance_A", "mol"), 2e-12),
                (("balance_B", "mol"), 2e-12),
                (("closed", "mol"), 2e-12),
            ],
        },
        clock: material_clock(hz),
        rule: Rule::Flow {
            initial: vec![a0, b0, 0.],
            rate: Box::new(move |_, s| {
                let ab = transfer(rates, [s[0], s[1]]);
                vec![-ab, ab, ab]
            }),
        },
        observe: Box::new(move |_, state| {
            let &[a, b, ab] = state.real()? else {
                return Err("wrong pair state");
            };
            if a < 0. || b < 0. {
                return Err("negative stock");
            }
            Ok(Readings {
                values: vec![a + b],
                residuals: vec![a - a0 + ab, b - b0 - ab, (a + b) - (a0 + b0)],
            })
        }),
    }
}

pub fn chain(
    [a0, b0, c0]: [f64; 3],
    [f, r, g, s]: [f64; 4],
    feed: f64,
    slope: f64,
    hz: u32,
) -> Model {
    Model {
        layout: Layout {
            relation: "in -> A <-> B <-> C",
            state: &[
                ("A", "mol"),
                ("B", "mol"),
                ("C", "mol"),
                ("AB", "mol"),
                ("BC", "mol"),
                ("in", "mol"),
            ],
            observations: &[("total", "mol")],
            checks: &[
                (("balance_A", "mol"), 2e-12),
                (("balance_B", "mol"), 2e-12),
                (("balance_C", "mol"), 2e-12),
                (("boundary", "mol"), 2e-12),
                (("open", "mol"), 2e-12),
            ],
        },
        clock: material_clock(hz),
        rule: Rule::Flow {
            initial: vec![a0, b0, c0, 0., 0., 0.],
            rate: Box::new(move |t, x| {
                let ab = transfer([f, r], [x[0], x[1]]);
                let bc = transfer([g, s], [x[1], x[2]]);
                let u = slope.mul_add(t, feed);
                vec![u - ab, ab - bc, bc, ab, bc, u]
            }),
        },
        observe: Box::new(move |t, state| {
            let &[a, b, c, ab, bc, input] = state.real()? else {
                return Err("wrong chain state");
            };
            if a < 0. || b < 0. || c < 0. {
                return Err("negative stock");
            }
            let total = a + b + c;
            Ok(Readings {
                values: vec![total],
                residuals: vec![
                    a - a0 + ab - input,
                    b - b0 - ab + bc,
                    c - c0 - bc,
                    input - t * (feed + 0.5 * slope * t),
                    total - (a0 + b0 + c0) - input,
                ],
            })
        }),
    }
}

pub fn spring(mass: f64, k: f64, x0: f64, v0: f64, hz: u32) -> Model {
    let energy = move |x: f64, v: f64| 0.5 * (k * x * x + mass * v * v);
    let initial = energy(x0, v0);
    Model {
        layout: Layout {
            relation: "mass <-> spring",
            state: &[("x", "m"), ("v", "m/s")],
            observations: &[("energy", "J")],
            checks: &[(("relative_energy_drift", "1"), 5e-6)],
        },
        clock: Clock {
            hz,
            end: 32 * hz,
            stride: hz / 8,
        },
        rule: Rule::Flow {
            initial: vec![x0, v0],
            rate: Box::new(move |_, s| vec![s[1], -k * s[0] / mass]),
        },
        observe: Box::new(move |_, state| {
            let &[x, v] = state.real()? else {
                return Err("wrong spring state");
            };
            if initial <= 0. {
                return Err("relative drift undefined at rest");
            }
            let e = energy(x, v);
            Ok(Readings {
                values: vec![e],
                residuals: vec![(e - initial) / initial],
            })
        }),
    }
}
