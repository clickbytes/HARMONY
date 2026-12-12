use harmony_interactions::Parameters;
use serde::{Deserialize, Deserializer, de::Error};
use serde_json::value::RawValue;

pub const MODEL: &str = "linear_transport_3/1";
pub const MAX_BYTES: usize = 65536;
const MIN: f64 = 1.0 / 1_048_576.0;

/// Strictly decode numeric tokens before range checks so a tiny nonzero
/// coefficient cannot become a silently disconnected edge.
#[derive(Clone, Copy)]
struct Scalar(f64);

impl<'de> Deserialize<'de> for Scalar {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        let token = <&RawValue>::deserialize(d)?.get();
        let value = token.parse::<f64>().map_err(D::Error::custom)?;
        let nonzero = token
            .bytes()
            .take_while(|c| !matches!(c, b'e' | b'E'))
            .any(|c| matches!(c, b'1'..=b'9'));
        if !value.is_finite() || (nonzero && value.abs() < MIN) {
            return Err(D::Error::custom("unsupported numerical magnitude"));
        }
        Ok(Self(value))
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Document<'a> {
    format: String,
    model: String,
    id: String,
    unit: String,
    frame: String,
    provenance: String,
    initial: [Scalar; 3],
    #[serde(borrow)]
    rates_per_s: &'a RawValue,
    #[serde(borrow)]
    inflow_a: &'a RawValue,
    #[serde(borrow)]
    sampling: &'a RawValue,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Rates {
    a_to_b: Scalar,
    b_to_a: Scalar,
    b_to_c: Scalar,
    c_to_b: Scalar,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Inflow {
    start_mol_per_s: Scalar,
    slope_mol_per_s2: Scalar,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Sampling {
    period_s: u32,
    intervals: u32,
}

fn object<'a, T: Deserialize<'a>>(text: &'a str) -> Result<T, String> {
    if !text.trim_start().starts_with('{') {
        return Err("expected JSON object".into());
    }
    serde_json::from_str(text).map_err(|e| e.to_string())
}

/// Frozen transfer rates, initial stocks in mol and linear forcing in laboratory seconds.
#[derive(Debug)]
pub struct Network {
    pub(crate) id: String,
    pub(crate) initial: [f64; 3],
    pub(crate) edges: [Parameters; 2],
    feed: f64,
    slope: f64,
}

impl Network {
    pub fn parse(bytes: &[u8]) -> Result<Self, String> {
        if bytes.len() > MAX_BYTES {
            return Err("input exceeds 64 KiB".into());
        }
        let doc: Document = object(std::str::from_utf8(bytes).map_err(|_| "invalid UTF-8")?)?;
        if doc.format != "harmony.network/1"
            || doc.model != MODEL
            || doc.provenance != "synthetic"
            || doc.unit != "mol"
            || doc.frame != "laboratory"
        {
            return Err("unrecognized model, provenance, unit or frame".into());
        }
        if doc.id.len() > 48
            || !doc.id.starts_with(|c: char| c.is_ascii_lowercase())
            || !doc
                .id
                .bytes()
                .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || matches!(c, b'_' | b'-'))
        {
            return Err("invalid scenario id".into());
        }
        let sampling: Sampling = object(doc.sampling.get())?;
        if sampling.period_s != 1 || sampling.intervals != 30 {
            return Err("unsupported observation clock".into());
        }
        let rates: Rates = object(doc.rates_per_s.get())?;
        let input: Inflow = object(doc.inflow_a.get())?;
        let initial = doc.initial.map(|x| x.0);
        let edge = |Scalar(f), Scalar(r)| Parameters::Exchange {
            forward_per_s: f,
            reverse_per_s: r,
        };
        if !initial.iter().all(|v| (0.0..=32.).contains(v)) {
            return Err("stock outside domain".into());
        }
        if ![rates.a_to_b, rates.b_to_a, rates.b_to_c, rates.c_to_b]
            .iter()
            .all(|v| (0.0..=0.25).contains(&v.0))
        {
            return Err("rate outside domain".into());
        }
        let network = Self {
            id: doc.id,
            initial,
            edges: [
                edge(rates.a_to_b, rates.b_to_a),
                edge(rates.b_to_c, rates.c_to_b),
            ],
            feed: input.start_mol_per_s.0,
            slope: input.slope_mol_per_s2.0,
        };
        if network.slope.abs() > 0.001
            || ![0., 30.]
                .iter()
                .all(|&t| (0.0..=0.1).contains(&network.inflow(t)))
        {
            return Err("inflow outside domain".into());
        }
        Ok(network)
    }
    pub fn inflow(&self, t: f64) -> f64 {
        self.slope.mul_add(t, self.feed)
    }
    pub fn boundary_integral(&self, t: f64) -> f64 {
        t * self.inflow(0.5 * t)
    }
}
