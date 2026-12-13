//! Cell-centered finite volumes in a 1 m column of cross-section 1 m².
//! All internal stocks and signed transfers are amounts in mol.
#![forbid(unsafe_code)]
use harmony_chemistry::Case;
use serde::Serialize;
use std::f64::consts::PI;

pub const GRIDS: [usize; 5] = [4, 8, 16, 32, 64];
pub const CLOCKS: [u32; 5] = [20, 100, 200, 400, 800];
const LOCAL_LIMIT_MOL: f64 = 1e-11;
type Pair = [f64; 2];

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Profile {
    Static,
    Exchange,
    Diffusion,
    Coupled,
    Boundary,
    Stiff,
    Impulse,
}

pub const PROFILES: [Profile; 7] = [
    Profile::Static,
    Profile::Exchange,
    Profile::Diffusion,
    Profile::Coupled,
    Profile::Boundary,
    Profile::Stiff,
    Profile::Impulse,
];

#[derive(Clone, Copy, Debug, Eq, PartialEq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Error {
    Grid,
    Clock,
    StepRestriction,
    Reference,
    Concentration,
    Balance,
    Arithmetic,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Plan {
    profile: Profile,
    cells: usize,
    steps_per_s: u32,
    diffusion_m2_s: f64,
    forward_per_s: f64,
    reverse_per_s: f64,
    /// Order is left then right. Each value is positive towards increasing x.
    boundary_flux_mol_m2_s: [Pair; 2],
}

impl Plan {
    pub fn new(profile: Profile, cells: usize, steps_per_s: u32) -> Result<Self, Error> {
        if !GRIDS.contains(&cells) {
            return Err(Error::Grid);
        }
        if !CLOCKS.contains(&steps_per_s) {
            return Err(Error::Clock);
        }
        let diffuses = !matches!(profile, Profile::Static | Profile::Exchange);
        // For D = 1/100 m²/s and length 1 m this is exactly D dt/h² > 1/2.
        if diffuses && 2 * cells * cells > 100 * steps_per_s as usize {
            return Err(Error::StepRestriction);
        }
        let (forward_per_s, reverse_per_s) = match profile {
            Profile::Exchange | Profile::Coupled | Profile::Stiff => {
                let law = Case::Isomer.definition();
                let factor = if profile == Profile::Stiff {
                    10000.
                } else {
                    1.
                };
                let rates = (factor * law.forward, factor * law.reverse_per_s);
                law.compile().map_err(|_| Error::Reference)?;
                rates
            }
            _ => (0., 0.),
        };
        let boundary_flux_mol_m2_s = match profile {
            Profile::Boundary => [[0.002, 0.], [0.001, 0.]],
            _ => [[0.; 2]; 2],
        };
        Ok(Self {
            profile,
            cells,
            steps_per_s,
            diffusion_m2_s: if diffuses { 0.01 } else { 0. },
            forward_per_s,
            reverse_per_s,
            boundary_flux_mol_m2_s,
        })
    }

    fn initial(self) -> Vec<Pair> {
        let h = 1. / self.cells as f64;
        let z = PI * h / 2.;
        (0..self.cells)
            .map(|i| {
                let x = (i as f64 + 0.5) * h;
                let c = match self.profile {
                    Profile::Exchange => [0.5, 0.5],
                    Profile::Boundary => [0.5 - 0.2 * x + 0.05 * (x * x + h * h / 12.), 0.25],
                    Profile::Impulse => [if i == 0 { 1. } else { 0. }, 0.],
                    _ => {
                        let p = 0.5 + 0.25 * (z.sin() / z) * (PI * x).cos();
                        [p, 1. - p]
                    }
                };
                c.map(|value| value * h)
            })
            .collect()
    }

    fn euler(self, initial: &[Pair], next: &mut [Pair], faces: &mut [Pair]) -> Result<(), Error> {
        let dt = 1. / f64::from(self.steps_per_s);
        let nu = self.diffusion_m2_s * (self.cells * self.cells) as f64 * dt;
        faces[0] = self.boundary_flux_mol_m2_s[0].map(|j| j * dt);
        faces[self.cells] = self.boundary_flux_mol_m2_s[1].map(|j| j * dt);
        for (face, pair) in faces[1..self.cells].iter_mut().zip(initial.windows(2)) {
            for (s, value) in face.iter_mut().enumerate() {
                *value = nu * (pair[0][s] - pair[1][s]);
            }
        }
        for (i, (start, end)) in initial.iter().zip(next).enumerate() {
            for (s, value) in end.iter_mut().enumerate() {
                *value = start[s] + (faces[i][s] - faces[i + 1][s]);
            }
            self.domain(*end)?;
        }
        Ok(())
    }

    fn domain(self, mol: Pair) -> Result<(), Error> {
        if mol
            .into_iter()
            .any(|v| !(0.0..=1.).contains(&(v * self.cells as f64)))
        {
            return Err(Error::Concentration);
        }
        Ok(())
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct Frame {
    pub step: u32,
    pub elapsed_s: f64,
    /// Cell-major concentrations of P and Q.
    pub concentration_mol_m3: Vec<Pair>,
    /// Integrated face transfers, including both ports, positive to the right.
    pub through_faces_mol: Vec<Pair>,
    /// Positive means P became Q.
    pub extent_mol: Vec<f64>,
    pub species_mol: Pair,
    pub solute_mass_g: f64,
}

#[derive(Debug, Clone, Serialize)]
pub struct Run {
    pub plan: Plan,
    pub frames: Vec<Frame>,
    pub steps: u32,
    pub face_evaluations: u64,
    pub pair_evaluations: u64,
    pub peak_local_balance_mol: f64,
    pub peak_species_balance_mol: f64,
}

fn totals(amounts: &[Pair]) -> Pair {
    amounts
        .iter()
        .fold([0.; 2], |[a, b], [p, q]| [a + p, b + q])
}

struct Column {
    initial: Vec<Pair>,
    stock: Vec<Pair>,
    through: Vec<Pair>,
    extent: Vec<f64>,
}

impl Column {
    fn sample(&self, plan: Plan, step: u32) -> Frame {
        let species_mol = totals(&self.stock);
        Frame {
            step,
            elapsed_s: f64::from(step) / f64::from(plan.steps_per_s),
            concentration_mol_m3: self
                .stock
                .iter()
                .map(|row| row.map(|v| v * plan.cells as f64))
                .collect(),
            through_faces_mol: self.through.clone(),
            extent_mol: self.extent.clone(),
            species_mol,
            solute_mass_g: 10. * (species_mol[0] + species_mol[1]),
        }
    }

    fn balances(&self, run: &mut Run) -> Result<(), Error> {
        let error = |start: Pair, end: Pair, left: Pair, right: Pair, extent: f64| {
            let mut peak = 0f64;
            for (s, converted) in [-extent, extent].into_iter().enumerate() {
                let residual = (end[s] - start[s]) - (left[s] - right[s] + converted);
                if !residual.is_finite() || residual.abs() > LOCAL_LIMIT_MOL {
                    return Err(Error::Balance);
                }
                peak = peak.max(residual.abs());
            }
            Ok(peak)
        };
        for i in 0..run.plan.cells {
            let local = error(
                self.initial[i],
                self.stock[i],
                self.through[i],
                self.through[i + 1],
                self.extent[i],
            )?;
            run.peak_local_balance_mol = run.peak_local_balance_mol.max(local);
        }
        let global = error(
            totals(&self.initial),
            totals(&self.stock),
            self.through[0],
            self.through[run.plan.cells],
            self.extent.iter().sum(),
        )?;
        run.peak_species_balance_mol = run.peak_species_balance_mol.max(global);
        Ok(())
    }
}

impl Plan {
    /// Each run starts from its assigned preparation. A failed stage or
    /// balance check returns an error without publishing partial frames.
    pub fn run(self) -> Result<Run, Error> {
        let n = self.cells;
        let hz = self.steps_per_s;
        let dt = 1. / f64::from(hz);
        let mut run = Run {
            plan: self,
            frames: Vec::with_capacity(7),
            steps: 0,
            face_evaluations: 0,
            pair_evaluations: 0,
            peak_local_balance_mol: 0.,
            peak_species_balance_mol: 0.,
        };
        let initial = self.initial();
        for row in &initial {
            self.domain(*row)?;
        }
        let mut column = Column {
            stock: initial.clone(),
            initial,
            through: vec![[0.; 2]; n + 1],
            extent: vec![0.; n],
        };
        run.frames.push(column.sample(self, 0));
        let mut predictor = vec![[0.; 2]; n];
        let mut twice = vec![[0.; 2]; n];
        let mut first = vec![[0.; 2]; n + 1];
        let mut second = vec![[0.; 2]; n + 1];
        for step in 1..=2 * hz {
            self.euler(&column.stock, &mut predictor, &mut first)?;
            self.euler(&predictor, &mut twice, &mut second)?;
            run.face_evaluations += 2 * (n + 1) as u64;
            for (j, ledger) in column.through.iter_mut().enumerate() {
                for (s, value) in ledger.iter_mut().enumerate() {
                    *value += 0.5 * (first[j][s] + second[j][s]);
                }
            }
            for (i, (cell, advanced)) in column.stock.iter_mut().zip(&twice).enumerate() {
                let mixed = [0.5 * (cell[0] + advanced[0]), 0.5 * (cell[1] + advanced[1])];
                self.domain(mixed)?;
                *cell = if self.forward_per_s > 0. {
                    let result = harmony_core::exchange(
                        mixed[0],
                        mixed[1],
                        self.forward_per_s,
                        self.reverse_per_s,
                        dt,
                    )
                    .ok_or(Error::Arithmetic)?;
                    column.extent[i] += result[1] - mixed[1];
                    run.pair_evaluations += 1;
                    result
                } else {
                    mixed
                };
                self.domain(*cell)?;
            }
            run.steps = step;
            column.balances(&mut run)?;
            if [1, hz / 10, hz / 4, hz / 2, hz, 2 * hz].contains(&step) {
                run.frames.push(column.sample(self, step));
            }
        }
        Ok(run)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn reversed_or_repeated_boundary_transfer_breaks_balance() {
        let plan = Plan::new(Profile::Boundary, 4, 20).unwrap();
        let initial = plan.initial();
        let mut log = plan.run().unwrap();
        let mut column = Column {
            stock: initial.clone(),
            initial,
            through: vec![[0.; 2]; 5],
            extent: vec![0.; 4],
        };
        column.stock[0][0] += 0.002;
        for false_receipt in [0., -0.002, 0.004] {
            column.through[0][0] = false_receipt;
            assert_eq!(column.balances(&mut log), Err(Error::Balance));
        }
        column.through[0][0] = 0.002;
        column.balances(&mut log).unwrap();
        column.through[2][1] = 0.0001;
        assert_eq!(column.balances(&mut log), Err(Error::Balance));
    }
    #[test]
    fn a_negative_stage_has_no_clipping_path() {
        let plan = Plan::new(Profile::Impulse, 4, 20).unwrap();
        for c in [-1e-300, 0.25f64.next_up(), f64::NAN, f64::INFINITY] {
            assert_eq!(plan.domain([0., c]), Err(Error::Concentration));
        }
        let mut drain = plan;
        drain.boundary_flux_mol_m2_s[1][0] = 0.001;
        assert!(matches!(drain.run(), Err(Error::Concentration)));
    }
}
