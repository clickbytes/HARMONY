//! Fixed M50 policy search. The forecast reads only the development archive.
//! Availability and ranking remain separate from any physical qualification.
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::cmp::Reverse;
use std::collections::BTreeMap;

type Result<T> = std::result::Result<T, &'static str>;
type Key = (u32, u32);

fn require(condition: bool, message: &'static str) -> Result<()> {
    if condition { Ok(()) } else { Err(message) }
}
fn parse<T: serde::de::DeserializeOwned>(data: &str, pin: &str) -> Result<T> {
    let s = data.replace("\r\n", "\n");
    require(
        format!("{:x}", Sha256::digest(s.as_bytes())) == pin,
        "source mismatch",
    )?;
    serde_json::from_str(&s).map_err(|_| "invalid data")
}

#[derive(Deserialize)]
struct Spec {
    id: String,
    diameter_um: u32,
    height_um: u32,
    mass_ranges_mg: [[u32; 2]; 2],
    development_mw: [u32; 5],
    holdout_mw: [u32; 4],
    cutoff_mv: [u32; 3],
    models: [String; 2],
    meshes: [u32; 2],
    min_wh_l: u32,
    min_wh_kg: u32,
    max_sampled_mk: u32,
    baseline: [u32; 2],
    qualification_unknown: Vec<String>,
}

impl Spec {
    fn new() -> Result<Self> {
        parse(
            include_str!("../envelope.json"),
            "94fd49adf103bb892dfd714b4c103770e8453f67e1555399a08a522000aac16c",
        )
    }
    fn volume_l(&self) -> f64 {
        std::f64::consts::PI * f64::from(self.diameter_um).powi(2) * f64::from(self.height_um)
            / 4e15
    }
    fn powers(&self, held: bool) -> &[u32] {
        if held {
            &self.holdout_mw
        } else {
            &self.development_mw
        }
    }
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Batch {
    partition: String,
    study: String,
    runs: Vec<Run>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Run {
    mw: u32,
    mv: u32,
    family: String,
    cells: u32,
    event: String,
    samples: Vec<[f64; 6]>,
}

#[derive(Clone, Copy)]
struct Point {
    wh: f64,
    peak_k: f64,
    ah: f64,
}
impl Run {
    fn check(&self) -> Result<Point> {
        let p = f64::from(self.mw) / 1000.;
        let vmin = f64::from(self.mv) / 1000.;
        require((2..=135).contains(&self.samples.len()), "bad length")?;
        let mut peak_k = 0f64;
        let (mut last, mut charge, mut energy) = (-1., 0., 0.);
        for (i, &sample) in self.samples.iter().enumerate() {
            let [s, v, a, t, ah, wh] = sample;
            require(sample.iter().all(|x| x.is_finite()), "nonfinite")?;
            require(
                s > last && s <= 40000. && t > 0. && t < 1000. && a > 0.,
                "invalid state",
            )?;
            require(
                (vmin - 1e-6..=4.2 + 1e-6).contains(&v) && (0.0..=5.0 + 1e-6).contains(&ah),
                "invalid range",
            )?;
            require(
                ah >= charge - 1e-8 && wh >= 0. && wh >= energy - 1e-8,
                "decreasing",
            )?;
            require(
                (v * a - p).abs() <= 1e-5 && (wh - p * s / 3600.).abs() <= 1e-5,
                "power discrepancy",
            )?;
            if i == 0 {
                require(
                    ah.abs() < 1e-8 && (t - 298.15).abs() < 1e-6,
                    "initial state",
                )?;
            }
            if i + 1 == self.samples.len() {
                let at_cut = match self.event.as_str() {
                    "event: Minimum voltage [V]" => (v - vmin).abs() <= 1e-6,
                    "event: service capacity" => (ah - 5.).abs() <= 1e-6 && v >= vmin,
                    _ => false,
                };
                require(at_cut && s - last <= 300., "invalid stop")?;
            } else {
                require(s == 300. * i as f64 && v > vmin && ah < 5., "invalid grid")?;
            }
            peak_k = peak_k.max(t);
            (last, charge, energy) = (s, ah, wh);
        }
        Ok(Point {
            wh: energy,
            peak_k,
            ah: charge,
        })
    }
}

// Quantization is outward relative to the stored binary64 values.
#[derive(Clone, Copy, Serialize, PartialEq, Eq, Debug)]
struct Bounds {
    low_uwh: u32,
    high_uwh: u32,
    hot_mk: u32,
    used_uah: u32,
}

// The physical checks above bound each input below 1000 and the largest
// scale is 10^6. Integer mantissa products fit in u128 without rounding.
fn scaled(x: f64, scale: u32, up: bool) -> u32 {
    debug_assert!((0.0..1000.).contains(&x));
    if x == 0. {
        return 0;
    }
    let exp = (x.to_bits() >> 52) as u32;
    let shift = 1075 - exp;
    if shift >= 128 {
        return u32::from(up);
    }
    let mantissa = (x.to_bits() & ((1u64 << 52) - 1)) | (1u64 << 52);
    let num = u128::from(mantissa) * u128::from(scale);
    let d = 1u128 << shift;
    (if up { num.div_ceil(d) } else { num / d }) as u32
}
impl Bounds {
    fn from_point(p: Point) -> Self {
        Self {
            low_uwh: scaled(p.wh, 1000000, false),
            high_uwh: scaled(p.wh, 1000000, true),
            hot_mk: scaled(p.peak_k, 1000, true),
            used_uah: scaled(p.ah, 1000000, true),
        }
    }
    fn span(self, rhs: Self) -> Self {
        Self {
            low_uwh: self.low_uwh.min(rhs.low_uwh),
            high_uwh: self.high_uwh.max(rhs.high_uwh),
            hot_mk: self.hot_mk.max(rhs.hot_mk),
            used_uah: self.used_uah.max(rhs.used_uah),
        }
    }
    fn interpolate(self, rhs: Self, dist: u32, width: u32) -> Self {
        let blend = |a: u32, b: u32, upper: bool| {
            let n = u64::from(a) * u64::from(width - dist) + u64::from(b) * u64::from(dist);
            let d = u64::from(width);
            (if upper { n.div_ceil(d) } else { n / d }) as u32
        };
        Self {
            low_uwh: blend(self.low_uwh, rhs.low_uwh, false),
            high_uwh: blend(self.high_uwh, rhs.high_uwh, true),
            hot_mk: blend(self.hot_mk, rhs.hot_mk, true),
            used_uah: blend(self.used_uah, rhs.used_uah, true),
        }
    }
}

type Table = BTreeMap<Key, Bounds>;

fn tables(spec: &Spec, held: bool, batch: Batch) -> Result<[Table; 3]> {
    let part = if held { "holdout" } else { "development" };
    require(
        batch.partition == part && batch.study == spec.id,
        "wrong assignment",
    )?;
    let mut runs = BTreeMap::new();
    for r in &batch.runs {
        require(
            runs.insert((r.mw, r.mv, &r.family, r.cells), r).is_none(),
            "duplicate",
        )?;
    }
    let mut all = [Table::new(), Table::new(), Table::new()];
    for &w in spec.powers(held) {
        for v in spec.cutoff_mv {
            for (j, family) in spec.models.iter().enumerate() {
                let [a, b] = spec.meshes.map(|n| runs.remove(&(w, v, family, n)));
                let a = a.ok_or("missing coarse run")?;
                let b = b.ok_or("missing fine run")?;
                let (coarse, fine) = (a.check()?, b.check()?);
                require(
                    a.event == b.event
                        && (coarse.wh - fine.wh).abs() <= 0.001 * fine.wh
                        && (coarse.peak_k - fine.peak_k).abs() <= 0.02,
                    "mesh discrepancy",
                )?;
                all[j].insert(
                    (w, v),
                    Bounds::from_point(coarse).span(Bounds::from_point(fine)),
                );
            }
            let bound = all[0][&(w, v)].span(all[1][&(w, v)]);
            all[2].insert((w, v), bound);
        }
    }
    require(runs.is_empty(), "unsupported policy or model")?;
    Ok(all)
}

fn predict(spec: &Spec, dev: &Table, linear: bool) -> Table {
    let mut output = Table::new();
    for &w in &spec.holdout_mw {
        let k = spec.development_mw.partition_point(|p| *p < w);
        let (lo, hi) = (spec.development_mw[k - 1], spec.development_mw[k]);
        for v in spec.cutoff_mv {
            let (left, right) = (dev[&(lo, v)], dev[&(hi, v)]);
            let bound = if linear {
                left.interpolate(right, w - lo, hi - lo)
            } else if w - lo <= hi - w {
                left
            } else {
                right
            };
            output.insert((w, v), bound);
        }
    }
    output
}

#[derive(Serialize)]
struct Policy {
    mw: u32,
    mv: u32,
    bounds: Bounds,
    lower_wh_l: f64,
    per_range_wh_kg: [[f64; 2]; 2],
    wh_kg: [f64; 2],
    computational_pass: bool,
    pareto: bool,
}
impl Policy {
    fn new((mw, mv): Key, bounds: Bounds, s: &Spec) -> Self {
        let lower_wh_l = f64::from(bounds.low_uwh) / 1e6 / s.volume_l();
        let per_range_wh_kg = s.mass_ranges_mg.map(|[lo, hi]| {
            [
                f64::from(bounds.low_uwh) / f64::from(hi),
                f64::from(bounds.high_uwh) / f64::from(lo),
            ]
        });
        let [a, b] = per_range_wh_kg;
        let wh_kg = [a[0].min(b[0]), a[1].max(b[1])];
        let computational_pass = lower_wh_l >= f64::from(s.min_wh_l)
            && wh_kg[0] >= f64::from(s.min_wh_kg)
            && bounds.hot_mk <= s.max_sampled_mk;
        Self {
            mw,
            mv,
            bounds,
            lower_wh_l,
            per_range_wh_kg,
            wh_kg,
            computational_pass,
            pareto: false,
        }
    }
    fn dominates(&self, b: &Self) -> bool {
        let a = self.bounds;
        self.computational_pass
            && self.mw >= b.mw
            && a.low_uwh >= b.bounds.low_uwh
            && a.used_uah <= b.bounds.used_uah
            && (self.mw > b.mw || a.low_uwh > b.bounds.low_uwh || a.used_uah < b.bounds.used_uah)
    }
}
#[derive(Serialize)]
struct Ranking {
    choice: Option<Key>,
    rows: Vec<Policy>,
}
fn rank(s: &Spec, table: &Table) -> Ranking {
    let mut rows: Vec<_> = table
        .iter()
        .map(|(&key, &b)| Policy::new(key, b, s))
        .collect();
    for i in 0..rows.len() {
        rows[i].pareto = rows[i].computational_pass && !rows.iter().any(|a| a.dominates(&rows[i]));
    }
    let choice = rows
        .iter()
        .filter(|x| x.computational_pass)
        .max_by_key(|x| {
            (
                x.mw,
                x.bounds.low_uwh,
                Reverse(x.bounds.used_uah),
                Reverse(x.mv),
            )
        })
        .map(|x| (x.mw, x.mv));
    Ranking { choice, rows }
}

#[derive(Serialize)]
pub struct Study {
    id: String,
    partition: &'static str,
    volume_l: f64,
    baseline: [u32; 2],
    spm: Ranking,
    spme: Ranking,
    combined: Ranking,
    device_qualified: bool,
    missing: Vec<String>,
}

fn evaluate(held: bool, data: &str, hash: &str) -> Result<(Study, Table)> {
    let s = Spec::new()?;
    let [a, b, t] = tables(&s, held, parse(data, hash)?)?;
    let study = Study {
        id: s.id.clone(),
        partition: if held { "holdout" } else { "development" },
        volume_l: s.volume_l(),
        baseline: s.baseline,
        spm: rank(&s, &a),
        spme: rank(&s, &b),
        combined: rank(&s, &t),
        device_qualified: false,
        missing: s.qualification_unknown,
    };
    Ok((study, t))
}

#[derive(Serialize)]
pub struct Forecast {
    development: Study,
    linear: Ranking,
    nearest: Ranking,
}

const DEV: &str = include_str!("../../../../research/evidence/G07.02/development.json");
const PIN: &str = "6b7e5a03499c8958da2592e1f9e30ae9605011d6a9810b6a90c40724fe2fc7eb";
pub fn forecast() -> Result<Forecast> {
    let s = Spec::new()?;
    let (development, t) = evaluate(false, DEV, PIN)?;
    Ok(Forecast {
        development,
        linear: rank(&s, &predict(&s, &t, true)),
        nearest: rank(&s, &predict(&s, &t, false)),
    })
}

/// Evaluate a caller-pinned held-out batch. The fixed scoring binary supplies its reviewed digest.
pub fn holdout(data: &str, hash: &str) -> Result<Study> {
    Ok(evaluate(true, data, hash)?.0)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn refuses_contamination() {
        let s = Spec::new().unwrap();
        for change in 0..7 {
            let mut r: Batch = parse(DEV, PIN).unwrap();
            match change {
                0 => {
                    r.runs.pop();
                }
                1 => {
                    r.runs[1].cells = r.runs[0].cells;
                }
                2 => r.runs[0].family = "unknown".to_owned(),
                3 => r.runs[0].mw = 3000,
                4 => r.runs[0].samples[1][5] += 0.01,
                5 => r.runs[0].samples[1][3] = 340.,
                _ => r.runs[0].event = "final time".to_owned(),
            }
            assert!(tables(&s, false, r).is_err());
        }
        assert!(holdout(DEV, PIN).is_err());
        assert!(parse::<Batch>("{}", PIN).is_err());
    }
    #[test]
    fn rounding_and_ties() {
        assert_eq!(scaled(0.1, 10, true), 2);
        assert_eq!(scaled(0.1, 10, false), 1);
        let a = Bounds {
            low_uwh: 1,
            high_uwh: 2,
            hot_mk: 4,
            used_uah: 7,
        };
        let b = Bounds {
            low_uwh: 2,
            high_uwh: 3,
            hot_mk: 3,
            used_uah: 6,
        };
        let mixed = a.interpolate(b, 1, 2);
        assert_eq!(
            (mixed.low_uwh, mixed.high_uwh, mixed.hot_mk, mixed.used_uah),
            (1, 3, 4, 7)
        );
        let s = Spec::new().unwrap();
        let empty = rank(&s, &Table::new());
        assert_eq!(empty.choice, None);
        let c = Bounds {
            low_uwh: 18000000,
            high_uwh: 18100000,
            hot_mk: 303150,
            used_uah: 4900000,
        };
        let mut table = Table::from([((3000, 3000), c), ((3000, 3200), c)]);
        let ties = rank(&s, &table);
        assert!(ties.rows.iter().all(|r| r.pareto));
        assert_eq!(ties.choice, Some((3000, 3000)));
        table.insert(
            (4000, 3000),
            Bounds {
                hot_mk: 303151,
                ..c
            },
        );
        let d = rank(&s, &table);
        assert_eq!(d.choice, ties.choice);
        assert!(!d.rows[2].computational_pass);
    }
    #[test]
    fn always_unqualified() {
        let f = forecast().unwrap();
        assert_eq!(f.linear.rows.len(), 12);
        assert_eq!(f.nearest.rows.len(), 12);
        assert_eq!(f.development.combined.rows.len(), 15);
        assert!(!f.development.device_qualified);
        assert_eq!(f.development.missing.len(), 6);
    }
}
