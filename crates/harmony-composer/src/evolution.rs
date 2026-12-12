use super::*;

/// One signed transfer creates exactly two postings on the same ledger line.
fn line(flux: Flux, amount: f64) -> Posting {
    Posting {
        flux,
        changes: [-amount, amount],
    }
}

struct Transfers {
    lines: Vec<Posting>,
    net: f64,
}

impl Plan {
    fn integrate(&self) -> Result<Transfers, Error> {
        let t = self.ports[0].interval.duration_s;
        let exchange = self.exchange.map(|law| law.contribution(self.initial));
        let meter = self.meter.map(|law| law.contribution(self.initial));
        let p = meter.map_or(0., |m| m.initial_rate);
        let prescribed = p * t;
        let mut lines = Vec::with_capacity(2);
        // dx/dt = j0 + p - s*x. Both kernels see the original state.
        // The meter acts throughout the interval, not as an impulse at its end.
        let mut expected = prescribed;
        let mut margin = 0.;
        if let Some(law) = exchange {
            let s = law.feedback_per_s;
            let effective_s = if s == 0. { t } else { -(-s * t).exp_m1() / s };
            let initial_net = law.initial_rate + p;
            if t > 0. && law.initial_roundoff > 0. && initial_net.abs() <= 8. * law.initial_roundoff
            {
                return Err(Error::Precision);
            }
            expected = initial_net * effective_s;
            if s > 0. {
                // Refuse ambiguous depletion instead of rounding an overdraft to zero.
                margin = 8. * law.initial_roundoff * effective_s
                    + 32. * f64::EPSILON * (expected.abs() + prescribed.abs());
            }
            let amount = if expected == 0. {
                -prescribed
            } else {
                law.initial_rate.mul_add(effective_s, p * (effective_s - t))
            };
            lines.push(line(Flux::Exchange, amount));
        }
        if meter.is_some() {
            lines.push(line(Flux::Meter, prescribed));
        }
        let net = lines.iter().map(|line| line.changes[1]).sum::<f64>();
        if !net.is_finite()
            || (expected - net).abs() > BALANCE_LIMIT
            || (expected != 0. && net == 0.)
            || expected * net < 0.
        {
            return Err(Error::Precision);
        }
        let [a, b] = self.initial.stocks;
        if net != 0. {
            let remaining = if net > 0. { a - net } else { b + net };
            if margin == 0. {
                // Pure constant flow: compare with the exact product using just one rounding.
                let donor = if net > 0. { a } else { b };
                let exact_remainder = (-p.abs()).mul_add(t, donor);
                if exact_remainder < 0. {
                    return Err(Error::Exhausted);
                }
                if remaining == 0. && exact_remainder > 0. {
                    return Err(Error::Precision);
                }
            } else if remaining.abs() <= margin + (expected - net).abs() {
                return Err(Error::Precision);
            }
        }
        Ok(Transfers { lines, net })
    }

    fn audit(&self, obs: &Observation, expected: &Transfers) -> Result<(), Error> {
        let [a, b] = self.initial.stocks;
        let target = [a - expected.net, b + expected.net];
        if target.iter().any(|&v| v < 0.) {
            return Err(Error::Exhausted);
        }
        if expected.net != 0. && (target[0] == a || target[1] == b) {
            return Err(Error::Precision);
        }
        if obs.interval != self.ports[0].interval
            || obs.before != self.initial
            || obs.after.unit != self.initial.unit
            || obs.postings != expected.lines
            || obs.after.stocks != target
            || obs
                .postings
                .iter()
                .any(|line| line.changes[0] != -line.changes[1])
            || obs.residual != obs.after.total() - self.initial.total()
            || obs.residual.abs() > BALANCE_LIMIT
        {
            return Err(Error::Ledger);
        }
        Ok(())
    }
}

impl Evolution for Plan {
    fn evolve(&self) -> Result<Observation, Error> {
        let transfers = self.integrate()?;
        let mut after = self.initial;
        for (i, stock) in after.stocks.iter_mut().enumerate() {
            *stock += transfers.lines.iter().map(|p| p.changes[i]).sum::<f64>();
        }
        let obs = Observation {
            interval: self.ports[0].interval,
            before: self.initial,
            after,
            postings: transfers.lines.clone(),
            residual: after.total() - self.initial.total(),
        };
        self.audit(&obs, &transfers)?;
        Ok(obs)
    }
}

impl Invariant for Plan {
    fn check(&self, obs: &Observation) -> Result<(), Error> {
        self.audit(obs, &self.integrate()?)
    }
}
