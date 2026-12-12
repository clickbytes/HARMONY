use harmony_core::exchange;

fn close(actual: f64, expected: f64, tolerance: f64) {
    assert!(actual.is_finite() && actual >= 0.0);
    if expected == 0.0 {
        assert_eq!(actual, expected);
    } else {
        assert!(
            ((actual - expected) / expected).abs() <= tolerance,
            "{actual:e} vs {expected:e}"
        );
    }
}

#[test]
fn normal_boundary_equilibrium_is_exact() {
    let n = f64::MIN_POSITIVE;
    assert_eq!(exchange(n, n, 1., 1., 0.086), Some([n, n]));
    for i in [
        1.,
        2.,
        3.,
        7.,
        10.,
        101.,
        1024.,
        2f64.powi(30),
        2f64.powi(52),
    ] {
        for j in 1..=500 {
            let time = (f64::from(j) / 500.) / (i + 1.);
            assert_eq!(exchange(n, n * i, i, 1., time), Some([n, n * i]));
            if i > 1. {
                let [a, b] = exchange(n, n * i, i.next_down(), 1., time).unwrap();
                close(a, n, 1e-12);
                close(b, n * i, 1e-12);
                close(a + b, n * (1. + i), 2e-15);
            }
        }
    }
}

#[test]
fn equal_rounded_flux_does_not_imply_equilibrium() {
    for (stock, k, t) in [(1e-200, 1e-200, 1e200), (1e200, 1e200, 1e-200)] {
        assert_eq!(stock * k, 2. * stock * k);
        let [a, b] = exchange(stock, 2. * stock, k, k, t).unwrap();
        close(a, stock * (1.5 - 0.5 * (-2f64).exp()), 1e-12);
        close(b, stock * (1.5 + 0.5 * (-2f64).exp()), 1e-12);
    }
}

#[test]
fn stationary_extreme_and_identity_paths() {
    for t in [0.0, 0.086, f64::MAX] {
        assert_eq!(exchange(f64::MAX, 0., 0., 1., t), Some([f64::MAX, 0.]));
        assert_eq!(exchange(0., f64::MAX, 1., 0., t), Some([0., f64::MAX]));
        assert_eq!(exchange(0., 0., 1., 2., t), Some([0., 0.]));
    }
    let tiny = f64::from_bits(1);
    assert_eq!(exchange(tiny, 2., 0., 0., 1.), Some([tiny, 2.]));
    assert_eq!(exchange(tiny, 2., 1., 2., 0.), Some([tiny, 2.]));
}

#[test]
fn recover_representable_stocks_in_both_directions() {
    for (stock, forward, reverse, t, expected) in [
        (1e250, 1e-200, 1e200, 1., [1e250, 1e-150]),
        (1e300, 1e-200, 0., 1e-200, [1e300, 1e-100]),
        (1e300, 1., 0., 800., [3.667874584177687e-48, 1e300]),
        (
            1e300,
            f64::from_bits(1),
            0.,
            1.,
            [1e300, 4.940_656_458_412_466e-24],
        ),
        (
            1e300,
            f64::from_bits(1),
            1e200,
            1.,
            [1e300, 4.940656458412466e-224],
        ),
    ] {
        let [a, b] = exchange(stock, 0., forward, reverse, t).unwrap();
        assert_eq!(exchange(0., stock, reverse, forward, t), Some([b, a]));
        close(a, expected[0], 1e-12);
        close(b, expected[1], 1e-12);
        close(a + b, stock, 2e-15);
    }
}

#[test]
fn below_domain_is_explicit() {
    assert_eq!(exchange(1., 0., 1., 0., 800.), None);
    assert_eq!(exchange(0., 1., 0., 1., 800.), None);
    assert_eq!(exchange(1., 0., 1e-200, 0., 1e-200), None);
    assert_eq!(exchange(1., 0., f64::from_bits(1), 0., 1.), None);
    assert_eq!(exchange(1., 3., 1e300, 1e300, 1e300), Some([2., 2.]));
}

#[test]
fn negatives_and_overflows_never_bypass_validation() {
    for bad in [-1., f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
        for i in 0..5 {
            let mut input = [0.; 5];
            input[i] = bad;
            let [a, b, k, r, t] = input;
            assert_eq!(exchange(a, b, k, r, t), None);
        }
    }
    assert_eq!(exchange(f64::MAX, f64::MAX, 0., 0., 0.), None);
    assert_eq!(exchange(0., 0., f64::MAX, f64::MAX, 0.), None);
}

#[test]
fn split_time_and_equilibrium() {
    for t in [0., 1e-10, 0.1, 1., 1e6] {
        let [x, y] = exchange(1., 3., 3., 1., t).unwrap();
        assert!((x - 1.).abs() <= 1e-13 && (y - 3.).abs() <= 1e-13);
        let [a, b] = exchange(4., 1., 3., 1., t).unwrap();
        let [p, q] = exchange(4., 1., 3., 1., t / 2.).unwrap();
        let [u, v] = exchange(p, q, 3., 1., t / 2.).unwrap();
        assert!((a - u).abs() <= 1e-13 && (b - v).abs() <= 1e-13);
        close(a + b, 5., 2e-15);
    }
}
