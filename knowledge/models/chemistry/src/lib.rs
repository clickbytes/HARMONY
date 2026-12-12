//! Fixed synthetic ideal reactions. Inputs and outputs are intensive in a
//! one-cubic-metre cell, except where an extensive unit is explicitly named.
#![forbid(unsafe_code)]
use harmony_thermo::{Error as ThermoError, Ideal, KELVIN, Order, Potential, STANDARD_MOL_M3};
use serde::Serialize;

pub const VOLUME_M3: f64 = 1.;
pub const PPM: u32 = 1_000_000;
pub const LAST_MS: u32 = 60_000;

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Case {
    Isomer,
    Association,
}

#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Species {
    pub label: &'static str,
    pub xy_units: [u8; 2],
    pub charge: i8,
    pub molar_mass_g_mol: u16,
}

#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Definition {
    pub case: Case,
    pub species: Vec<Species>,
    pub stoichiometry: Vec<i8>,
    pub forward_order: Order,
    /// First order in s^-1 or association in m^3 mol^-1 s^-1.
    pub forward: f64,
    pub reverse_per_s: f64,
    pub equilibrium_constant: f64,
    pub enthalpy_over_rt: f64,
    pub kelvin: f64,
    pub standard_mol_m3: f64,
}

impl Case {
    pub fn definition(self) -> Definition {
        let species = |label, xy_units, charge, molar_mass_g_mol| Species {
            label,
            xy_units,
            charge,
            molar_mass_g_mol,
        };
        match self {
            Case::Isomer => Definition {
                case: self,
                species: vec![species("P", [1, 0], 0, 10), species("Q", [1, 0], 0, 10)],
                stoichiometry: vec![-1, 1],
                forward_order: Order::First,
                forward: 0.15,
                reverse_per_s: 0.05,
                equilibrium_constant: 3.,
                enthalpy_over_rt: 1.,
                kelvin: KELVIN,
                standard_mol_m3: STANDARD_MOL_M3,
            },
            Case::Association => Definition {
                case: self,
                species: vec![
                    species("X+", [1, 0], 1, 10),
                    species("Y-", [0, 1], -1, 20),
                    species("XY", [1, 1], 0, 30),
                ],
                stoichiometry: vec![-1, -1, 1],
                forward_order: Order::Association,
                forward: 0.25,
                reverse_per_s: 0.125,
                equilibrium_constant: 2000.,
                enthalpy_over_rt: -2.,
                kelvin: KELVIN,
                standard_mol_m3: STANDARD_MOL_M3,
            },
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Error {
    Thermodynamics(ThermoError),
    Shape,
    FormulaBalance,
    MassBalance,
    ChargeBalance,
    UnsupportedLaw,
    UnsupportedPreparation,
    Concentration,
    Time,
    Numerical,
}

impl From<ThermoError> for Error {
    fn from(e: ThermoError) -> Self {
        Self::Thermodynamics(e)
    }
}

/// Only validated profiles can evolve. No untrusted source expression is evaluated.
#[derive(Clone, Debug, Serialize)]
pub struct Model {
    definition: Definition,
    ideal: Ideal,
    standard_gibbs_j_mol: f64,
    standard_enthalpy_j_mol: f64,
    log_balance_upper: f64,
}

impl Definition {
    pub fn compile(self) -> Result<Model, Error> {
        let reference = self.case.definition();
        let n = reference.species.len();
        if self.species.len() != n || self.stoichiometry.len() != n {
            return Err(Error::Shape);
        }
        let mut units = [0i64; 2];
        let (mut mass, mut charge) = (0i64, 0i64);
        for (s, &nu) in self.species.iter().zip(&self.stoichiometry) {
            let coefficient = i64::from(nu);
            for (dst, count) in units.iter_mut().zip(s.xy_units) {
                *dst += coefficient * i64::from(count);
            }
            mass += coefficient * i64::from(s.molar_mass_g_mol);
            charge += coefficient * i64::from(s.charge);
        }
        if units != [0, 0] {
            return Err(Error::FormulaBalance);
        }
        if mass != 0 {
            return Err(Error::MassBalance);
        }
        if charge != 0 {
            return Err(Error::ChargeBalance);
        }
        let ideal = Ideal::new(self.kelvin, self.standard_mol_m3)?;
        if self.equilibrium_constant <= 0. || !self.equilibrium_constant.is_normal() {
            return Err(ThermoError::Coefficient.into());
        }
        let standard_gibbs_j_mol = -ideal.rt_j_mol() * self.equilibrium_constant.ln();
        let log_balance_upper = ideal.check_rates(
            self.forward,
            self.reverse_per_s,
            self.forward_order,
            standard_gibbs_j_mol,
        )?;
        // A balanced different reaction is still outside these two analytical solutions.
        if self != reference {
            return Err(Error::UnsupportedLaw);
        }
        let standard_enthalpy_j_mol = self.enthalpy_over_rt * ideal.rt_j_mol();
        Ok(Model {
            definition: self,
            ideal,
            standard_gibbs_j_mol,
            standard_enthalpy_j_mol,
            log_balance_upper,
        })
    }
}

#[derive(Clone, Copy, Debug, Serialize, PartialEq)]
pub struct Rates {
    pub forward: f64,
    pub reverse: f64,
    pub net: f64,
}

#[derive(Clone, Debug, Serialize, PartialEq)]
pub struct Sample {
    pub elapsed_ms: u32,
    pub concentration_mol_m3: Vec<f64>,
    pub rates_mol_m3_s: Rates,
    pub chemical_potentials_j_mol: Vec<Potential>,
    pub reaction_gibbs_j_mol: Potential,
    pub xy_inventory_mol: [f64; 2],
    pub mass_g: f64,
    pub signed_charge_mol: f64,
    pub extent_mol: f64,
    pub heat_into_solution_j: f64,
    pub heat_into_bath_j: f64,
}

impl Model {
    /// Evaluate only the fixed-inventory manifold. Concentrations in mol/m³.
    pub fn rates(&self, c: &[f64]) -> Result<Rates, Error> {
        if c.len() != self.definition.species.len() {
            return Err(Error::Shape);
        }
        if c.iter().any(|v| !(0.0..=1.0).contains(v)) {
            return Err(Error::Concentration);
        }
        let p = c[c.len() - 1];
        if (c[0] + p - 1.).abs() > 8. * f64::EPSILON
            || (self.definition.case == Case::Association && c[0] != c[1])
        {
            return Err(Error::UnsupportedPreparation);
        }
        let forward = match self.definition.case {
            Case::Isomer => self.definition.forward * c[0],
            Case::Association => self.definition.forward * c[0] * c[1],
        };
        let reverse = self.definition.reverse_per_s * p;
        if (c[0] > 0. && !forward.is_normal()) || (p > 0. && !reverse.is_normal()) {
            return Err(Error::Numerical);
        }
        Ok(Rates {
            forward,
            reverse,
            net: forward - reverse,
        })
    }

    /// The product fraction is relative to the initial one-mole X inventory.
    /// Times are elapsed from that preparation, not from the previous call.
    pub fn sample(&self, product_ppm: u32, elapsed_ms: u32) -> Result<Sample, Error> {
        if product_ppm > PPM {
            return Err(Error::UnsupportedPreparation);
        }
        if elapsed_ms > LAST_MS {
            return Err(Error::Time);
        }
        let t = f64::from(elapsed_ms) / 1000.;
        let p0 = f64::from(product_ppm) / f64::from(PPM);
        let x0 = f64::from(PPM - product_ppm) / f64::from(PPM);
        let f = self.definition.forward;
        let r = self.definition.reverse_per_s;
        let c = match self.definition.case {
            Case::Isomer => {
                let pair = harmony_core::exchange(x0, p0, f, r, t).ok_or(Error::Numerical)?;
                pair.to_vec()
            }
            Case::Association => {
                // x' = r(1-x) - f*x^2 with both conserved concentrations exactly 1 mol/m³.
                // Write d=x-xeq. Then d'=-lambda*d-f*d^2. The two
                // concentrations are updated by the same signed extent.
                let lambda = (r * r + 4. * f * r).sqrt();
                let xeq = 2. * r / (r + lambda);
                let d = x0 - xeq;
                let one_minus_decay = -(-lambda * t).exp_m1();
                let alpha = f * d / lambda;
                let converted = d * one_minus_decay * (1. + alpha) / (1. + alpha * one_minus_decay);
                let x = x0 - converted;
                vec![x, x, p0 + converted]
            }
        };
        let rates = self.rates(&c)?;
        let mut inventory = [0.; 2];
        let (mut mass, mut charge) = (0., 0.);
        let mut potentials = Vec::with_capacity(c.len());
        let mut dg = 0.;
        let mut limit = None;
        for ((s, nu), &conc) in self
            .definition
            .species
            .iter()
            .zip(&self.definition.stoichiometry)
            .zip(&c)
        {
            let amount = conc * VOLUME_M3;
            for (dst, count) in inventory.iter_mut().zip(s.xy_units) {
                *dst += f64::from(count) * amount;
            }
            mass += amount * f64::from(s.molar_mass_g_mol);
            charge += amount * f64::from(s.charge);
            let standard = if *nu > 0 {
                self.standard_gibbs_j_mol
            } else {
                0.
            };
            let mu = self.ideal.chemical_potential(standard, conc)?;
            potentials.push(mu);
            match mu {
                Potential::Finite(v) => dg += f64::from(*nu) * v,
                Potential::NegativeInfinity => {
                    // Only one side can be absent on the admitted manifold.
                    let sign = if *nu < 0 {
                        Potential::PositiveInfinity
                    } else {
                        Potential::NegativeInfinity
                    };
                    if limit.is_some_and(|previous| previous != sign) {
                        return Err(Error::Numerical);
                    }
                    limit = Some(sign);
                }
                Potential::PositiveInfinity => return Err(Error::Numerical),
            }
        }
        let extent = (c[c.len() - 1] - p0) * VOLUME_M3;
        let q = self.standard_enthalpy_j_mol * extent;
        Ok(Sample {
            elapsed_ms,
            concentration_mol_m3: c,
            rates_mol_m3_s: rates,
            chemical_potentials_j_mol: potentials,
            reaction_gibbs_j_mol: limit.unwrap_or(Potential::Finite(dg)),
            xy_inventory_mol: inventory,
            mass_g: mass,
            signed_charge_mol: charge,
            extent_mol: extent,
            heat_into_solution_j: q,
            heat_into_bath_j: -q,
        })
    }
}
