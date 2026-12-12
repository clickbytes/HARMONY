//! Fixed G02.04 comparison driver. Arguments supplied by the offline audit.
use harmony_reference::*;
fn main() -> Result<(), Error> {
    let args: Vec<f64> = std::env::args()
        .skip(1)
        .map(|s| s.parse().map_err(|_| Error::Domain))
        .collect::<Result<_, _>>()?;
    let &[electron, proton, c, alpha, e, l, d, u, capacity, reference] = args.as_slice() else {
        return Err(Error::Domain);
    };
    let mu = reduced_mass_kg(electron, proton)?;
    println!("mass_kg {mu:.17e}");
    for n in 1..=3 {
        let j = hydrogen_j(mu, c, alpha, n)?;
        let ev = j_to_ev(j, e)?;
        println!("level_{n}_J {j:.17e}");
        println!("level_{n}_eV {ev:.17e}");
        println!("roundtrip_{n}_J {:.17e}", ev_to_j(ev, e)?);
    }
    println!("diffusion_s {:.17e}", diffusion_s(l, d)?);
    println!(
        "temperature_K {:.17e}",
        temperature_k(u, capacity, reference)?
    );
    Ok(())
}
