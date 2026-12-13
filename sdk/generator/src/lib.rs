//! Six closed, non-extensible input routes for one hydrogenic calculation.
#![forbid(unsafe_code)]
use harmony_reference::hydrogen_j;
use serde::{Deserialize, Serialize};
use std::f64::consts::{E, TAU};

// Exact defining values rounded once for binary64, tested against SI-2019.
const H: f64 = 6.62607015e-34;
const C: f64 = 299792458.;
pub const LEVELS: [u32; 4] = [1, 2, 4, 8];

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Error {
    Profile,
    Domain,
    Kernel,
}

#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub enum Profile {
    #[default]
    Reference,
    Experiment(Alternative),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Alternative {
    Spectral,
    Moment,
    Pair,
    Lookup,
    Compensated,
}

/// Each variant exposes only its declared inference inputs. Ratios are dimensionless.
#[derive(Debug, Clone, Copy, Deserialize, Serialize, PartialEq)]
#[serde(rename_all = "lowercase", deny_unknown_fields)]
pub enum Request {
    Direct { mass_kg: f64, alpha: f64 },
    Spectral { mass_kg: f64, rydberg_per_m: f64 },
    Moment { mass_kg: f64, proton_ratio: f64 },
    Pair { mass_kg: f64 },
    Lookup { mass_kg: f64 },
    Compensated { rydberg_per_m: f64 },
}

#[derive(Debug, Clone, Copy, Serialize, PartialEq)]
pub struct Reading {
    pub request: Request,
    pub experimental: bool,
    pub energy_encoded: bool,
    pub selection_inputs: &'static [&'static str],
    pub mass_kg: f64,
    pub alpha: f64,
    pub levels: [u32; 4],
    pub energies_j: [f64; 4],
    pub bohr_m: f64,
}

// Fixed transcriptions of SEED iteration 107, not dynamically loaded expressions.
fn selected_a() -> f64 {
    (6. + 6.0_f64.powf(E / 4.0_f64.powi(5))).powi(2)
}
fn selected_pair() -> f64 {
    let b = 8. - 2.0_f64.powf((2.0_f64 / 9.).powi(7)) / 5.;
    1. / (selected_a() * b.sqrt())
}

fn bound(x: f64, min: f64, max: f64) -> Result<f64, Error> {
    if (min..=max).contains(&x) {
        Ok(x)
    } else {
        Err(Error::Domain)
    }
}
fn rydberg(x: f64) -> Result<f64, Error> {
    bound(x, 1.07e7, 1.12e7)
}

impl Profile {
    pub fn evaluate(self, request: Request) -> Result<Reading, Error> {
        use Alternative::*;
        const FIT: &[&str] = &["alpha", "tab_p"];
        let (m, a, encoded, selection): (f64, f64, bool, &'static [&'static str]) =
            match (self, request) {
                (Self::Reference, Request::Direct { mass_kg, alpha }) => {
                    (mass_kg, alpha, false, &[])
                }
                (
                    Self::Experiment(Spectral),
                    Request::Spectral {
                        mass_kg,
                        rydberg_per_m,
                    },
                ) => {
                    let r = rydberg(rydberg_per_m)?;
                    (mass_kg, (2. * H * r / (mass_kg * C)).sqrt(), true, &[])
                }
                (
                    Self::Experiment(Moment),
                    Request::Moment {
                        mass_kg,
                        proton_ratio,
                    },
                ) => {
                    let p = bound(proton_ratio, 2.7, 2.9)?;
                    (mass_kg, 1. / (selected_a() * p), false, FIT)
                }
                (Self::Experiment(Pair), Request::Pair { mass_kg }) => {
                    (mass_kg, selected_pair(), false, FIT)
                }
                (Self::Experiment(Lookup), Request::Lookup { mass_kg }) => {
                    (mass_kg, 7.2973525643e-3, false, &["alpha"])
                }
                (Self::Experiment(Compensated), Request::Compensated { rydberg_per_m }) => {
                    let a = selected_pair();
                    (2. * H * rydberg(rydberg_per_m)? / (C * a * a), a, true, FIT)
                }
                _ => return Err(Error::Profile),
            };
        let m = bound(m, 8.9e-31, 9.3e-31)?;
        let a = bound(a, 0.0071, 0.0075)?;
        let mut energies_j = [0.; 4];
        for (out, n) in energies_j.iter_mut().zip(LEVELS) {
            *out = hydrogen_j(m, C, a, n).map_err(|_| Error::Kernel)?;
        }
        Ok(Reading {
            request,
            experimental: self != Self::Reference,
            energy_encoded: encoded,
            selection_inputs: selection,
            mass_kg: m,
            alpha: a,
            levels: LEVELS,
            energies_j,
            bohr_m: H / (TAU * m * a * C),
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const M: f64 = 9.1093837139e-31;
    const A: f64 = 0.0072973525643;
    const R: f64 = 10973731.568157;
    const D: Request = Request::Direct {
        mass_kg: M,
        alpha: A,
    };

    #[test]
    fn exact_sources() {
        let si: serde_json::Value =
            serde_json::from_str(include_str!("../../../knowledge/constants/si.json")).unwrap();
        for (name, expected) in [("h", H), ("c", C)] {
            let record = si["values"]
                .as_array()
                .unwrap()
                .iter()
                .find(|r| r["id"] == name)
                .unwrap();
            assert_eq!(
                record["value"].as_str().unwrap().parse::<f64>().unwrap(),
                expected
            );
        }
    }

    #[test]
    fn profile_matrix() {
        use Alternative::*;
        let modes = [
            Profile::Reference,
            Profile::Experiment(Spectral),
            Profile::Experiment(Moment),
            Profile::Experiment(Pair),
            Profile::Experiment(Lookup),
            Profile::Experiment(Compensated),
        ];
        let req = [
            D,
            Request::Spectral {
                mass_kg: M,
                rydberg_per_m: R,
            },
            Request::Moment {
                mass_kg: M,
                proton_ratio: 2.79284734463,
            },
            Request::Pair { mass_kg: M },
            Request::Lookup { mass_kg: M },
            Request::Compensated { rydberg_per_m: R },
        ];
        let reference = Profile::default().evaluate(D).unwrap();
        for (i, p) in modes.iter().enumerate() {
            for (j, &row) in req.iter().enumerate() {
                let result = p.evaluate(row);
                if i == j {
                    let r = result.unwrap();
                    assert_eq!(r.experimental, i != 0);
                    assert_eq!(r.energy_encoded, i == 1 || i == 5);
                    assert_eq!(r.selection_inputs.is_empty(), i < 2);
                } else {
                    assert_eq!(result, Err(Error::Profile));
                }
                assert_eq!(Profile::default().evaluate(D).unwrap(), reference);
            }
        }
    }

    #[test]
    fn domain() {
        use Alternative::*;
        for x in [
            0.,
            -1.,
            1.,
            f64::NAN,
            f64::INFINITY,
            f64::MAX,
            f64::MIN_POSITIVE,
        ] {
            for req in [
                Request::Direct {
                    mass_kg: x,
                    alpha: A,
                },
                Request::Direct {
                    mass_kg: M,
                    alpha: x,
                },
            ] {
                assert_eq!(Profile::default().evaluate(req), Err(Error::Domain));
            }
            assert_eq!(
                Profile::Experiment(Moment).evaluate(Request::Moment {
                    mass_kg: M,
                    proton_ratio: x
                }),
                Err(Error::Domain)
            );
            assert_eq!(
                Profile::Experiment(Compensated)
                    .evaluate(Request::Compensated { rydberg_per_m: x }),
                Err(Error::Domain)
            );
        }
        // An in-range input can still imply an out-of-range reconstructed quantity.
        assert_eq!(
            Profile::Experiment(Compensated).evaluate(Request::Compensated {
                rydberg_per_m: 1.07e7
            }),
            Err(Error::Domain)
        );
    }
}
