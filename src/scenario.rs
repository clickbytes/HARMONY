//! Strict, bounded parsing of the synthetic closed-pair profile.
use crate::exchange;
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::fmt;

pub const MAX_INPUT_BYTES: usize = 64 * 1024;
pub const FORMAT: &str = "harmony.scenario/1-draft";
pub const MODEL: &str = "closed_pair/1";

#[derive(Clone, Copy, Debug, Deserialize, Serialize, PartialEq, Eq)]
#[serde(try_from = "String")]
pub enum Unit {
    #[serde(rename = "mol")]
    Moles,
    #[serde(rename = "J")]
    Joules,
}

// Only string labels are on the wire. The default enum decoder would
// also accept a tagged object such as {"mol": null}.
impl TryFrom<String> for Unit {
    type Error = &'static str;

    fn try_from(label: String) -> Result<Self, Self::Error> {
        match label.as_str() {
            "mol" => Ok(Self::Moles),
            "J" => Ok(Self::Joules),
            _ => Err("expected mol or J"),
        }
    }
}

impl Unit {
    pub fn symbol(self) -> &'static str {
        match self {
            Self::Moles => "mol",
            Self::Joules => "J",
        }
    }

    pub fn header(self) -> &'static str {
        match self {
            Self::Moles => "seconds,a_mol,b_mol",
            Self::Joules => "seconds,a_J,b_J",
        }
    }
}

#[derive(Debug)]
pub struct InputError {
    pub code: &'static str,
    pub field: &'static str,
    pub message: String,
}

impl InputError {
    fn new(code: &'static str, field: &'static str, message: impl Into<String>) -> Self {
        Self {
            code,
            field,
            message: message.into(),
        }
    }
}

impl fmt::Display for InputError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}: {}", self.field, self.message)
    }
}

impl std::error::Error for InputError {}

// Deserialize directly into named fields. Going through a JSON map first
// would silently replace an earlier occurrence of a duplicate key.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Document<'a> {
    format: String,
    id: String,
    model: String,
    provenance: String,
    unit: Unit,
    #[serde(borrow)]
    initial: &'a RawValue,
    #[serde(borrow)]
    rates_per_s: &'a RawValue,
    #[serde(borrow)]
    sampling: &'a RawValue,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Initial<'a> {
    #[serde(borrow)]
    a: &'a RawValue,
    #[serde(borrow)]
    b: &'a RawValue,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Rates<'a> {
    #[serde(borrow)]
    a_to_b: &'a RawValue,
    #[serde(borrow)]
    b_to_a: &'a RawValue,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Sampling<'a> {
    #[serde(borrow)]
    period_s: &'a RawValue,
    intervals: u32,
}

fn object<'a, T: Deserialize<'a>>(text: &'a str, field: &'static str) -> Result<T, InputError> {
    // Serde also accepts positional arrays for structs. This format requires objects.
    if !text.trim_start().starts_with('{') {
        return Err(InputError::new(
            "expected_object",
            field,
            "expected a JSON object",
        ));
    }
    serde_json::from_str(text)
        .map_err(|e| InputError::new("invalid_document", field, e.to_string()))
}

fn number(raw: &RawValue, field: &'static str) -> Result<f64, InputError> {
    let token = raw.get();
    let value = token
        .parse::<f64>()
        .map_err(|_| InputError::new("invalid_number", field, "expected a number"))?;
    if !value.is_finite() || value < 0.0 {
        return Err(InputError::new(
            "invalid_number",
            field,
            "expected a finite nonnegative number",
        ));
    }
    // A nonzero significand may already have rounded to 0 at this point.
    if value == 0.0
        && token
            .bytes()
            .take_while(|c| !matches!(c, b'e' | b'E'))
            .any(|c| matches!(c, b'1'..=b'9'))
    {
        return Err(InputError::new(
            "underflow",
            field,
            "nonzero number rounded to zero",
        ));
    }
    Ok(value)
}

/// A validated scenario. Its inputs are immutable throughout replay.
#[derive(Debug)]
pub struct Scenario {
    id: String,
    unit: Unit,
    initial: [f64; 2],
    rates: [f64; 2],
    period: f64,
    intervals: u32,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Sample {
    pub seconds: f64,
    pub stocks: [f64; 2],
}

impl Scenario {
    /// Validate the entire schedule before a caller reserves an output directory.
    /// Memory consumption is independent of the number of samples.
    pub fn parse(bytes: &[u8]) -> Result<Self, InputError> {
        if bytes.len() > MAX_INPUT_BYTES {
            return Err(InputError::new(
                "input_limit",
                "$",
                "scenario exceeds 64 KiB",
            ));
        }
        let text = std::str::from_utf8(bytes)
            .map_err(|_| InputError::new("encoding", "$", "expected UTF-8"))?;
        let doc: Document = object(text, "$")?;
        for (field, actual, expected) in [
            ("format", doc.format.as_str(), FORMAT),
            ("model", doc.model.as_str(), MODEL),
            ("provenance", doc.provenance.as_str(), "synthetic"),
        ] {
            if actual != expected {
                return Err(InputError::new(
                    "unsupported",
                    field,
                    format!("expected {expected}"),
                ));
            }
        }
        if !(1..=64).contains(&doc.id.len())
            || !doc.id.as_bytes()[0].is_ascii_lowercase()
            || !doc
                .id
                .bytes()
                .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || matches!(c, b'_' | b'-'))
        {
            return Err(InputError::new(
                "invalid_id",
                "id",
                "expected [a-z][a-z0-9_-]{0,63}",
            ));
        }
        let init: Initial = object(doc.initial.get(), "initial")?;
        let rates: Rates = object(doc.rates_per_s.get(), "rates_per_s")?;
        let clock: Sampling = object(doc.sampling.get(), "sampling")?;
        let a = number(init.a, "initial.a")?;
        let b = number(init.b, "initial.b")?;
        let k = number(rates.a_to_b, "rates_per_s.a_to_b")?;
        let r = number(rates.b_to_a, "rates_per_s.b_to_a")?;
        let period = number(clock.period_s, "sampling.period_s")?;
        if !(a + b).is_finite() || !(k + r).is_finite() {
            return Err(InputError::new(
                "sum_overflow",
                "$",
                "stock or rate sum overflowed",
            ));
        }
        if period == 0.0
            || !(1..=1_000_000).contains(&clock.intervals)
            || !(period * f64::from(clock.intervals)).is_finite()
        {
            return Err(InputError::new(
                "invalid_clock",
                "sampling",
                "expected a finite positive period and 1 to 1000000 intervals with finite end time",
            ));
        }
        let case = Self {
            id: doc.id,
            unit: doc.unit,
            initial: [a, b],
            rates: [k, r],
            period,
            intervals: clock.intervals,
        };
        let mut previous = -1.;
        for i in 0..case.rows() {
            let sample = case.sample(i).ok_or_else(|| {
                InputError::new(
                    "numeric_domain",
                    "$",
                    format!("unsupported stock at sample {i}"),
                )
            })?;
            if sample.seconds <= previous {
                return Err(InputError::new(
                    "invalid_clock",
                    "sampling",
                    "sample times must increase",
                ));
            }
            previous = sample.seconds;
        }
        Ok(case)
    }

    pub fn id(&self) -> &str {
        &self.id
    }
    pub fn unit(&self) -> Unit {
        self.unit
    }
    pub fn rows(&self) -> u32 {
        self.intervals + 1
    }
    pub fn end_s(&self) -> f64 {
        self.period * f64::from(self.intervals)
    }
    pub fn initial(&self) -> [f64; 2] {
        self.initial
    }
    pub fn rates_per_s(&self) -> [f64; 2] {
        self.rates
    }

    /// Each point is evaluated from the original stocks, never from a rounded row.
    pub fn sample(&self, index: u32) -> Option<Sample> {
        if index > self.intervals {
            return None;
        }
        let seconds = self.period * f64::from(index);
        let [a, b] = self.initial;
        let [k, r] = self.rates;
        Some(Sample {
            seconds,
            stocks: exchange(a, b, k, r, seconds)?,
        })
    }
}
