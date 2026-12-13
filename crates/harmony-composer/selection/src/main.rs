#![forbid(unsafe_code)]
use harmony_selection::{
    Answer, Choice, Eligibility, Error, Gate, METHODS, Method, Prices, Query, Rates, Selector,
    Target, Tolerance,
};
use serde::Serialize;
use std::hint::black_box;
use std::time::Instant;

fn requests(indices: impl Iterator<Item = u32>) -> Vec<Query> {
    let mut cases = Vec::new();
    for i in indices {
        for rates in [Rates::Equal, Rates::Unequal] {
            for target in [Target::Total, Target::RemainingA] {
                cases.push(
                    Query::new(rates, target, Tolerance::Tight, Some([15625 * i, 0])).unwrap(),
                );
            }
        }
    }
    cases
}

fn reference(q: Query) -> f64 {
    if q.target() == Target::Total {
        return 1.;
    }
    let p = f64::from(q.exact_ppm().unwrap()) / 1e6;
    let rate = if q.rates() == Rates::Equal { 1_f64 } else { 3. };
    p * (-1_f64).exp() + (1. - p) * (-rate).exp()
}

fn check(q: Query, x: Answer) -> Result<f64, Error> {
    if (x.amount_mol - reference(q)).abs() > 1e-12 || x.max_balance_mol > 1e-12 {
        return Err(Error::Numerical);
    }
    Ok(x.amount_mol)
}

#[derive(Serialize)]
struct Calibration {
    calls_per_pass: [usize; 4],
    warmup_ns: [u64; 4],
    passes_ns: [[u64; 4]; 9],
    prices: Prices,
    covered: [bool; 4],
    fixed: Method,
    fixed_tied_mask: u8,
}

fn universal(prices: Prices) -> (Method, u8) {
    let table = prices.table();
    let a = table[Method::Enclosure as usize];
    let b = table[Method::Resolved as usize];
    match a.cmp(&b) {
        std::cmp::Ordering::Less => (Method::Enclosure, 4),
        std::cmp::Ordering::Greater => (Method::Resolved, 8),
        std::cmp::Ordering::Equal => (Method::Enclosure, 12),
    }
}

fn calibrate() -> Result<Calibration, Error> {
    let engine = Selector::default();
    let train = requests((0..=64).step_by(4));
    let groups = METHODS.map(|m| {
        train
            .iter()
            .copied()
            .filter(|&q| engine.eligibility(q).gates[m as usize] == Gate::Eligible)
            .collect::<Vec<_>>()
    });
    let covered = groups.each_ref().map(|g| g.len() == train.len());
    if covered != [false, false, true, true] {
        return Err(Error::Ineligible);
    }
    let calls = groups.each_ref().map(|g| g.len() * 256);
    let mut times = [[0; 4]; 10];
    for (round, record) in times.iter_mut().enumerate() {
        for offset in 0..4 {
            let i = (round + offset) % 4;
            let start = Instant::now();
            for _ in 0..256 {
                for &q in &groups[i] {
                    let a = engine.evaluate(black_box(q), black_box(METHODS[i]))?;
                    black_box(check(q, a)?);
                }
            }
            record[i] = start.elapsed().as_nanos() as u64;
        }
    }
    let prices = Prices::new(std::array::from_fn(|i| {
        let mut v: [u64; 9] = std::array::from_fn(|j| times[j + 1][i]);
        v.sort_unstable();
        (v[4] * 1000).div_ceil(calls[i] as u64)
    }))?;
    let (fixed, fixed_tied_mask) = universal(prices);
    Ok(Calibration {
        calls_per_pass: calls,
        warmup_ns: times[0],
        passes_ns: times[1..].try_into().unwrap(),
        prices,
        covered,
        fixed,
        fixed_tied_mask,
    })
}

#[derive(Serialize)]
struct Row {
    query: Query,
    eligibility: Eligibility,
    answers: [Option<Answer>; 4],
    // Per price table the budgets are 0 and the four quoted prices in order.
    selections: Vec<Choice>,
}

#[derive(Serialize)]
struct Matrix {
    prices: [Prices; 4],
    rows: Vec<Row>,
}

fn matrix(live: Prices) -> Result<Matrix, Error> {
    let engine = Selector::default();
    let prices = [
        live,
        Prices::new([1, 1, 1, 1])?,
        Prices::new([4, 3, 2, 1])?,
        Prices::new([4, 1, 2, 3])?,
    ];
    let mut info = vec![None];
    info.extend((0..=64).map(|i| Some([15625 * i, 0])));
    info.extend([Some([1, 0]), Some([999999, 0])]);
    info.extend([1, 30000, 31437, 31438, 40000, 500000].map(|r| Some([500000, r])));
    for p in [0, 1_000_000] {
        info.extend([1, 60000].map(|r| Some([p, r])));
    }
    let mut rows = Vec::new();
    for reading in info {
        for rates in [Rates::Equal, Rates::Unequal] {
            for target in [Target::Total, Target::RemainingA] {
                for tol in [Tolerance::Tight, Tolerance::Loose] {
                    let q = Query::new(rates, target, tol, reading)?;
                    let eligibility = engine.eligibility(q);
                    let mut answers = [None; 4];
                    for (i, m) in METHODS.into_iter().enumerate() {
                        answers[i] = match engine.evaluate(q, m) {
                            Ok(a) if eligibility.gates[i] == Gate::Eligible => Some(a),
                            Err(Error::Ineligible) if eligibility.gates[i] != Gate::Eligible => {
                                None
                            }
                            _ => return Err(Error::Numerical),
                        };
                    }
                    let mut selections = Vec::new();
                    for table in prices {
                        for budget in std::iter::once(0).chain(table.table()) {
                            let (choice, value) = engine.answer(q, table, budget)?;
                            if choice
                                .method
                                .and_then(|m| answers[m as usize])
                                .map(|x| x.amount_mol)
                                != value.map(|x| x.amount_mol)
                            {
                                return Err(Error::Numerical);
                            }
                            selections.push(choice);
                        }
                    }
                    rows.push(Row {
                        query: q,
                        eligibility,
                        answers,
                        selections,
                    });
                }
            }
        }
    }
    Ok(Matrix { prices, rows })
}

const REPEATS: u64 = 8192;

#[derive(Clone, Copy, Serialize)]
enum Strategy {
    Adaptive,
    Full,
    Fixed,
    Planned,
}

#[derive(Serialize)]
struct Run {
    strategy: Strategy,
    prices: Prices,
    answers_mol: Vec<f64>,
    calls: u64,
    per_method: [u64; 4],
    decisions: u64,
    selectors_tied: u64,
    rejected_by_gate: u64,
    max_balance_mol: f64,
    setup_ns: u64,
    loop_ns: u64,
}

fn benchmark(strategy: Strategy, prices: Prices) -> Result<Run, Error> {
    let setup = Instant::now();
    let engine = Selector::default();
    let cases = requests((1..64).step_by(2));
    let fixed = universal(prices).0;
    let mut plans = Vec::new();
    let mut decisions = 0;
    let mut selectors_tied = 0;
    let mut rejected_by_gate = 0;
    let mut choose = |q| {
        let (gates, choice) = engine.decide(q, prices, u64::MAX);
        decisions += 1;
        selectors_tied += u64::from(choice.tied_mask.count_ones() > 1);
        rejected_by_gate += gates.gates.iter().filter(|g| **g != Gate::Eligible).count() as u64;
        choice.method.ok_or(Error::Ineligible)
    };
    if matches!(strategy, Strategy::Planned) {
        for &q in &cases {
            plans.push(choose(q)?);
        }
    }
    let mut answers_mol = vec![0.; cases.len()];
    let mut max_balance_mol = 0_f64;
    let mut per_method = [0; 4];
    let setup_ns = setup.elapsed().as_nanos() as u64;
    let start = Instant::now();
    for block in 0..REPEATS {
        for (i, &q) in cases.iter().enumerate() {
            let q = black_box(q);
            let method = match strategy {
                Strategy::Adaptive => choose(q)?,
                Strategy::Full => Method::Resolved,
                Strategy::Fixed => fixed,
                Strategy::Planned => plans[i],
            };
            let answer = engine.evaluate(q, black_box(method))?;
            per_method[method as usize] += 1;
            max_balance_mol = max_balance_mol.max(answer.max_balance_mol);
            let value = black_box(check(q, answer)?);
            if block == 0 {
                answers_mol[i] = value;
            } else if value.to_bits() != answers_mol[i].to_bits() {
                return Err(Error::Numerical);
            }
        }
    }
    let loop_ns = start.elapsed().as_nanos() as u64;
    Ok(Run {
        strategy,
        prices,
        answers_mol,
        calls: REPEATS * cases.len() as u64,
        per_method,
        decisions,
        selectors_tied,
        rejected_by_gate,
        max_balance_mol,
        setup_ns,
        loop_ns,
    })
}

fn json(x: impl Serialize) -> Result<String, Error> {
    serde_json::to_string(&x).map_err(|_| Error::Numerical)
}

fn execute() -> Result<String, Error> {
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    if args.len() == 1 && args[0] == "calibrate" {
        return json(calibrate()?);
    }
    if args.len() != 5 {
        return Err(Error::Price);
    }
    let mut raw = [0; 4];
    for (r, arg) in raw.iter_mut().zip(&args[1..]) {
        let s = arg.to_str().ok_or(Error::Price)?;
        *r = s.parse::<u64>().map_err(|_| Error::Price)?;
        if s != r.to_string() {
            return Err(Error::Price);
        }
    }
    let prices = Prices::new(raw)?;
    match args[0].to_str() {
        Some("matrix") => json(matrix(prices)?),
        Some("adaptive") => json(benchmark(Strategy::Adaptive, prices)?),
        Some("full") => json(benchmark(Strategy::Full, prices)?),
        Some("fixed") => json(benchmark(Strategy::Fixed, prices)?),
        Some("planned") => json(benchmark(Strategy::Planned, prices)?),
        _ => Err(Error::Unassigned),
    }
}

fn main() {
    match execute() {
        Ok(s) => println!("{s}"),
        Err(e) => {
            eprintln!("Selection refused ({e:?})");
            std::process::exit(2);
        }
    }
}
