//! Public-API regression points from independent review.
use harmony_thermo::{Ideal, KELVIN, Order, STANDARD_MOL_M3};
use serde_json::json;

fn main() {
    let system = Ideal::new(KELVIN, STANDARD_MOL_M3).unwrap();
    let mut checks = vec![];
    for (forward, reverse, order, dg) in [
        (
            0.2500000000002502,
            0.125,
            Order::Association,
            -18842.310583403927,
        ),
        (9.9999999999898e204, 1e205, Order::First, 0.),
        (0.25, 0.125, Order::Association, -18842.310583403927),
        (1e205, 1e205, Order::First, 0.),
    ] {
        let result = system.check_rates(forward, reverse, order, dg);
        checks.push(
            json!({"forward":forward, "reverse":reverse, "order":order, "delta_g":dg,
                          "returned":result.ok(), "error":result.err().map(|e|format!("{e:?}"))}),
        );
    }
    let tiny = system.log_k(f64::from_bits(1));
    println!(
        "{}",
        json!({"rt":system.rt_j_mol(), "checks":checks,
        "tiny_log_k":tiny.ok(), "tiny_error":tiny.err().map(|e|format!("{e:?}"))})
    );
}
