//! Separate SI control. The MATTER symbol U has no binding to these quantities.
use harmony_knowledge::{Decoder, Error, Origin, Quantity, Uncertainty, Unit};

#[test]
fn interval_is_derived_from_energy_over_capacity() {
    use Unit::{Joule, JoulePerKelvin, Kelvin};
    let decoder = Decoder::Temperature;
    let signature = decoder.signature();
    let ports: Vec<_> = signature.inputs.iter().map(|p| (p.name, p.unit)).collect();
    assert_eq!(
        ports,
        [
            ("excess", Joule),
            ("capacity", JoulePerKelvin),
            ("reference", Kelvin)
        ]
    );
    let inputs = [Joule, JoulePerKelvin, Kelvin].map(|unit| Quantity {
        unit,
        value: 2.,
        origin: Origin::Assumed,
        uncertainty: Uncertainty::Exact,
    });
    let row = decoder.decode(&inputs).unwrap();
    assert_eq!(row.output.value, 3.);
    assert_eq!(row.output.unit, Kelvin);
    let mut invalid = inputs;
    invalid[0].unit = Kelvin;
    assert_eq!(decoder.decode(&invalid), Err(Error::WrongUnit("excess")));
    invalid.swap(0, 1);
    assert_eq!(decoder.decode(&invalid), Err(Error::WrongUnit("excess")));
    let mut swapped = inputs;
    swapped.swap(0, 2);
    assert_eq!(decoder.decode(&swapped), Err(Error::WrongUnit("excess")));
}
