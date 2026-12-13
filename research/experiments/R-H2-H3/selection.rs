use harmony_selection::*;

fn query(rates: Rates, target: Target, info: Option<[u32; 2]>) -> Query {
    Query::new(rates, target, Tolerance::Loose, info).unwrap()
}

#[test]
fn no_hidden_split_or_silent_closure() {
    let s = Selector::default();
    let q = query(Rates::Unequal, Target::RemainingA, None);
    for m in METHODS {
        assert!(matches!(s.evaluate(q, m), Err(Error::Ineligible)));
    }
    let (choice, value) = s.answer(q, Prices::new([1; 4]).unwrap(), u64::MAX).unwrap();
    assert_eq!(choice.outcome, Outcome::NoSupportedPoint);
    assert!(choice.information_excludes_point && value.is_none());
}

#[test]
fn no_budget_is_not_a_proof() {
    let s = Selector::default();
    let q = query(Rates::Unequal, Target::Total, None);
    let prices = Prices::new([2, 4, 3, 1]).unwrap();
    let choice = s.choose(q, prices, 1);
    assert_eq!(choice.outcome, Outcome::OverBudget);
    assert!(!choice.information_excludes_point);
    assert_eq!(s.choose(q, prices, 2).method, Some(Method::Invariant));
    assert_eq!(s.evaluate(q, Method::Invariant).unwrap().amount_mol, 1.);
}

#[test]
fn inclusive_cost_and_stable_ties() {
    let s = Selector::default();
    let q = query(Rates::Equal, Target::Total, Some([500000, 0]));
    let max = Prices::new([u64::MAX; 4]).unwrap();
    let choice = s.choose(q, max, u64::MAX);
    assert_eq!(choice.method, Some(Method::Invariant));
    assert_eq!(choice.tied_mask, 15);
    assert_eq!(choice.quote, Some(u64::MAX));
    let cheap = Prices::new([2, 1, 1, 1]).unwrap();
    assert_eq!(s.choose(q, cheap, 1).method, Some(Method::Grouped));
    assert_eq!(s.choose(q, cheap, 1).tied_mask, 14);
}

#[test]
fn no_zero_price_or_unassigned_reading() {
    for i in 0..4 {
        let mut a = [1; 4];
        a[i] = 0;
        assert!(Prices::new(a).is_err());
    }
    for pair in [
        [1000001, 0],
        [0, u32::MAX],
        [500000, 31436],
        [20000, 0],
        [1, 1],
    ] {
        assert!(Query::new(Rates::Equal, Target::Total, Tolerance::Tight, Some(pair)).is_err());
    }
}

#[test]
fn radius_gate_is_per_target() {
    let engine = Selector::default();
    let q = |r| query(Rates::Unequal, Target::RemainingA, Some([500000, r]));
    let price = Prices::new([1, 1, 1, 1]).unwrap();
    assert_eq!(
        engine.choose(q(31437), price, 1).method,
        Some(Method::Enclosure)
    );
    assert!(engine.choose(q(31438), price, 1).information_excludes_point);
    assert!(engine.evaluate(q(31437), Method::Resolved).is_err());
    assert!(
        engine
            .evaluate(
                Query::new(
                    Rates::Unequal,
                    Target::RemainingA,
                    Tolerance::Tight,
                    Some([500000, 31437])
                )
                .unwrap(),
                Method::Enclosure
            )
            .is_err()
    );
}
