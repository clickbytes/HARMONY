use harmony_composer::*;

fn pair(a: f64, b: f64) -> State {
    State {
        unit: Unit::Moles,
        stocks: [a, b],
    }
}
fn exchange(f: f64, r: f64) -> Binding<'static> {
    Binding::new(Parameters::Exchange {
        forward_per_s: f,
        reverse_per_s: r,
    })
}
fn meter(rate: f64) -> Binding<'static> {
    Binding::new(Parameters::Meter { mol_per_s: rate })
}
fn trial() -> Request<'static> {
    Request::laboratory(pair(1., 0.), 5., vec![exchange(0.15, 0.05), meter(0.01)])
}

fn reject(change: impl FnOnce(&mut Request), expected: Error) {
    let mut request = trial();
    change(&mut request);
    assert_eq!(compile(&request).unwrap_err(), expected);
}

#[test]
fn agreement_is_required_before_any_evaluation() {
    for index in 0..2 {
        reject(|r| r.ports[index].unit = Unit::Joules, Error::Unit);
        reject(|r| r.ports[index].frame = Frame::Moving, Error::Frame);
        reject(|r| r.ports[index].interval.start_s = 1., Error::Time);
        reject(|r| r.ports[index].interval.duration_s = 1., Error::Time);
        reject(
            |r| r.ports[index].side = r.ports[1 - index].side,
            Error::Orientation,
        );
    }
    reject(|r| r.ports.swap(0, 1), Error::Orientation);
    reject(|r| r.initial.unit = Unit::Joules, Error::Unit);
    reject(
        |r| {
            r.initial.unit = Unit::Joules;
            r.ports.iter_mut().for_each(|p| p.unit = Unit::Joules);
        },
        Error::Unit,
    );
    reject(
        |r| r.ports.iter_mut().for_each(|p| p.frame = Frame::Moving),
        Error::Frame,
    );
}

#[test]
fn owners_are_unique_complete_and_authorized() {
    for index in 0..trial().claims.len() {
        reject(
            |r| {
                r.claims.remove(index);
            },
            Error::Ownership,
        );
        reject(|r| r.claims.push(r.claims[index]), Error::Ownership);
        reject(
            |r| r.claims[index].owner = r.claims[(index + 2) % r.claims.len()].owner,
            Error::Ownership,
        );
    }
    reject(
        |r| {
            r.bindings.pop();
        },
        Error::Ownership,
    );
    for resource in [Resource::Event, Resource::Field] {
        reject(
            |r| {
                r.claims.push(Claim {
                    resource,
                    owner: Owner::Store(Side::A),
                })
            },
            Error::UnsupportedResource,
        );
    }
}

#[test]
fn no_implicit_laws_or_unversioned_callbacks() {
    reject(|r| r.bindings.clear(), Error::MissingLaw);
    for i in 0..2 {
        reject(|r| r.bindings.push(r.bindings[i]), Error::DuplicateLaw);
        reject(|r| r.bindings[i].id = "unknown/1", Error::UnknownLaw);
        reject(
            |r| r.bindings[i].id = "harmony.exchange/2",
            Error::UnknownLaw,
        );
        reject(
            |r| r.bindings[i].id = r.bindings[1 - i].id,
            Error::UnknownLaw,
        );
    }
}

#[test]
fn explicit_domain_boundaries() {
    for x in [
        f64::NAN,
        f64::INFINITY,
        f64::NEG_INFINITY,
        -1.,
        MIN_INPUT / 2.,
    ] {
        reject(|r| r.initial.stocks[1] = x, Error::Domain);
        reject(|r| r.bindings[0] = exchange(x, 0.), Error::Domain);
        reject(|r| r.bindings[0] = exchange(0., x), Error::Domain);
        reject(
            |r| r.ports.iter_mut().for_each(|p| p.interval.duration_s = x),
            Error::Time,
        );
    }
    for x in [
        f64::NAN,
        f64::INFINITY,
        f64::NEG_INFINITY,
        1.01,
        -1.01,
        -MIN_INPUT / 2.,
        MIN_INPUT / 2.,
    ] {
        reject(|r| r.bindings[1] = meter(x), Error::Domain);
    }
    reject(|r| r.initial.stocks[0] = 32.1, Error::Domain);
    reject(|r| r.bindings[0] = exchange(1.01, 0.), Error::Domain);
    reject(
        |r| {
            r.ports
                .iter_mut()
                .for_each(|p| p.interval.duration_s = 30.1)
        },
        Error::Time,
    );
    let at_limits = Request::laboratory(pair(32., 32.), 30., vec![exchange(1., 1.)]);
    assert_eq!(
        compile(&at_limits).unwrap().evolve().unwrap().after,
        at_limits.initial
    );
}

#[test]
fn combined_law_is_continuously_forced() {
    let mut request = trial();
    let plan = compile(&request).unwrap();
    request.initial.stocks[0] = 2.;
    assert_eq!(plan.initial(), pair(1., 0.));
    assert_eq!(plan.ports(), &request.ports);
    assert_eq!(plan.claims().len(), 6);
    assert_eq!(plan.laws().count(), 2);
    let answer = plan.evolve().unwrap();
    let b = 0.8 * (1. - (-1_f64).exp());
    let [x, y] = answer.after.stocks;
    assert!((x - (1. - b)).abs() < 2e-12 && (y - b).abs() < 2e-12);
    assert_eq!(answer.postings.len(), 2);
    assert_eq!(answer.postings[0].flux, Flux::Exchange);
    assert_eq!(answer.postings[1].flux, Flux::Meter);
    assert_eq!(answer.postings[1].changes, [-0.05, 0.05]);
    assert!((answer.postings[0].changes[1] - (b - 0.05)).abs() < 2e-12);
    for line in &answer.postings {
        assert_eq!(line.changes[0], -line.changes[1]);
    }
    assert_eq!(plan.check(&answer), Ok(()));
    assert_eq!(plan.evolve().unwrap(), answer);
    let mut reverse = trial();
    reverse.bindings.reverse();
    reverse.claims.reverse();
    assert_eq!(compile(&reverse).unwrap().evolve().unwrap(), answer);
}

#[test]
fn a_balance_alone_cannot_validate_the_ledger() {
    let plan = compile(&trial()).unwrap();
    let obs = plan.evolve().unwrap();
    let mut changed = obs.clone();
    changed.postings.push(obs.postings[1]);
    changed.after.stocks[0] -= 0.05;
    changed.after.stocks[1] += 0.05;
    assert!((changed.before.total() - changed.after.total()).abs() < 2e-12);
    assert_eq!(plan.check(&changed), Err(Error::Ledger));
    let mut changed = obs.clone();
    changed.postings[1].changes[0] *= -1.;
    assert_eq!(plan.check(&changed), Err(Error::Ledger));
    let mut changed = obs.clone();
    changed.postings[0].flux = Flux::Meter;
    assert_eq!(plan.check(&changed), Err(Error::Ledger));
    let mut changed = obs.clone();
    changed.residual = f64::NAN;
    assert_eq!(plan.check(&changed), Err(Error::Ledger));
    let mut changed = obs;
    changed.after.stocks.swap(0, 1);
    assert_eq!(plan.check(&changed), Err(Error::Ledger));
}

fn run(initial: State, t: f64, bindings: Vec<Binding<'static>>) -> Result<Observation, Error> {
    compile(&Request::laboratory(initial, t, bindings))?.evolve()
}

#[test]
fn zero_net_still_records_both_flows() {
    let obs = run(pair(1., 0.), 4., vec![exchange(0.125, 0.), meter(-0.125)]).unwrap();
    assert_eq!(obs.after, obs.before);
    assert_eq!(obs.postings[0].changes, [-0.5, 0.5]);
    assert_eq!(obs.postings[1].changes, [0.5, -0.5]);
    let obs = run(pair(1., 0.), 0., vec![exchange(0.125, 0.), meter(-0.125)]).unwrap();
    assert_eq!(obs.after, obs.before);
    assert!(obs.postings.iter().all(|p| p.changes == [0., 0.]));
}

#[test]
fn reversed_sign_zero_rates_and_exhaustion() {
    let obs = run(pair(0., 1.), 2., vec![meter(-0.25)]).unwrap();
    assert_eq!(obs.after, pair(0.5, 0.5));
    assert_eq!(obs.postings.len(), 1);
    let obs = run(pair(0., 1.), 2., vec![exchange(0., 0.), meter(-0.25)]).unwrap();
    assert_eq!(obs.postings[0].changes, [0., 0.]);
    assert_eq!(obs.after, pair(0.5, 0.5));
    assert_eq!(
        run(pair(0., 1.), 1., vec![meter(-1.)]).unwrap().after,
        pair(1., 0.)
    );
    for flow in [-1., 1.] {
        assert_eq!(
            run(pair(1., 1.), 2., vec![meter(flow)]),
            Err(Error::Exhausted)
        );
    }
    let obs = run(pair(0., 1.), 5., vec![exchange(0.05, 0.15)]).unwrap();
    assert!(obs.postings[0].changes[1] < 0.);
}

#[test]
fn invisible_change_is_refused() {
    assert_eq!(
        run(
            pair(MIN_INPUT, 32.),
            MIN_INPUT,
            vec![exchange(MIN_INPUT, 0.)]
        ),
        Err(Error::Precision)
    );
}

#[test]
fn refuse_hidden_overdraft_and_apparent_equilibrium() {
    // At binary64 input precision the exact product 0.1 * 0.3 exceeds 0.03.
    assert_eq!(
        run(pair(0.03, 1.), 0.3, vec![meter(0.1)]),
        Err(Error::Exhausted)
    );
    assert_eq!(
        run(pair(1., 0.03), 0.3, vec![meter(-0.1)]),
        Err(Error::Exhausted)
    );
    // The rounded product is above the true 1.5 * 0.1. B would go negative.
    assert_eq!(
        run(
            pair(1.5, 0.),
            1.,
            vec![exchange(0.1, 0.), meter(-0.15000000000000002)]
        ),
        Err(Error::Precision)
    );
    assert_eq!(
        run(pair(1.5, 1.), 1., vec![exchange(0.1, 0.15000000000000002)]),
        Err(Error::Precision)
    );
    // In the analytical solution A(1) lies just below zero.
    assert!(matches!(
        run(
            pair(1., 0.),
            1.,
            vec![exchange(0.125, 0.), meter(0.9388017443752301)]
        ),
        Err(Error::Precision | Error::Exhausted)
    ));
    // Exact cancellation, exact exhaustion and t=0 are still supported.
    let x = pair(3., 3.);
    assert_eq!(run(x, 2., vec![exchange(0.1, 0.1)]).unwrap().after, x);
    assert_eq!(
        run(pair(0.5, 0.), 2., vec![meter(0.25)]).unwrap().after,
        pair(0., 0.5)
    );
    let y = pair(1.5, 1.);
    assert_eq!(
        run(y, 0., vec![exchange(0.1, 0.15000000000000002)])
            .unwrap()
            .after,
        y
    );
}
