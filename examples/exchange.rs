use harmony_core::exchange;

fn main() {
    println!("seconds,a_mol,b_mol");
    for t in 0..=30 {
        let [a, b] = exchange(1., 0., 0.15, 0.05, f64::from(t)).unwrap();
        println!("{t},{a:.9},{b:.9}");
    }
}
