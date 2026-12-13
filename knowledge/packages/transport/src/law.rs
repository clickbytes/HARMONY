//! Domain-independent, two-channel passive exchange. All physical inputs use SI.
use crate::Error;
use serde::Serialize;

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Law {
    pub volumes_m3: [f64; 2],
    pub conductances_m3_s: [f64; 2],
    pub initial_mol_m3: [[f64; 2]; 2],
    pub charges: [i8; 2],
    pub rt_j_mol: f64,
    pub faraday_c_mol: f64,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Channel {
    pub amounts_mol: [f64; 2],
    pub concentrations_mol_m3: [f64; 2],
    pub rate_mol_s: f64,
    pub transfer_mol: f64,
    pub receipts_mol: [f64; 2],
    pub charge_c: f64,
    pub loss_j: f64,
}

#[derive(Clone, Copy, Debug, Serialize)]
pub struct Frame {
    pub elapsed_s: u32,
    pub channels: [Channel; 2],
    pub current_a: f64,
    pub charge_c: f64,
    pub loss_j: f64,
}

// At zero amount the continuous limit of n*ln(c/mean) is zero.
fn excess(n: [f64; 2], c: [f64; 2], mean: f64) -> f64 {
    let term = |i: usize| {
        if n[i] == 0. {
            0.
        } else {
            n[i] * (c[i] / mean).ln()
        }
    };
    term(0) + term(1)
}

impl Law {
    fn channel(self, i: usize, seconds: u32) -> Result<Channel, Error> {
        let [vl, vr] = self.volumes_m3;
        let g = self.conductances_m3_s[i];
        let c0 = self.initial_mol_m3[i];
        let n0 = [vl * c0[0], vr * c0[1]];
        let still = seconds == 0 || g == 0. || c0[0] == c0[1];
        // Interpret the two stocks as locations of one conserved substance.
        let (n, c) = if still {
            (n0, c0)
        } else {
            let evolved = harmony_core::exchange(n0[0], n0[1], g / vl, g / vr, f64::from(seconds))
                .ok_or(Error::Numerical)?;
            (evolved, [evolved[0] / vl, evolved[1] / vr])
        };
        let moved = n[1] - n0[1];
        let total = n0[0] + n0[1];
        let mean = total / (vl + vr);
        let loss = self.rt_j_mol * (excess(n0, c0, mean) - excess(n, c, mean));
        let rate = g * (c[0] - c[1]);
        let charge = f64::from(self.charges[i]) * self.faraday_c_mol * moved;
        if ![moved, loss, rate, charge].iter().all(|x| x.is_finite())
            || n.iter().chain(&c).any(|x| !x.is_finite() || *x < 0.)
            || loss < 0.
            || moved * (c0[0] - c0[1]) < 0.
            || (n[0] - n0[0] + moved).abs() > 32. * f64::EPSILON * total
        {
            return Err(Error::Numerical);
        }
        Ok(Channel {
            amounts_mol: n,
            concentrations_mol_m3: c,
            rate_mol_s: rate,
            transfer_mol: moved,
            receipts_mol: [-moved, moved],
            charge_c: charge,
            loss_j: loss,
        })
    }

    pub(super) fn sample(self, elapsed_s: u32) -> Result<Frame, Error> {
        let channels = [self.channel(0, elapsed_s)?, self.channel(1, elapsed_s)?];
        let current_a = self.faraday_c_mol
            * (f64::from(self.charges[0]) * channels[0].rate_mol_s
                + f64::from(self.charges[1]) * channels[1].rate_mol_s);
        let charge_c = channels[0].charge_c + channels[1].charge_c;
        if current_a != 0. || charge_c != 0. {
            return Err(Error::Charge);
        }
        Ok(Frame {
            elapsed_s,
            channels,
            current_a,
            charge_c,
            loss_j: channels[0].loss_j + channels[1].loss_j,
        })
    }
}
