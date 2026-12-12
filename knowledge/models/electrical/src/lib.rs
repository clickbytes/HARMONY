//! Ideal steady series circuit. Solve the unknown junction before checking an observation.
#![forbid(unsafe_code)]

pub const MODEL: &str = "series_resistors/1";
pub const ABSOLUTE: f64 = 2e-12;
pub const RELATIVE: f64 = 2e-12;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Solution {
    pub current_a: f64,
    pub junction_v: f64,
    pub drops_v: [f64; 2],
    pub resistor_absorption_w: [f64; 2],
    pub source_absorption_w: f64,
}

#[derive(Clone, Copy, Debug)]
pub struct Series {
    source_v: f64,
    ohm: [f64; 2],
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Residuals {
    pub current_a: f64,
    pub loop_v: f64,
    pub absorbed_w: f64,
}

fn agree(found: f64, reference: f64) -> bool {
    found.is_finite()
        && reference.is_finite()
        && (found - reference).abs() <= ABSOLUTE + RELATIVE * reference.abs()
}

impl Series {
    pub fn from_scaled(source_mv: i32, resistance_ohm: [u32; 2]) -> Result<Self, &'static str> {
        if source_mv.unsigned_abs() > 24000
            || !resistance_ohm.iter().all(|r| (1..=10000).contains(r))
        {
            return Err("unsupported DC circuit");
        }
        Ok(Self {
            source_v: f64::from(source_mv) / 1000.,
            ohm: resistance_ohm.map(f64::from),
        })
    }
    pub fn initialize(&self) -> Result<Solution, &'static str> {
        // g1*(V-U) = g2*U. Compute both divider fractions to avoid subtracting
        // close voltages when the upper resistance is much smaller than the lower.
        let [g1, g2] = self.ohm.map(f64::recip);
        let junction_v = self.source_v * (g1 / (g1 + g2));
        let drops_v = [self.source_v * (g2 / (g1 + g2)), junction_v];
        let current_a = g2 * junction_v;
        let result = Solution {
            current_a,
            junction_v,
            drops_v,
            resistor_absorption_w: drops_v.map(|v| v * current_a),
            source_absorption_w: -self.source_v * current_a,
        };
        self.check(result)?;
        Ok(result)
    }

    /// Passive sign convention. A negative source voltage reverses the signed
    /// current and both drops, while positive resistors still dissipate power.
    pub fn check(&self, state: Solution) -> Result<Residuals, &'static str> {
        let Solution {
            current_a: i,
            junction_v,
            drops_v: [d1, d2],
            resistor_absorption_w: [p1, p2],
            source_absorption_w: ps,
        } = state;
        let [r1, r2] = self.ohm;
        // Anchor each observable to the specified source. Local checks alone
        // allow a submitted error to become the next comparison's reference.
        let reference = self.source_v / (r1 + r2);
        if !agree(i, reference) || !agree(d1 / r1, i) || !agree(d2 / r2, i) {
            return Err("inconsistent current");
        }
        if !agree(d1, r1 * reference)
            || !agree(d2, r2 * reference)
            || !agree(junction_v, r2 * reference)
            || !agree(d1, r1 * i)
            || !agree(d2, r2 * i)
            || !agree(junction_v, d2)
            || !agree(d1 + d2, self.source_v)
        {
            return Err("inconsistent potential or signed drop");
        }
        if p1 < 0.
            || p2 < 0.
            || ps > 0.
            || !agree(p1, r1 * reference * reference)
            || !agree(p2, r2 * reference * reference)
            || !agree(ps, -self.source_v * reference)
            || !agree(p1, r1 * i * i)
            || !agree(p2, r2 * i * i)
            || !agree(ps, -self.source_v * i)
            || !agree(p1 + p2, -ps)
        {
            return Err("inconsistent signed power");
        }
        let residual = Residuals {
            current_a: d1 / r1 - d2 / r2,
            loop_v: d1 + d2 - self.source_v,
            absorbed_w: p1 + p2 + ps,
        };
        if !agree(residual.current_a, 0.)
            || !agree(residual.loop_v, 0.)
            || !agree(residual.absorbed_w, 0.)
        {
            return Err("unbalanced circuit");
        }
        Ok(residual)
    }
}
