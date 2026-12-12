//! Ideal spring in a laboratory frame. The integrator never uses the analytic trajectory.
#![forbid(unsafe_code)]

pub const MODEL: &str = "harmonic_spring/1";
pub const STEPS_PER_SECOND: [u32; 6] = [8, 16, 32, 64, 128, 256];

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct State {
    pub displacement_m: f64,
    pub velocity_m_per_s: f64,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Sample {
    pub step: u32,
    pub state: State,
    pub energy_j: f64,
    pub phase_advance_rad: Option<f64>,
}

#[derive(Debug)]
pub struct Trajectory {
    pub samples: Vec<Sample>,
    pub force_evaluations: u32,
    pub peak_relative_energy_error: Option<f64>,
    pub endpoint_energy_change_j: f64,
    pub peak_phase_error_rad: Option<f64>,
}

#[derive(Clone, Copy, Debug)]
pub struct Spring {
    mass_kg: f64,
    stiffness_n_per_m: f64,
    initial: State,
}

impl Spring {
    pub fn from_scaled(
        mass_g: u32,
        stiffness_n_per_m: u32,
        x_mm: i32,
        v_mm_per_s: i32,
    ) -> Result<Self, &'static str> {
        if !(1000..=5000).contains(&mass_g)
            || !(1..=16).contains(&stiffness_n_per_m)
            || x_mm.unsigned_abs() > 1000
            || v_mm_per_s.unsigned_abs() > 1000
        {
            return Err("unsupported spring parameters");
        }
        Ok(Self {
            mass_kg: f64::from(mass_g) / 1000.,
            stiffness_n_per_m: f64::from(stiffness_n_per_m),
            initial: State {
                displacement_m: f64::from(x_mm) / 1000.,
                velocity_m_per_s: f64::from(v_mm_per_s) / 1000.,
            },
        })
    }
    pub fn initial(&self) -> State {
        self.initial
    }
    pub fn omega_rad_per_s(&self) -> f64 {
        (self.stiffness_n_per_m / self.mass_kg).sqrt()
    }
    fn acceleration(&self, x: f64) -> f64 {
        -self.stiffness_n_per_m * x / self.mass_kg
    }

    pub fn energy_j(&self, state: State) -> Result<f64, &'static str> {
        let value = 0.5
            * (self.mass_kg * state.velocity_m_per_s.powi(2)
                + self.stiffness_n_per_m * state.displacement_m.powi(2));
        if !value.is_finite()
            || (value == 0. && (state.displacement_m != 0. || state.velocity_m_per_s != 0.))
        {
            return Err("unsupported energy");
        }
        Ok(value)
    }

    /// Check both update equations at full-step times, including their signs.
    pub fn check_step(&self, old: State, new: State, steps_per_s: u32) -> Result<(), &'static str> {
        if !STEPS_PER_SECOND.contains(&steps_per_s) {
            return Err("unsupported resolution");
        }
        self.energy_j(old)?;
        self.energy_j(new)?;
        let h = 1. / f64::from(steps_per_s);
        let x = old.displacement_m;
        let y = new.displacement_m;
        let w2 = self.stiffness_n_per_m / self.mass_kg;
        let dx = y - x - h * old.velocity_m_per_s + 0.5 * h * h * w2 * x;
        let dv = new.velocity_m_per_s - old.velocity_m_per_s + 0.5 * h * w2 * (x + y);
        if !dx.is_finite() || !dv.is_finite() || dx.abs() > 5e-13 || dv.abs() > 5e-13 {
            return Err("inconsistent spring transition");
        }
        Ok(())
    }

    pub fn solve(&self, duration_s: u32, steps_per_s: u32) -> Result<Trajectory, &'static str> {
        if !(1..=32).contains(&duration_s) || !STEPS_PER_SECOND.contains(&steps_per_s) {
            return Err("unsupported duration or step count");
        }
        let count = duration_s * steps_per_s;
        let h = 1. / f64::from(steps_per_s);
        let omega = self.omega_rad_per_s();
        if h * omega > 0.5 {
            return Err("step outside supported phase range");
        }
        let mut state = self.initial;
        let energy0 = self.energy_j(state)?;
        let moving = energy0 > 0.;
        let mut samples = Vec::with_capacity(count as usize + 1);
        let mut acceleration = self.acceleration(state.displacement_m);
        let mut angle = 0.;
        let mut peak_phase = 0.0_f64;
        let mut peak_energy = 0.0_f64;
        samples.push(Sample {
            step: 0,
            state,
            energy_j: energy0,
            phase_advance_rad: moving.then_some(0.),
        });
        for step in 1..=count {
            let old = state;
            // Velocity Verlet. The final acceleration of this step begins the next.
            let half = old.velocity_m_per_s + 0.5 * h * acceleration;
            state.displacement_m = old.displacement_m + h * half;
            acceleration = self.acceleration(state.displacement_m);
            state.velocity_m_per_s = half + 0.5 * h * acceleration;
            self.check_step(old, state, steps_per_s)?;
            let energy_j = self.energy_j(state)?;
            if moving {
                // The oriented increment is small and positive for this step range.
                // Sum local angles to keep full turns across the branch cut.
                let (x, y) = (old.displacement_m, -old.velocity_m_per_s / omega);
                let (u, v) = (state.displacement_m, -state.velocity_m_per_s / omega);
                let turn = (x * v - y * u).atan2(x * u + y * v);
                if !(0. < turn && turn < std::f64::consts::FRAC_PI_2) {
                    return Err("ambiguous phase");
                }
                angle += turn;
                peak_phase = peak_phase.max((angle - omega * h * f64::from(step)).abs());
                peak_energy = peak_energy.max(((energy_j - energy0) / energy0).abs());
            }
            samples.push(Sample {
                step,
                state,
                energy_j,
                phase_advance_rad: moving.then_some(angle),
            });
        }
        Ok(Trajectory {
            force_evaluations: count + 1,
            endpoint_energy_change_j: self.energy_j(state)? - energy0,
            peak_relative_energy_error: moving.then_some(peak_energy),
            peak_phase_error_rad: moving.then_some(peak_phase),
            samples,
        })
    }
}
