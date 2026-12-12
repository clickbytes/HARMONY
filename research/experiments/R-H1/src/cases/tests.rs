use super::*;
use crate::engine::run;

#[test]
fn structural_refusals() {
    for mutate in [
        |m: &mut Model| m.clock.end = 32769,
        |m: &mut Model| m.clock.stride = 0,
        |m: &mut Model| m.clock.hz = 0,
        |m: &mut Model| m.layout.state = &[("a", "mol"), ("a", "mol"), ("b", "mol")],
        |m: &mut Model| m.layout.state = &[("a", ""), ("b", "mol"), ("ab", "mol")],
        |m: &mut Model| {
            m.rule = Rule::Flow {
                initial: vec![1., 0., 0.],
                rate: Box::new(|_, _| vec![0.; 2]),
            }
        },
        |m: &mut Model| {
            m.rule = Rule::Flow {
                initial: vec![1., 0., 0.],
                rate: Box::new(|_, _| vec![f64::NAN; 3]),
            }
        },
    ] {
        let mut m = load("pair-control", 2).unwrap();
        mutate(&mut m);
        assert!(run(m).is_err());
    }
}

#[test]
fn reject_ties_and_empty_departures() {
    let a = Event {
        tick: 0,
        priority: 1,
        code: 1,
    };
    let d = Event { code: -1, ..a };
    for (events, expected) in [
        (vec![a, d], "ambiguous time and priority"),
        (vec![d], "departure from empty queue"),
        (vec![a; 65], "invalid calendar"),
    ] {
        assert_eq!(run(discrete::queue(1000, events)).unwrap_err(), expected);
    }
}

#[test]
fn reject_invalid_solve_and_forged_balance() {
    let mut m = load("loop-control", 2).unwrap();
    m.rule = Rule::Linear {
        coefficient: 0.,
        rhs: 1.,
    };
    assert_eq!(run(m).unwrap_err(), "unsupported scalar relation");
    let mut m = load("pair-control", 2).unwrap();
    m.observe = Box::new(|_, _| {
        Ok(Readings {
            values: vec![1.],
            residuals: vec![0., 0., 1.],
        })
    });
    assert_eq!(run(m).unwrap_err(), "invariant violated");
}
