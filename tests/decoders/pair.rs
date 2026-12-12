use harmony_knowledge::{Cost, Decoder, Error, Origin, Quantity, Uncertainty, Unit::*};

fn q(value: f64, unit: harmony_knowledge::Unit) -> Quantity {
    Quantity {
        value,
        unit,
        origin: Origin::Assumed,
        uncertainty: Uncertainty::Unknown,
    }
}

#[test]
fn two_rates_and_unit_conversion() {
    let decoder = Decoder::ExchangeRate;
    for (capacity, expected) in [(2., 0.15), (6., 0.05)] {
        let row = [q(0.30, WattPerKelvin), q(capacity, JoulePerKelvin)];
        let result = decoder.decode(&row).unwrap();
        assert_eq!(result.inputs, &row);
        assert_eq!(result.output.unit, PerSecond);
        assert_eq!(result.output.origin, Origin::Derived);
        assert!((result.output.value - expected).abs() <= 1e-15);
        assert_eq!(
            result.cost,
            Cost {
                conversions: 0,
                divisions: 1,
                additions: 0
            }
        );
        let milli = [q(300., MilliwattPerKelvin), row[1]];
        let converted = decoder.decode(&milli).unwrap();
        assert_eq!(result.output, converted.output);
        assert_eq!(
            converted.cost,
            Cost {
                conversions: 1,
                divisions: 2,
                additions: 0
            }
        );
    }
}

#[test]
fn all_thermal_observations() {
    let trace = include_str!("../../research/runs/thermal/trace.csv");
    let mut peak = 0.0_f64;
    let mut count = 0;
    for (n, line) in trace.lines().skip(1).enumerate() {
        let v: Vec<f64> = line.split(',').map(|x| x.parse().unwrap()).collect();
        assert_eq!(v[0], n as f64);
        let d = (-0.2 * v[0]).exp();
        for (u, c, expected) in [(v[1], 2., 302.5 + 7.5 * d), (v[2], 6., 302.5 - 2.5 * d)] {
            let args = [q(u, Joule), q(c, JoulePerKelvin), q(300., Kelvin)];
            let result = Decoder::Temperature.decode(&args).unwrap();
            assert_eq!(result.output.unit, Kelvin);
            assert_eq!(
                result.cost,
                Cost {
                    conversions: 0,
                    divisions: 1,
                    additions: 1
                }
            );
            assert_eq!(result.output.uncertainty, Uncertainty::Unknown);
            peak = peak.max((result.output.value - expected).abs());
            count += 1;
        }
    }
    assert_eq!(count, 62);
    println!("62 temperatures, maximum difference against f64 analytical check {peak:e} K");
    assert!(peak <= 1e-12);
}

#[test]
fn scalar_batch_parity_and_traceability() {
    let decoder = Decoder::Temperature;
    let mut a = [q(20., Joule), q(2., JoulePerKelvin), q(300., Kelvin)];
    for item in &mut a {
        item.uncertainty = Uncertainty::Exact;
    }
    let mut b = [q(20000., Millijoule), a[1], a[2]];
    b[0].origin = Origin::Measured;
    b[0].uncertainty = Uncertainty::Standard(0.4);
    let rows = [&a[..], &a[..2], &b[..]];
    let results = decoder.batch(&rows);
    assert_eq!(results.len(), 3);
    for (result, row) in results.iter().zip(rows) {
        assert_eq!(*result, decoder.decode(row));
    }
    let first = results[0].unwrap();
    let last = results[2].unwrap();
    assert_eq!(results[1], Err(Error::Missing("reference")));
    assert_eq!(first.output.value, 310.);
    assert_eq!(first.output.uncertainty, Uncertainty::Exact);
    assert_eq!(first.output.value, last.output.value);
    assert_eq!(last.output.uncertainty, Uncertainty::Unknown);
    assert_eq!(last.inputs[0].uncertainty, Uncertainty::Standard(0.4));
    assert_eq!(last.cost.conversions, 1);
}

#[test]
fn reject_invalid_and_unrepresentable() {
    let rate = Decoder::ExchangeRate;
    let temp = Decoder::Temperature;
    let c = q(2., JoulePerKelvin);
    let g = q(0.30, WattPerKelvin);
    assert_eq!(rate.decode(&[g]), Err(Error::Missing("capacity")));
    assert_eq!(rate.decode(&[g, c, c]), Err(Error::ExtraInput));
    assert_eq!(
        rate.decode(&[g, q(0., JoulePerKelvin)]),
        Err(Error::OutOfDomain("capacity"))
    );
    assert_eq!(
        rate.decode(&[g, q(1., Kelvin)]),
        Err(Error::WrongUnit("capacity"))
    );
    assert_eq!(
        temp.decode(&[g, c, q(300., Kelvin)]),
        Err(Error::WrongUnit("excess"))
    );
    for x in [-1., f64::INFINITY, f64::NAN] {
        assert_eq!(
            rate.decode(&[q(x, WattPerKelvin), c]),
            Err(Error::OutOfDomain("conductance"))
        );
        let bad = Quantity {
            uncertainty: Uncertainty::Standard(x),
            ..g
        };
        assert_eq!(
            rate.decode(&[bad, c]),
            Err(Error::InvalidUncertainty("conductance"))
        );
    }
    for (v, unit, cap) in [
        (f64::MAX, WattPerKelvin, 0.5),
        (f64::MIN_POSITIVE, WattPerKelvin, 2.),
        (f64::MIN_POSITIVE, MilliwattPerKelvin, 1.),
        (f64::from_bits(1), WattPerKelvin, 1.),
    ] {
        assert_eq!(
            rate.decode(&[q(v, unit), q(cap, JoulePerKelvin)]),
            Err(Error::UnsupportedMagnitude)
        );
    }
    for (value, reference) in [(1e-40, 300.), (1e40, 1.), (f64::MAX, f64::MAX)] {
        assert_eq!(
            temp.decode(&[q(value, Joule), c, q(reference, Kelvin)]),
            Err(Error::UnsupportedMagnitude)
        );
    }
    assert_eq!(
        temp.decode(&[q(0., Joule), c, q(300., Kelvin)])
            .unwrap()
            .output
            .value,
        300.
    );
}
