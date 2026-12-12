/// Closed first-order exchange A ⇌ B at constant rates, in mol and seconds.
/// Returns None for invalid inputs or an unrepresentable total or rate sum.
pub fn exchange(a: f64, b: f64, forward: f64, reverse: f64, seconds: f64) -> Option<[f64; 2]> {
    let rate = forward + reverse;
    if [a, b, forward, reverse, seconds, rate, a + b]
        .iter()
        .any(|x| !x.is_finite() || *x < 0.0)
    {
        return None;
    }
    if rate == 0.0 || seconds == 0.0 {
        return Some([a, b]);
    }
    let decay = (-rate * seconds).exp();
    let moved = -(-rate * seconds).exp_m1();
    let total = a + b;
    Some([
        a * decay + total * (reverse / rate) * moved,
        b * decay + total * (forward / rate) * moved,
    ])
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn irreversible_half_life() {
        let [a, b] = exchange(2., 0., 1., 0., std::f64::consts::LN_2).unwrap();
        assert!((a - 1.).abs() < 1e-14 && (b - 1.).abs() < 1e-14);
    }

    #[test]
    fn equilibrium_and_conservation() {
        for t in [0., 1e-10, 0.1, 1., 1e6] {
            let [a, b] = exchange(4., 1., 3., 1., t).unwrap();
            assert!(a >= 0. && b >= 0. && (a + b - 5.).abs() < 1e-13);
        }
        assert_eq!(exchange(4., 1., 3., 1., 1e6), Some([1.25, 3.75]));
    }

    #[test]
    fn stationary_and_invalid_inputs() {
        assert_eq!(exchange(1., 2., 0., 0., 5.), Some([1., 2.]));
        for bad in [-1., f64::NAN, f64::INFINITY] {
            assert!(exchange(1., 0., bad, 1., 1.).is_none());
            assert!(exchange(1., 0., 1., 1., bad).is_none());
        }
    }
}
