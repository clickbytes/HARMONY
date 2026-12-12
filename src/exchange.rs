/// Closed first-order exchange A ⇌ B at constant rates, in mol and seconds.
/// Returns `None` on invalid inputs, overflowing sums, or an unreliable
/// result. Positive evolved stocks must be normal binary64 values. Identity
/// paths preserve the input exactly, including zeros and subnormals.
#[must_use]
pub fn exchange(a: f64, b: f64, forward: f64, reverse: f64, seconds: f64) -> Option<[f64; 2]> {
    let rate = forward + reverse;
    let total = a + b;
    if [a, b, forward, reverse, seconds, rate, total]
        .iter()
        .any(|x| !x.is_finite() || *x < 0.0)
    {
        return None;
    }
    if rate == 0.0
        || seconds == 0.0
        || total == 0.0
        || (forward == 0.0 && b == 0.0)
        || (reverse == 0.0 && a == 0.0)
    {
        return Some([a, b]);
    }

    let z = rate * seconds;
    // At late times exp(-z) alone can vanish even though stock * exp(-z)
    // is normal. Apply half of the decay before computing the other half.
    let [da, db] = if z > 700.0 {
        let half = (-0.5 * z).exp();
        [a * half * half, b * half * half]
    } else {
        let decay = (-z).exp();
        [a * decay, b * decay]
    };
    let moved = -(-z).exp_m1();
    let evolve = |initial: f64, transient: f64, k: f64| {
        // Scale a tiny factor by an exact power of two before multiplying
        // by the stock. This also covers a fraction rounded down to zero.
        const MIN: f64 = f64::MIN_POSITIVE;
        if z < MIN {
            // (1-exp(-z))/z differs from 1 by less than one ulp here.
            let scaled = (k.min(seconds) / MIN) * k.max(seconds);
            return transient + total * scaled * MIN;
        }
        let equilibrium = if k / rate < MIN {
            let scaled = (k / MIN) / rate;
            total * scaled * MIN
        } else {
            total * (k / rate)
        };
        // Interpolate near equilibrium. Splitting a tiny stationary stock
        // into two subnormal terms can lose an ulp and cross the range limit.
        // Use the positive sum elsewhere to avoid subtractive cancellation.
        if initial > 0. && equilibrium >= initial * 0.5 && equilibrium <= initial * 2. {
            (equilibrium - initial).mul_add(moved, initial)
        } else {
            transient + equilibrium * moved
        }
    };
    let result = [evolve(a, da, reverse), evolve(b, db, forward)];
    // Outside the identity cases both analytical stocks are strictly
    // positive. Refuse an unsupported scale instead of reporting extinction.
    let residual = ((result[0] + result[1]) - total).abs() / total;
    (result
        .iter()
        .all(|&x| x >= f64::MIN_POSITIVE && x.is_finite())
        && residual <= 8.0 * f64::EPSILON)
        .then_some(result)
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
