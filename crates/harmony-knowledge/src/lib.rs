//! Two pure, versioned thermal mappings. No implicit temperature reference.
#![forbid(unsafe_code)]

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Unit {
    Joule,
    Millijoule,
    Kelvin,
    JoulePerKelvin,
    WattPerKelvin,
    MilliwattPerKelvin,
    PerSecond,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Origin {
    Assumed,
    Defined,
    Measured,
    Fitted,
    Derived,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Uncertainty {
    Exact,
    Unknown,
    Standard(f64),
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Quantity {
    pub value: f64,
    pub unit: Unit,
    pub origin: Origin,
    pub uncertainty: Uncertainty,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Decoder {
    ExchangeRate,
    Temperature,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Input {
    pub name: &'static str,
    pub unit: Unit,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Signature {
    pub id: &'static str,
    pub inputs: &'static [Input],
    pub output: Unit,
    pub rule: &'static str,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Error {
    Missing(&'static str),
    ExtraInput,
    WrongUnit(&'static str),
    OutOfDomain(&'static str),
    InvalidUncertainty(&'static str),
    UnsupportedMagnitude,
}

/// Counts the explicit arithmetic operations, excluding guards and memory.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Cost {
    pub conversions: u8,
    pub divisions: u8,
    pub additions: u8,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ResultRow<'a> {
    pub signature: Signature,
    /// Preserve all supplied values, original units, origins and uncertainty.
    pub inputs: &'a [Quantity],
    pub output: Quantity,
    pub cost: Cost,
}

const CAPACITY: Input = Input {
    name: "capacity",
    unit: Unit::JoulePerKelvin,
};

impl Decoder {
    pub fn signature(self) -> Signature {
        match self {
            Self::ExchangeRate => Signature {
                id: "knowledge:HARMONY/thermal-rate@0.1.0",
                inputs: &[
                    Input {
                        name: "conductance",
                        unit: Unit::WattPerKelvin,
                    },
                    CAPACITY,
                ],
                output: Unit::PerSecond,
                rule: "conductance / capacity",
            },
            Self::Temperature => Signature {
                id: "knowledge:HARMONY/temperature@0.1.0",
                inputs: &[
                    Input {
                        name: "excess",
                        unit: Unit::Joule,
                    },
                    CAPACITY,
                    Input {
                        name: "reference",
                        unit: Unit::Kelvin,
                    },
                ],
                output: Unit::Kelvin,
                rule: "reference + excess / capacity",
            },
        }
    }

    pub fn decode(self, inputs: &[Quantity]) -> Result<ResultRow<'_>, Error> {
        let signature = self.signature();
        if let Some(port) = signature.inputs.get(inputs.len()) {
            return Err(Error::Missing(port.name));
        }
        if inputs.len() > signature.inputs.len() {
            return Err(Error::ExtraInput);
        }
        let mut values = [0.; 3];
        let mut conversions = 0;
        let mut uncertainty = Uncertainty::Exact;
        for (index, (arg, port)) in inputs.iter().zip(signature.inputs).enumerate() {
            if !arg.value.is_finite() || arg.value < 0. || (index == 1 && arg.value == 0.) {
                return Err(Error::OutOfDomain(port.name));
            }
            if arg.value != 0. && !arg.value.is_normal() {
                return Err(Error::UnsupportedMagnitude);
            }
            match arg.uncertainty {
                Uncertainty::Standard(x) if !x.is_finite() || x <= 0. => {
                    return Err(Error::InvalidUncertainty(port.name));
                }
                Uncertainty::Exact => {}
                _ => uncertainty = Uncertainty::Unknown,
            }
            values[index] = match (arg.unit, port.unit) {
                (from, to) if from == to => arg.value,
                (Unit::Millijoule, Unit::Joule)
                | (Unit::MilliwattPerKelvin, Unit::WattPerKelvin) => {
                    conversions += 1;
                    checked_ratio(arg.value, 1000.)?
                }
                _ => return Err(Error::WrongUnit(port.name)),
            };
        }
        let ratio = checked_ratio(values[0], values[1])?;
        let (value, additions) = match self {
            Self::ExchangeRate => (ratio, 0),
            Self::Temperature => {
                let t = ratio + values[2];
                if !t.is_finite()
                    || (ratio > 0. && values[2] > 0. && (t == ratio || t == values[2]))
                {
                    return Err(Error::UnsupportedMagnitude);
                }
                (t, 1)
            }
        };
        Ok(ResultRow {
            signature,
            inputs,
            output: Quantity {
                value,
                unit: signature.output,
                origin: Origin::Derived,
                uncertainty,
            },
            cost: Cost {
                conversions,
                divisions: 1 + conversions,
                additions,
            },
        })
    }

    /// Keep a typed outcome per independent input row, in caller order.
    pub fn batch<'a>(self, rows: &[&'a [Quantity]]) -> Vec<Result<ResultRow<'a>, Error>> {
        rows.iter().map(|row| self.decode(row)).collect()
    }
}

fn checked_ratio(numerator: f64, denominator: f64) -> Result<f64, Error> {
    let result = numerator / denominator;
    if numerator != 0. && !result.is_normal() {
        return Err(Error::UnsupportedMagnitude);
    }
    Ok(result)
}
