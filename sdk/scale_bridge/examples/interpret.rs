//! Small consumer that uses only the public SDK.
use harmony_scale_bridge::*;

fn main() -> Result<(), Error> {
    let chemistry = Cells::Chemical {
        a_umol: [250_000, 750_000],
        b_umol: [0, 0],
    };
    let unobserved = chemistry.restrict()?.prolong(Constraint::Unobserved)?;
    println!(
        "One mole of A, {} possible allocations at 1 micromole resolution.",
        unobserved.cardinality()
    );
    let point = Request {
        space: Space::Pooled,
        elapsed_s: 1,
        energy: Energy::NotTracked,
        model: Model::FirstOrder(Rates::Unequal),
        observable: Observable::RemainingAPoint,
    };
    let Err(Error::PointExcluded { minimax_fmol }) = unobserved.forecast(point) else {
        return Err(Error::Unresolved);
    };
    println!(
        "A at 1 s with unequal rates. No common point meets 0.01 mol. The best worst-case error is at least {:.15} mol.",
        minimax_fmol[0] as f64 / 1e15
    );
    let Forecast::Interval {
        a_fmol: [lo, hi], ..
    } = unobserved.forecast(Request {
        observable: Observable::RemainingAInterval,
        ..point
    })?
    else {
        return Err(Error::Unresolved);
    };
    println!("Possible A at 1 s spans [{lo}, {hi}] fmol.");
    let Forecast::Point { a_fmol, .. } = unobserved.forecast(Request {
        model: Model::FirstOrder(Rates::Equal),
        ..point
    })?
    else {
        return Err(Error::Unresolved);
    };
    println!("With equal rates a common prediction of {a_fmol} fmol works.");

    let thermal = Cells::Thermal {
        excess_mj: [20_000, 0],
    };
    let set = thermal.restrict()?.prolong(Constraint::Unobserved)?;
    let mean = Request {
        space: Space::Pooled,
        elapsed_s: 1,
        energy: Energy::ExcessMillijoules,
        model: Model::InsulatedPair,
        observable: Observable::CapacityWeightedMean,
    };
    let Forecast::WeightedMean { kelvin, .. } = set.forecast(mean)? else {
        return Err(Error::Unresolved);
    };
    println!(
        "Two insulated bodies, {} possible allocations at 1 mJ resolution. The capacity-weighted mean is {kelvin} K.",
        set.cardinality()
    );
    let Err(Error::MissingLocalState) = set.forecast(Request {
        observable: Observable::FirstTemperature,
        ..mean
    }) else {
        return Err(Error::Unresolved);
    };
    println!("The energy total does not determine the first body's temperature.");
    Ok(())
}
