//! Direct planar Newtonian gravity in the bounded G09.03 barycentric frame.
#![forbid(unsafe_code)]
use serde::Serialize;
use std::f64::consts::TAU;

pub const STEPS: [u32; 5] = [512, 2048, 8192, 32768, 131072];
pub const LENGTH_M: f64 = 1e8;
pub const MU: f64 = 4e14;
pub const TIME_S: f64 = 50000.;
const LIGHT: f64 = 299792458.;
type V = [f64; 2];
type Field = [V; 3];

#[derive(Debug, PartialEq)]
pub enum Error {
    Case,
    Resolution,
    Weight,
    Nonfinite,
    Close,
    Fast,
    Field,
    Return,
}

fn add(a: V, b: V, s: f64) -> V {
    [a[0] + s * b[0], a[1] + s * b[1]]
}
fn dot(a: V, b: V) -> f64 {
    a[0] * b[0] + a[1] * b[1]
}
fn cross(a: V, b: V) -> f64 {
    a[0] * b[1] - a[1] * b[0]
}
fn maxnorm(a: V) -> f64 {
    a[0].abs().max(a[1].abs())
}

#[derive(Clone, Copy)]
struct System {
    n: usize,
    weight: [f64; 3],
    x: Field,
    v: Field,
}

fn barycenter(w: [f64; 3], x: Field) -> V {
    w.iter().zip(x).fold([0.; 2], |c, (a, b)| add(c, b, *a))
}

fn initial(case: u8) -> Result<System, Error> {
    let mut x = [[0.; 2]; 3];
    let mut v = x;
    let (n, weight) = match case {
        0..=5 => {
            let e = [0., 0.5, 0.75][usize::from(case % 3)];
            x[1] = [1. - e, 0.];
            v[1] = [0., f64::sqrt((1. + e) / (1. - e))];
            (
                2,
                if case < 3 {
                    [0.5, 0.5, 0.]
                } else {
                    [0.875, 0.125, 0.]
                },
            )
        }
        6 | 7 => {
            x[1] = [1., 0.];
            x[2] = [0.5, 3_f64.sqrt() / 2.];
            v = x.map(|[a, b]| [-b, a]);
            (
                3,
                if case == 6 {
                    [1. / 3.; 3]
                } else {
                    [0.5, 1. / 3., 1. / 6.]
                },
            )
        }
        _ => return Err(Error::Case),
    };
    for data in [&mut x, &mut v] {
        let c = barycenter(weight, *data);
        for p in &mut data[..n] {
            *p = add(*p, c, -1.);
        }
    }
    Ok(System { n, weight, x, v })
}

struct Forces {
    a: Field,
    potential: f64,
}

fn distance(r: V) -> Result<f64, Error> {
    let d = dot(r, r).sqrt();
    if !d.is_finite() {
        return Err(Error::Nonfinite);
    }
    if d <= 0.1 {
        return Err(Error::Close);
    }
    if MU / (LENGTH_M * d * LIGHT * LIGHT) >= 1e-8 {
        return Err(Error::Field);
    }
    Ok(d)
}

impl System {
    fn check(&self) -> Result<(), Error> {
        if self.weight[..self.n]
            .iter()
            .any(|w| !w.is_finite() || *w <= 0.)
            || (self.weight[..self.n].iter().sum::<f64>() - 1.).abs() > 1e-14
        {
            return Err(Error::Weight);
        }
        for velocity in &self.v[..self.n] {
            let speed = dot(*velocity, *velocity).sqrt();
            if !speed.is_finite() {
                return Err(Error::Nonfinite);
            }
            if speed * LENGTH_M / TIME_S >= 1e-4 * LIGHT {
                return Err(Error::Fast);
            }
        }
        Ok(())
    }

    fn forces(&self) -> Result<Forces, Error> {
        self.check()?;
        let mut a = [[0.; 2]; 3];
        let mut potential = 0.;
        for i in 0..self.n {
            for j in i + 1..self.n {
                let r = add(self.x[j], self.x[i], -1.);
                let inv = 1. / distance(r)?;
                let k = inv * inv * inv;
                a[i] = add(a[i], r, k * self.weight[j]);
                a[j] = add(a[j], r, -k * self.weight[i]);
                potential -= self.weight[i] * self.weight[j] * inv;
            }
        }
        Ok(Forces { a, potential })
    }
    fn kick(&mut self, a: Field, dt: f64) -> Result<(), Error> {
        for (v, f) in self.v[..self.n].iter_mut().zip(a) {
            *v = add(*v, f, dt);
        }
        self.check()
    }
    fn drift(&mut self, dt: f64) -> Result<(), Error> {
        for i in 0..self.n {
            for j in i + 1..self.n {
                let r = add(self.x[j], self.x[i], -1.);
                let dv = add(self.v[j], self.v[i], -1.);
                let speed2 = dot(dv, dv);
                let t = if speed2 == 0. {
                    0.
                } else {
                    (-dot(r, dv) / speed2).clamp(0., dt)
                };
                distance(add(r, dv, t))?;
            }
        }
        for (x, v) in self.x[..self.n].iter_mut().zip(self.v) {
            *x = add(*x, v, dt);
        }
        Ok(())
    }
    fn balance(&self, potential: f64) -> [f64; 2] {
        let mut e = potential;
        let mut l = 0.;
        for i in 0..self.n {
            e += 0.5 * self.weight[i] * dot(self.v[i], self.v[i]);
            l += self.weight[i] * cross(self.x[i], self.v[i]);
        }
        [e, l]
    }
    fn relative(&self) -> V {
        add(self.x[1], self.x[0], -1.)
    }
}

#[derive(Serialize, Debug)]
pub struct Frame {
    pub step: u32,
    pub x: Vec<V>,
    pub v: Vec<V>,
    pub acceleration: Vec<V>,
    pub potential: f64,
    pub energy: f64,
    pub angular: f64,
}

#[derive(Serialize, Debug)]
pub struct Orbit {
    pub case: u8,
    pub steps: u32,
    pub weight: Vec<f64>,
    pub frames: Vec<Frame>,
    pub period_s: f64,
    pub peak_energy: f64,
    pub peak_angular: f64,
    pub peak_momentum: f64,
    pub peak_center: f64,
    pub pairs: u64,
}

pub fn simulate(case: u8, steps: u32) -> Result<Orbit, Error> {
    let mut sys = initial(case)?;
    if !STEPS.contains(&steps) {
        return Err(Error::Resolution);
    }
    let h = TAU / f64::from(steps);
    let mut f = sys.forces()?;
    let [e0, l0] = sys.balance(f.potential);
    let n = sys.n;
    let mut orbit = Orbit {
        case,
        steps,
        weight: sys.weight[..n].to_vec(),
        frames: Vec::with_capacity(257),
        period_s: 0.,
        peak_energy: 0.,
        peak_angular: 0.,
        peak_momentum: 0.,
        peak_center: 0.,
        pairs: 0,
    };
    for step in 0..=2 * steps {
        if step != 0 {
            let old = sys.relative();
            sys.kick(f.a, h * 0.5)?;
            sys.drift(h)?;
            f = sys.forces()?;
            sys.kick(f.a, h * 0.5)?;
            let new = sys.relative();
            if orbit.period_s == 0.
                && step > steps / 2
                && old[1] < 0.
                && new[1] >= 0.
                && new[0] > 0.
            {
                let frac = -old[1] / (new[1] - old[1]);
                orbit.period_s = (f64::from(step - 1) + frac) * h * TIME_S;
            }
        }
        orbit.pairs += (n * (n - 1) / 2) as u64;
        let [energy, angular] = sys.balance(f.potential);
        orbit.peak_energy = orbit.peak_energy.max(((energy - e0) / e0).abs());
        orbit.peak_angular = orbit.peak_angular.max(((angular - l0) / l0).abs());
        orbit.peak_momentum = orbit
            .peak_momentum
            .max(maxnorm(barycenter(sys.weight, sys.v)));
        orbit.peak_center = orbit
            .peak_center
            .max(maxnorm(barycenter(sys.weight, sys.x)));
        if step % (steps / 128) == 0 {
            orbit.frames.push(Frame {
                step,
                x: sys.x[..n].to_vec(),
                v: sys.v[..n].to_vec(),
                acceleration: f.a[..n].to_vec(),
                potential: f.potential,
                energy,
                angular,
            });
        }
    }
    if orbit.period_s == 0. {
        return Err(Error::Return);
    }
    Ok(orbit)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn input_limits() {
        assert_eq!(simulate(8, 512).unwrap_err(), Error::Case);
        assert_eq!(simulate(2, 513).unwrap_err(), Error::Resolution);
        let mut s = initial(1).unwrap();
        s.weight[0] = 0.;
        assert!(matches!(s.forces(), Err(Error::Weight)));
        s = initial(1).unwrap();
        s.v[0][0] = 16.;
        assert!(matches!(s.forces(), Err(Error::Fast)));
        s.v[0][0] = f64::NAN;
        assert!(matches!(s.forces(), Err(Error::Nonfinite)));
    }
    #[test]
    fn refuse_singular_and_interior_encounters() {
        let mut s = initial(0).unwrap();
        for r in [0., 0.1, 0.05] {
            assert_eq!(distance([r, 0.]), Err(Error::Close));
        }
        assert_eq!(distance([f64::INFINITY, 0.]), Err(Error::Nonfinite));
        s.v[0] = [1., 0.];
        s.v[1] = [-1., 0.];
        assert_eq!(s.drift(1.), Err(Error::Close));
        assert_eq!(s.relative(), [1., 0.]);
        s.x[0] = s.x[1];
        assert!(matches!(s.forces(), Err(Error::Close)));
    }
    #[test]
    fn work_and_return() {
        for case in 0..8 {
            let p = simulate(case, 2048).unwrap();
            assert_eq!(p.frames.len(), 257);
            assert_eq!(p.pairs, 4097 * if case < 6 { 1 } else { 3 });
            assert!((p.period_s / (TAU * TIME_S) - 1.).abs() < 0.01);
        }
    }
}
