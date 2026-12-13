fn main() -> Result<(), &'static str> {
    if std::env::args_os().len() != 1 {
        return Err("no options");
    }
    let report = harmony_cell_design::forecast()?;
    println!(
        "{}",
        serde_json::to_string(&report).map_err(|_| "serialization")?
    );
    Ok(())
}
