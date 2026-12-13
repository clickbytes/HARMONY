fn main() -> Result<(), &'static str> {
    if std::env::args_os().len() != 1 {
        return Err("no options");
    }
    let report = harmony_cell_design::holdout(
        include_str!("../../../../../research/evidence/G07.02/evaluation/holdout.json"),
        "439f0e404e6201efac634a70a6e19c330c57fd7e0f5feb7edd2095c5ba2ac817",
    )?;
    println!(
        "{}",
        serde_json::to_string(&report).map_err(|_| "serialization")?
    );
    Ok(())
}
