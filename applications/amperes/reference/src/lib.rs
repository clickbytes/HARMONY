//! Closed, uniform-particle forward pilot. Only the six registered duties are public.
mod parameters;
use harmony_reference::temperature_k;
use parameters::{Cell, PARAMS_SHA};
use serde::Serialize;

#[derive(Debug, PartialEq)]
pub enum Error {
    Source,
    Duty,
    Step,
    Inventory,
    Thermal,
    UnavailablePower,
    Horizon,
}
#[derive(Clone, Copy)]
enum Drive {
    Current(f64),
    Power(f64),
}
#[derive(Clone, Copy)]
struct Duty {
    drive: Drive,
    limit_ah: f64,
    end_s: f64,
}

pub const CASES: [&str; 6] = ["rest", "service", "reserve", "slow", "fast", "power"];
const CUTOFF_V: f64 = 3.;
impl Duty {
    fn named(case: &str, nominal: f64) -> Result<Self, Error> {
        let drive = match case {
            "rest" => Drive::Current(0.),
            "slow" => Drive::Current(0.5),
            "fast" => Drive::Current(5.),
            "service" | "reserve" => Drive::Power(2.16),
            "power" => Drive::Power(10.),
            _ => return Err(Error::Duty),
        };
        Ok(Self {
            drive,
            limit_ah: if case == "reserve" { 2.5 } else { nominal },
            end_s: if case == "rest" { 600. } else { 40000. },
        })
    }
}

#[derive(Serialize, Debug)]
pub struct Run {
    pub model: String,
    pub parameters_sha256_lf: &'static str,
    pub case: String,
    pub step_s: u32,
    pub stop: &'static str,
    pub thermal_j_k: f64,
    pub samples: Vec<Sample>,
}
#[derive(Serialize, Debug)]
pub struct Sample {
    pub s: f64,
    pub v: f64,
    pub a: f64,
    pub k: f64,
    pub ah: f64,
    pub wh: f64,
    pub negative_mol: f64,
    pub positive_mol: f64,
    pub liquid_mol: f64,
    pub ocv_v: f64,
    pub negative_drop_v: f64,
    pub positive_drop_v: f64,
    pub heat_w: f64,
    pub cooling_w: f64,
    pub charge_c: f64,
    pub terminal_j: f64,
    pub reversible_j: f64,
    pub loss_j: f64,
    pub removed_j: f64,
    pub stored_j: f64,
}

// Charge, delivered work, reversible electrical work, loss, removed and stored heat.
type State = [f64; 6];
impl Sample {
    fn rate(&self) -> State {
        [
            self.a,
            self.v * self.a,
            self.ocv_v * self.a,
            self.heat_w,
            self.cooling_w,
            self.heat_w - self.cooling_w,
        ]
    }
    fn event(&self, duty: Duty) -> Option<&'static str> {
        if self.v <= CUTOFF_V {
            Some("voltage")
        } else if self.ah >= duty.limit_ah {
            Some("capacity")
        } else {
            None
        }
    }
}
impl Cell {
    fn observe(&self, duty: Duty, s: f64, y: State) -> Result<Sample, Error> {
        let [
            charge_c,
            terminal_j,
            reversible_j,
            loss_j,
            removed_j,
            stored_j,
        ] = y;
        if !y.iter().all(|x| x.is_finite()) || charge_c < 0. {
            return Err(Error::Inventory);
        }
        let k = temperature_k(stored_j, self.thermal_j_k, self.p.initial_k)
            .map_err(|_| Error::Thermal)?;
        let transfer = charge_c / self.f;
        let negative_mol = self.p.negative.initial_mol_m3 * self.vn - transfer;
        let positive_mol = self.p.positive.initial_mol_m3 * self.vp + transfer;
        let (un, an) = self
            .p
            .negative
            .interface(negative_mol / self.vn, k, self.vn, self)?;
        let (up, ap) = self
            .p
            .positive
            .interface(positive_mol / self.vp, k, self.vp, self)?;
        let ocv_v = up - un;
        let scale = 2. * self.r * k / self.f;
        let drops = |a: f64| {
            (
                scale * (a / (2. * an)).asinh(),
                scale * (a / (2. * ap)).asinh(),
            )
        };
        let a = match duty.drive {
            Drive::Current(a) => a,
            Drive::Power(w) => {
                let mut low = 0.;
                let mut high = 5.;
                let (dn, dp) = drops(high);
                // d(VI)/dI >= V(5 A) - 2*scale on this bracket.
                let floor = ocv_v - dn - dp;
                if floor <= 2. * scale || floor * high < w {
                    return Err(Error::UnavailablePower);
                }
                for _ in 0..55 {
                    let mid = (low + high) * 0.5;
                    let (u, v) = drops(mid);
                    if (ocv_v - u - v) * mid < w {
                        low = mid;
                    } else {
                        high = mid;
                    }
                }
                (low + high) * 0.5
            }
        };
        let (negative_drop_v, positive_drop_v) = drops(a);
        let v = ocv_v - negative_drop_v - positive_drop_v;
        if !(self.p.lower_v..=self.p.upper_v).contains(&v) {
            return Err(Error::Inventory);
        }
        let heat_w = a * (negative_drop_v + positive_drop_v);
        let cooling_w = self.p.h_w_m2_k * self.p.cooling_area_m2 * (k - self.p.bath_k);
        Ok(Sample {
            s,
            v,
            a,
            k,
            ah: charge_c / 3600.,
            wh: terminal_j / 3600.,
            negative_mol,
            positive_mol,
            liquid_mol: self.liquid_mol,
            ocv_v,
            negative_drop_v,
            positive_drop_v,
            heat_w,
            cooling_w,
            charge_c,
            terminal_j,
            reversible_j,
            loss_j,
            removed_j,
            stored_j,
        })
    }
    fn advance(&self, duty: Duty, s: f64, y: State, h: f64) -> Result<State, Error> {
        let add = |d: State, t: f64| std::array::from_fn(|i| y[i] + t * d[i]);
        let a = self.observe(duty, s, y)?.rate();
        let b = self.observe(duty, s + h / 2., add(a, h / 2.))?.rate();
        let c = self.observe(duty, s + h / 2., add(b, h / 2.))?.rate();
        let d = self.observe(duty, s + h, add(c, h))?.rate();
        Ok(std::array::from_fn(|i| {
            y[i] + (h / 6.) * (a[i] + 2. * (b[i] + c[i]) + d[i])
        }))
    }
}

/// Run one fixed experimental duty and report regular samples and the first cut.
pub fn run(case: &str, step_s: u32) -> Result<Run, Error> {
    if !matches!(step_s, 3 | 15 | 60) {
        return Err(Error::Step);
    }
    let cell = Cell::new()?;
    let duty = Duty::named(case, cell.p.nominal_ah)?;
    let mut y = [0.; 6];
    let mut s = 0.;
    let mut samples = vec![cell.observe(duty, s, y)?];
    let stop = loop {
        let h = f64::from(step_s).min(duty.end_s - s);
        let next = cell.advance(duty, s, y, h)?;
        let mut endpoint = cell.observe(duty, s + h, next)?;
        if endpoint.event(duty).is_some() {
            // All probes use the last accepted state. Trials never enter the ledgers.
            let (mut lo, mut hi) = (0., h);
            for _ in 0..50 {
                let mid = (lo + hi) * 0.5;
                let candidate = cell.observe(duty, s + mid, cell.advance(duty, s, y, mid)?)?;
                if candidate.event(duty).is_some() {
                    hi = mid;
                    endpoint = candidate;
                } else {
                    lo = mid;
                }
            }
            let reason = endpoint.event(duty).ok_or(Error::Horizon)?;
            samples.push(endpoint);
            break reason;
        }
        y = next;
        s += h;
        if s % 300. == 0. {
            samples.push(endpoint);
        }
        if s >= duty.end_s {
            if case != "rest" {
                return Err(Error::Horizon);
            }
            break "time";
        }
    };
    Ok(Run {
        model: cell.p.id,
        parameters_sha256_lf: PARAMS_SHA,
        case: case.to_owned(),
        step_s,
        stop,
        thermal_j_k: cell.thermal_j_k,
        samples,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn bounded_inputs() {
        assert_eq!(run("charge", 3).unwrap_err(), Error::Duty);
        assert_eq!(run("rest", 0).unwrap_err(), Error::Step);
        let cell = Cell::new().unwrap();
        let mut duty = Duty::named("service", 5.).unwrap();
        duty.drive = Drive::Power(100.);
        assert_eq!(
            cell.observe(duty, 0., [0.; 6]).unwrap_err(),
            Error::UnavailablePower
        );
        for charge in [-0.1, 1e6, f64::NAN] {
            let mut y = [0.; 6];
            y[0] = charge;
            assert_eq!(cell.observe(duty, 0., y).unwrap_err(), Error::Inventory);
        }
    }
    #[test]
    fn rest_is_stationary() {
        for row in run("rest", 60).unwrap().samples {
            assert_eq!(row.k, 298.15);
            assert_eq!(row.rate(), [0.; 6]);
        }
    }
    #[test]
    fn capacity_intervenes_before_voltage() {
        let reserve = run("reserve", 60).unwrap();
        assert_eq!(reserve.stop, "capacity");
        let last = reserve.samples.last().unwrap();
        assert!((last.ah - 2.5).abs() < 1e-10 && last.v > 3.);
    }
}
