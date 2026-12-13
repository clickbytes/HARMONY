//! Closed, constant two-level system. See research/protocols/quantum.md.
use num_complex::Complex64 as C;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::f64::consts::{FRAC_1_SQRT_2 as R, TAU};
use std::sync::OnceLock;

pub type State = [C; 2];
pub type Operator = [State; 2];
const ZERO: C = C::new(0., 0.);
const ONE: C = C::new(1., 0.);
const ID: Operator = [[ONE, ZERO], [ZERO, ONE]];
pub const DRIVES: [[f64; 3]; 5] = [
    [0., 0., TAU],
    [TAU, 0., 0.],
    [0., TAU, 0.],
    [2., 3., 6.],
    [0.; 3],
];
pub const RATES: [u32; 5] = [16, 64, 256, 1024, 4096];

/// Z+, Z-, X+, X-, Y+, Y-, iX+ in that order.
pub fn preparations() -> [State; 7] {
    let a = ONE * R;
    let b = C::i() * R;
    [
        [ONE, ZERO],
        [ZERO, ONE],
        [a, a],
        [a, -a],
        [a, b],
        [a, -b],
        [b, b],
    ]
}

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    Drive,
    Resolution,
    Time,
    State,
    Constants,
}

fn hbar() -> Result<f64, Error> {
    static VALUE: OnceLock<Option<f64>> = OnceLock::new();
    VALUE
        .get_or_init(|| {
            let raw = include_str!("../../../constants/si.json").replace("\r\n", "\n");
            if format!("{:x}", Sha256::digest(raw.as_bytes()))
                != "86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19"
            {
                return None;
            }
            let si: serde_json::Value = serde_json::from_str(&raw).ok()?;
            let h = si["values"]
                .as_array()?
                .iter()
                .find(|r| r["id"] == "h" && r["unit"] == "J s")?;
            Some(h["value"].as_str()?.parse::<f64>().ok()? / TAU)
        })
        .ok_or(Error::Constants)
}

fn apply(a: Operator, v: State) -> State {
    a.map(|[x, y]| x * v[0] + y * v[1])
}

fn product(a: Operator, b: Operator) -> Operator {
    a.map(|[x, y]| std::array::from_fn(|j| x * b[0][j] + y * b[1][j]))
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Frame {
    pub tick: u32,
    pub u: Operator,
    pub psi: State,
    /// Independent plus and minus projections for X, Y, Z in order.
    pub probabilities: [[f64; 2]; 3],
    pub energy_j: f64,
}

#[derive(Debug)]
pub struct Spin {
    frequency: Operator,
    increment: Operator,
    steps_per_tick: u32,
    hbar: f64,
}

impl Spin {
    /// The five protocol drives (rad/s) and their time reversals.
    pub fn new(omega: [f64; 3], steps_per_s: u32) -> Result<Self, Error> {
        if !DRIVES.contains(&omega) && !DRIVES.contains(&omega.map(|w| -w)) {
            return Err(Error::Drive);
        }
        if !RATES.contains(&steps_per_s) {
            return Err(Error::Resolution);
        }
        let [x, y, z] = omega;
        let frequency = [[C::from(z), C::new(x, -y)], [C::new(x, y), C::from(-z)]];
        // B = omega.sigma dt/4, B^2 = b^2 I.
        // (I+iB)^-1 (I-iB) = ((1-b^2)I - 2iB)/(1+b^2).
        let scale = 0.25 / f64::from(steps_per_s);
        let square = (x * x + y * y + z * z) * scale * scale;
        let increment = std::array::from_fn(|i| {
            std::array::from_fn(|j| {
                (ID[i][j] * (1. - square) - C::i() * (2. * scale) * frequency[i][j]) / (1. + square)
            })
        });
        Ok(Self {
            frequency,
            increment,
            steps_per_tick: steps_per_s / 16,
            hbar: hbar()?,
        })
    }

    /// Return ticks 0 through last_tick inclusive, 16 ticks/s.
    /// Accept unit squared norm within 3e-12, without rescaling. Only a single
    /// reversal of a protocol preparation has been tested for re-entry.
    pub fn trajectory(&self, initial: State, last_tick: u32) -> Result<Vec<Frame>, Error> {
        if last_tick > 32 {
            return Err(Error::Time);
        }
        let norm = initial[0].norm_sqr() + initial[1].norm_sqr();
        // Allow one computed endpoint as input to its inverse. At |omega| <= 7,
        // a 3e-12 squared-norm defect spends <=1.05e-11 of the 2e-11
        // energy budget, leaving room for the second propagation.
        if !norm.is_finite() || (norm - 1.).abs() > 3e-12 {
            return Err(Error::State);
        }
        let mut u = ID;
        let mut frames = Vec::with_capacity(last_tick as usize + 1);
        for tick in 0..=last_tick {
            if tick != 0 {
                for _ in 0..self.steps_per_tick {
                    u = product(self.increment, u)
                }
            }
            let psi = apply(u, initial);
            let [a, b] = psi;
            let [c, d] = apply(self.frequency, psi);
            let probabilities = [
                [(a + b) * R, (a - b) * R],
                [(a - C::i() * b) * R, (a + C::i() * b) * R],
                psi,
            ]
            .map(|pair| pair.map(|amp| amp.norm_sqr()));
            frames.push(Frame {
                tick,
                u,
                psi,
                probabilities,
                energy_j: (a.conj() * c + b.conj() * d).re * (self.hbar / 2.),
            });
        }
        Ok(frames)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn invalid_inputs() {
        for w in [[0., 0., 1.], [f64::NAN, 0., 0.], [0., f64::INFINITY, 0.]] {
            assert_eq!(Spin::new(w, 16).unwrap_err(), Error::Drive);
        }
        for rate in [0, 1, 128, u32::MAX] {
            assert_eq!(Spin::new(DRIVES[0], rate).unwrap_err(), Error::Resolution);
        }
        let op = Spin::new(DRIVES[0], 16).unwrap();
        assert_eq!(op.trajectory(ID[0], 33).unwrap_err(), Error::Time);
        for v in [
            ZERO,
            C::from(0.9999999999),
            C::from(1.0 + 2e-12),
            C::from(1.0 - 2e-12),
            C::from(f64::NAN),
            C::from(f64::MAX),
        ] {
            assert_eq!(op.trajectory([v, ZERO], 0).unwrap_err(), Error::State);
        }
    }
    #[test]
    fn reverse_returned_states() {
        for w in DRIVES {
            for rate in RATES {
                let fwd = Spin::new(w, rate).unwrap();
                let rev = Spin::new(w.map(|x| -x), rate).unwrap();
                for initial in preparations() {
                    let frames = fwd.trajectory(initial, 32).unwrap();
                    for f in &frames {
                        assert!(rev.trajectory(f.psi, 0).is_ok());
                    }
                    let back = rev.trajectory(frames[32].psi, 32).unwrap();
                    for (a, b) in back.iter().zip(frames.iter().rev()) {
                        for k in 0..2 {
                            assert!((a.psi[k] - b.psi[k]).norm() <= 2e-11);
                        }
                        assert!((a.psi[0].norm_sqr() + a.psi[1].norm_sqr() - 1.).abs() <= 2e-11);
                    }
                }
            }
        }
    }
    #[test]
    fn inverse() {
        for w in DRIVES {
            for rate in RATES {
                let forward = Spin::new(w, rate).unwrap().trajectory(ID[0], 32).unwrap();
                let reverse = Spin::new(w.map(|x| -x), rate)
                    .unwrap()
                    .trajectory(ID[1], 32)
                    .unwrap();
                for (f, r) in forward.iter().zip(reverse) {
                    let back = product(r.u, f.u);
                    for (a, b) in back.iter().flatten().zip(ID.iter().flatten()) {
                        assert!((a - b).norm() < 2e-11)
                    }
                }
            }
        }
    }
    #[test]
    fn rotation_sense_and_energy() {
        let op = Spin::new(DRIVES[0], 4096).unwrap();
        let frames = op.trajectory(preparations()[2], 4).unwrap();
        assert!(frames[4].probabilities[1][0] > 0.999999);
        assert!(frames[4].energy_j.abs() < 1e-46);
        assert!((op.trajectory(ID[0], 0).unwrap()[0].energy_j - 3.313035075e-34).abs() < 1e-48);
    }
}
