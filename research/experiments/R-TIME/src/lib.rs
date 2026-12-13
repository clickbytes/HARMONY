//! Finite D5-013 experiment. No continuous inputs or default physics registration.
use harmony_quantum::preparations;
use num_complex::Complex64 as C;
use serde::Serialize;

const GAPS: [f64; 4] = [1., 1.31, 1.73, 0.7];
const BIT: [usize; 4] = [8, 4, 2, 1];
const L: [f64; 3] = [0., 1. / 64., 1. / 16.];
const ERRORS: [f64; 5] = [0., 0.0001, 0.001, 0.005, 0.01];

#[derive(Clone, Copy, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
enum Kind {
    Standard,
    SourceGround,
    Defect,
    UniformScale,
}

fn energies(lambda: f64, kind: Kind) -> [f64; 16] {
    std::array::from_fn(|bits| {
        let n = BIT.map(|mask| f64::from(bits & mask != 0));
        let mut h = 0.;
        for i in 0..4 {
            h += GAPS[i] * n[i];
        }
        h -= 0.057 * n[0] * n[1] + 0.083 * n[0] * n[2] + 0.12 * n[1] * n[2];
        for i in 0..3 {
            let weight = if kind == Kind::Defect && i == 0 {
                2.
            } else {
                1.
            };
            h -= weight * lambda * GAPS[i] * GAPS[3] * n[i] * n[3];
        }
        if kind == Kind::UniformScale {
            2. * h
        } else {
            h
        }
    })
}

// Reference 0 denotes identity here. References 1..=4 select bits 0,1,2,S.
fn transport(bits: usize, reference: usize) -> usize {
    if reference == 0 || bits & BIT[reference - 1] == 0 {
        bits
    } else {
        bits ^ (15 ^ BIT[reference - 1])
    }
}

#[derive(Serialize, Clone, Copy)]
struct Sample {
    norm: f64,
    coherence: C,
    plus: [f64; 3],
}

fn measure(pair: [f64; 2], time: f64) -> Sample {
    let states = preparations();
    let [a, b] = std::array::from_fn(|i| states[2][i] * C::cis(-pair[i] * time));
    let plus = [2, 4, 0].map(|i| {
        let [u, v] = states[i];
        (u.conj() * a + v.conj() * b).norm_sqr()
    });
    Sample {
        norm: a.norm_sqr() + b.norm_sqr(),
        coherence: a.conj() * b,
        plus,
    }
}

#[derive(Serialize)]
struct Case {
    kind: Kind,
    strength: usize,
    reference: usize,
    probe: usize,
    endpoints: [usize; 3],
    omega: f64,
    coordinate: f64,
    samples: Vec<Sample>,
    paired_error: f64,
}

fn observed(kind: Kind, strength: usize, reference: usize, probe: usize) -> Case {
    let h = energies(L[strength], kind);
    let mut mapped = [0.; 16];
    for (bits, e) in h.into_iter().enumerate() {
        mapped[transport(bits, reference)] = e;
    }
    let source = usize::from(kind != Kind::SourceGround);
    let u = transport(source, reference);
    let v = transport(source | BIT[probe], reference);
    let other = u ^ BIT[probe];
    // Exactly two populated states. Use this ordered subspace for both
    // preparation and transported projectors, including collective labels.
    let pair = [mapped[u], mapped[v]];
    let mut paired_error = 0_f64;
    let samples = (0..=100)
        .map(|tick| {
            let t = f64::from(tick) / 100.;
            let s = measure(pair, t);
            let half = measure(pair.map(|x| 2. * x), t / 2.);
            paired_error = paired_error
                .max((s.coherence - half.coherence).norm())
                .max((s.norm - half.norm).abs());
            for (x, y) in s.plus.into_iter().zip(half.plus) {
                paired_error = paired_error.max((x - y).abs());
            }
            s
        })
        .collect();
    Case {
        kind,
        strength,
        reference,
        probe,
        endpoints: [u, v, other],
        omega: pair[1] - pair[0],
        coordinate: mapped[other] - mapped[u],
        samples,
        paired_error,
    }
}

#[derive(Serialize)]
struct Fit {
    rate: f64,
    distance: f64,
    separated: [bool; 5],
}

// The common rate is a nuisance parameter. On this interval every signed
// residual decreases or remains constant. Their extreme sum crosses zero
// at a minimizer of the maximum absolute error.
fn fit(target: [[f64; 3]; 3], time: f64, probes: usize, axes: usize) -> Fit {
    let envelope = |r: f64| {
        let (mut low, mut high) = (f64::INFINITY, f64::NEG_INFINITY);
        for i in 0..3 {
            if probes & (1 << i) == 0 {
                continue;
            }
            let (s, c) = (GAPS[i] * r * time).sin_cos();
            for (j, p) in [0.5 * (1. + c), 0.5 * (1. - s), 0.5]
                .into_iter()
                .enumerate()
            {
                if axes & (1 << j) == 0 {
                    continue;
                }
                let d = p - target[i][j];
                low = low.min(d);
                high = high.max(d);
            }
        }
        (low, high)
    };
    let (mut a, mut b) = (0.9, 1.);
    for _ in 0..55 {
        let mid = (a + b) * 0.5;
        let (low, high) = envelope(mid);
        if low + high > 0. {
            a = mid;
        } else {
            b = mid;
        }
    }
    let rate = (a + b) * 0.5;
    let (low, high) = envelope(rate);
    let distance = high.max(-low);
    Fit {
        rate,
        distance,
        separated: ERRORS.map(|e| distance > 2. * e + 2e-12),
    }
}

#[derive(Serialize)]
struct Panel {
    strength: usize,
    probes: usize,
    axes: usize,
    fits: Vec<Fit>,
}

#[derive(Serialize)]
pub struct Experiment {
    cases: Vec<Case>,
    panels: Vec<Panel>,
}

pub fn experiment() -> Experiment {
    let mut cases = Vec::new();
    let mut panels = Vec::new();
    for strength in 0..3 {
        for kind in [
            Kind::Standard,
            Kind::SourceGround,
            Kind::Defect,
            Kind::UniformScale,
        ] {
            for reference in 0..5 {
                for probe in 0..3 {
                    cases.push(observed(kind, strength, reference, probe));
                }
            }
        }
        let source: [&Case; 3] = std::array::from_fn(|probe| {
            cases
                .iter()
                .find(|row| {
                    row.kind == Kind::Defect
                        && row.reference == 0
                        && row.strength == strength
                        && row.probe == probe
                })
                .unwrap()
        });
        for probes in 1..8 {
            for axes in [1, 2, 4, 3] {
                let fits = (0..=90)
                    .map(|tick| {
                        fit(
                            source.map(|c| c.samples[tick].plus),
                            tick as f64 / 100.,
                            probes,
                            axes,
                        )
                    })
                    .collect();
                panels.push(Panel {
                    strength,
                    probes,
                    axes,
                    fits,
                });
            }
        }
    }
    Experiment { cases, panels }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn xor_is_involutive() {
        for r in 0..5 {
            for x in 0..16 {
                assert_eq!(transport(transport(x, r), r), x);
            }
        }
    }
    #[test]
    fn same_clock_after_joint_transport() {
        let a = observed(Kind::Defect, 2, 1, 0);
        let b = observed(Kind::Defect, 2, 0, 0);
        assert_eq!(a.omega, b.omega);
        assert_ne!(a.omega, a.coordinate);
        assert!(a.samples[50].plus[1] < 0.5);
        assert_eq!(a.samples[50].plus, b.samples[50].plus);
        assert_eq!(a.paired_error, 0.);
    }
    #[test]
    fn blind_controls() {
        for panel in experiment().panels {
            let sensitive =
                panel.strength != 0 && panel.probes & 1 != 0 && panel.probes > 1 && panel.axes != 4;
            for (tick, f) in panel.fits.iter().enumerate() {
                assert_eq!(f.separated[0], sensitive && tick != 0);
                assert!(f.separated.windows(2).all(|p| p[0] || !p[1]));
                assert!((0.9..=1.).contains(&f.rate));
            }
        }
    }
}
