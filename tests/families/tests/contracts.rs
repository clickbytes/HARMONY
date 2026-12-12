use harmony_electrical::Series;
use harmony_mechanics::{STEPS_PER_SECOND, Spring, State};

#[test]
fn refinement_converges_in_phase_and_energy() {
    for spring in [
        Spring::from_scaled(2000, 8, 125, 0).unwrap(),
        Spring::from_scaled(1000, 1, 0, -200).unwrap(),
    ] {
        let mut previous = (f64::INFINITY, f64::INFINITY);
        for n in STEPS_PER_SECOND {
            let result = spring.solve(32, n).unwrap();
            let phase = result.peak_phase_error_rad.unwrap();
            let drift = result.peak_relative_energy_error.unwrap();
            assert!(3. * phase < previous.0 && 3. * drift < previous.1);
            previous = (phase, drift);
            assert_eq!(result.force_evaluations, n * 32 + 1);
            assert_eq!(result.samples.len(), (n * 32 + 1) as usize);
            assert_eq!(result.samples[0].state, spring.initial());
            assert!(result.samples.last().unwrap().phase_advance_rad.unwrap() > 30.);
            for pair in result.samples.windows(2) {
                spring.check_step(pair[0].state, pair[1].state, n).unwrap();
            }
        }
        assert!(previous.0 <= 2.5e-4 && previous.1 <= 2e-5);
    }
}

#[test]
fn correct_energy_cannot_clear_a_bad_velocity() {
    let s = Spring::from_scaled(2000, 8, 125, 0).unwrap();
    let mut changed = s.solve(1, 32).unwrap().samples[1];
    changed.state.velocity_m_per_s = -changed.state.velocity_m_per_s;
    assert_eq!(s.energy_j(changed.state).unwrap(), changed.energy_j);
    assert!(s.check_step(s.initial(), changed.state, 32).is_err());
}

#[test]
fn zero_motion_carries_no_phase() {
    let s = Spring::from_scaled(5000, 16, 0, 0).unwrap();
    let result = s.solve(2, 8).unwrap();
    assert_eq!(result.peak_phase_error_rad, None);
    assert_eq!(result.peak_relative_energy_error, None);
    assert!(
        result
            .samples
            .iter()
            .all(|sample| sample.energy_j == 0. && sample.phase_advance_rad.is_none())
    );
}

#[test]
fn unsupported_motion_is_refused() {
    for (m, k, x, v) in [
        (0, 1, 0, 0),
        (5001, 1, 0, 0),
        (1000, 0, 0, 0),
        (1000, 17, 0, 0),
        (1000, 1, i32::MIN, 0),
        (1000, 1, 0, i32::MAX),
    ] {
        assert!(Spring::from_scaled(m, k, x, v).is_err());
    }
    let s = Spring::from_scaled(1000, 16, 1, 0).unwrap();
    for (duration, n) in [(0, 8), (33, 8), (32, 0), (1, 512), (1, 7)] {
        assert!(s.solve(duration, n).is_err());
    }
    for value in [
        f64::INFINITY,
        f64::NEG_INFINITY,
        f64::NAN,
        f64::MAX,
        f64::MIN_POSITIVE,
    ] {
        let bad = State {
            displacement_m: value,
            velocity_m_per_s: 0.,
        };
        assert!(s.energy_j(bad).is_err());
        assert!(s.check_step(s.initial(), bad, 8).is_err());
    }
}

#[test]
fn circuit_signs_and_zero_input() {
    for sign in [-1, 0, 1] {
        let circuit = Series::from_scaled(sign * 12000, [2, 4]).unwrap();
        let state = circuit.initialize().unwrap();
        let q = f64::from(sign);
        assert_eq!(state.current_a, 2. * q);
        assert_eq!(state.drops_v, [4. * q, 8. * q]);
        assert_eq!(state.junction_v, 8. * q);
        assert_eq!(state.resistor_absorption_w, [8. * q * q, 16. * q * q]);
        assert_eq!(state.source_absorption_w, -24. * q * q);
        let residual = circuit.check(state).unwrap();
        assert_eq!(residual.absorbed_w, 0.);
        assert_eq!(residual.current_a, 0.);
        assert_eq!(residual.loop_v, 0.);
    }
}

#[test]
fn reject_wrong_local_equations_even_if_totals_match() {
    let circuit = Series::from_scaled(12000, [2, 4]).unwrap();
    let state = circuit.initialize().unwrap();
    for i in 0..7 {
        let mut bad = state;
        match i {
            0 => bad.current_a *= -1.,
            1 => bad.drops_v[0] *= -1.,
            2 => bad.resistor_absorption_w.swap(0, 1),
            3 => bad.source_absorption_w *= -1.,
            4 => bad.junction_v = f64::NAN,
            5 => bad.drops_v.swap(0, 1),
            _ => bad.resistor_absorption_w[1] = f64::INFINITY,
        }
        assert!(circuit.check(bad).is_err());
    }
}

#[test]
fn state_errors_cannot_accumulate_between_checks() {
    let c = Series::from_scaled(12000, [2, 4]).unwrap();
    let mut s = c.initialize().unwrap();
    s.junction_v += 1e-12;
    c.check(s).unwrap();
    // Exact loop total, locally consistent at each link, wrong junction.
    s.drops_v = [4. - 2e-12, 8. + 2e-12];
    s.junction_v = 8. + 19.5e-12;
    assert!(c.check(s).is_err());
    let mut s = c.initialize().unwrap();
    s.current_a += 2e-12;
    s.resistor_absorption_w = [8. + 25e-12, 16. + 15e-12];
    s.source_absorption_w -= 40e-12;
    assert!(c.check(s).is_err());
    let mut s = c.initialize().unwrap();
    // Each power passes its own test. Their residual must also agree with zero.
    s.source_absorption_w += 18e-12;
    assert!(c.check(s).is_err());
}

#[test]
fn resistor_limits_and_polarities() {
    for r in [[0, 1], [1, 10001], [0, 0]] {
        assert!(Series::from_scaled(1000, r).is_err());
    }
    assert!(Series::from_scaled(i32::MIN, [1, 1]).is_err());
    for r in [[1, 1], [1, 10000], [10000, 1], [10000, 10000], [47, 68]] {
        for v in [-24000, -1, 0, 1, 24000] {
            let c = Series::from_scaled(v, r).unwrap();
            let state = c.initialize().unwrap();
            c.check(state).unwrap();
            assert!(state.resistor_absorption_w.iter().all(|&x| x >= 0.));
        }
    }
}
