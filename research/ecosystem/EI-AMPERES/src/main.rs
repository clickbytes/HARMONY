fn main() -> Result<(), &'static str> {
    if std::env::args_os().len() != 1 {
        return Err("no input accepted");
    }
    println!("{}", harmony_cell_evidence::audit()?);
    Ok(())
}
