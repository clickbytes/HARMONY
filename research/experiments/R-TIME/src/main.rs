fn main() {
    if std::env::args_os().skip(1).ne(["--grid"]) {
        eprintln!("expected --grid");
        std::process::exit(2);
    }
    let out = std::io::stdout();
    let mut stream = std::io::BufWriter::new(out.lock());
    serde_json::to_writer(&mut stream, &harmony_clock::experiment()).expect("write grid");
    std::io::Write::flush(&mut stream).expect("flush grid");
}
