use harmony_chemistry::{Case, Error, LAST_MS, PPM};
use harmony_thermo::{Error as ThermoError, Order, Potential};

#[test]
fn three_integer_invariants_and_coefficient_order() {
    let reference = Case::Association.definition();
    let mut wrong = reference.clone();
    wrong.stoichiometry[2] = 2;
    assert_eq!(wrong.compile().unwrap_err(), Error::FormulaBalance);
    let mut wrong = reference.clone();
    wrong.species[2].charge = 1;
    assert_eq!(wrong.compile().unwrap_err(), Error::ChargeBalance);
    let mut wrong = reference.clone();
    wrong.species[2].molar_mass_g_mol = 29;
    assert_eq!(wrong.compile().unwrap_err(), Error::MassBalance);
    let mut wrong = reference.clone();
    wrong.stoichiometry = vec![-2, -2, 2];
    assert_eq!(wrong.compile().unwrap_err(), Error::UnsupportedLaw);
    let mut wrong = reference.clone();
    wrong.stoichiometry.pop();
    assert_eq!(wrong.compile().unwrap_err(), Error::Shape);
    let mut wrong = reference;
    wrong.forward_order = Order::First;
    assert_eq!(
        wrong.compile().unwrap_err(),
        Error::Thermodynamics(ThermoError::DetailedBalance)
    );
}

#[test]
fn unchanged_ratio_does_not_authorize_new_rates() {
    for case in [Case::Association, Case::Isomer] {
        let mut input = case.definition();
        input.forward *= 2.;
        input.reverse_per_s *= 2.;
        assert_eq!(input.compile().unwrap_err(), Error::UnsupportedLaw);
        let mut changed = case.definition();
        changed.equilibrium_constant *= 2.;
        assert_eq!(
            changed.compile().unwrap_err(),
            Error::Thermodynamics(ThermoError::DetailedBalance)
        );
        for invalid in [0., -1., f64::INFINITY, f64::NAN] {
            let mut input = case.definition();
            input.forward = invalid;
            assert!(input.compile().is_err());
            let mut input = case.definition();
            input.reverse_per_s = invalid;
            assert!(input.compile().is_err());
            let mut input = case.definition();
            input.equilibrium_constant = invalid;
            assert!(input.compile().is_err());
        }
    }
}

#[test]
fn reject_outside_the_manifold() {
    let law = Case::Association.definition().compile().unwrap();
    assert_eq!(law.rates(&[1., 0.]), Err(Error::Shape));
    for invalid in [1f64.next_up(), -f64::MIN_POSITIVE, f64::INFINITY, f64::NAN] {
        assert_eq!(law.rates(&[invalid, 1., 0.]), Err(Error::Concentration));
    }
    for bad in [[0., 0., 0.], [0.2, 0.3, 0.8], [0.5, 0.5, 0.4], [1., 1., 1.]] {
        assert_eq!(law.rates(&bad), Err(Error::UnsupportedPreparation));
    }
    assert_eq!(law.rates(&[1e-200, 1e-200, 1.]), Err(Error::Numerical));
    assert_eq!(law.sample(PPM + 1, 0), Err(Error::UnsupportedPreparation));
    assert_eq!(law.sample(0, LAST_MS + 1), Err(Error::Time));
}

#[test]
fn explicit_potential_limits_and_heat_signs() {
    for (case, sign) in [(Case::Isomer, 1.), (Case::Association, -1.)] {
        let law = case.definition().compile().unwrap();
        let initial = law.sample(0, 0).unwrap();
        assert_eq!(initial.reaction_gibbs_j_mol, Potential::NegativeInfinity);
        assert!(initial.rates_mol_m3_s.net > 0.);
        let back = law.sample(PPM, 0).unwrap();
        assert_eq!(back.reaction_gibbs_j_mol, Potential::PositiveInfinity);
        assert!(back.rates_mol_m3_s.net < 0.);
        assert!(law.sample(0, 1).unwrap().heat_into_solution_j * sign > 0.);
        assert!(law.sample(PPM, 1).unwrap().heat_into_solution_j * sign < 0.);
    }
}

#[test]
fn equilibrium_has_opposing_nonzero_rates() {
    for (case, p) in [(Case::Isomer, 750000), (Case::Association, 500000)] {
        let law = case.definition().compile().unwrap();
        for ms in [0, 1, 1000, 30000, 60000] {
            let row = law.sample(p, ms).unwrap();
            assert!(row.rates_mol_m3_s.forward > 0. && row.rates_mol_m3_s.reverse > 0.);
            assert!(row.rates_mol_m3_s.net.abs() < 1e-12);
            assert!(row.extent_mol.abs() < 1e-12);
            assert!(matches!(row.reaction_gibbs_j_mol,Potential::Finite(v) if v.abs()<1e-8));
        }
    }
}
