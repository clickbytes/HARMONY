use harmony_composer::*;
fn main() {
    for line in std::io::stdin().lines() {
        let vals: Vec<f64> = line
            .unwrap()
            .split_whitespace()
            .map(|w| w.parse().unwrap())
            .collect();
        let [a, b, k, r, p, t, flags] = vals[..] else {
            panic!()
        };
        let flag = flags as u8;
        let init = State {
            stocks: [a, b],
            unit: if flag & 4 == 0 {
                Unit::Moles
            } else {
                Unit::Joules
            },
        };
        let mut list = vec![];
        if flag & 1 != 0 {
            list.push(Binding::new(Parameters::Exchange {
                forward_per_s: k,
                reverse_per_s: r,
            }));
        }
        if flag & 2 != 0 {
            list.push(Binding::new(Parameters::Meter { mol_per_s: p }));
        }
        let mut req = Request::laboratory(init, t, list);
        let plan = match compile(&req) {
            Ok(pl) => pl,
            Err(e) => {
                println!("compile {e:?}");
                continue;
            }
        };
        req.bindings.reverse();
        req.claims.reverse();
        let second = compile(&req).unwrap();
        let first = plan.evolve();
        assert_eq!(first, second.evolve());
        assert_eq!(first, plan.evolve());
        match first {
            Err(e) => println!("error {e:?}"),
            Ok(o) => {
                assert_eq!(o.before, init);
                assert_eq!(o.after.unit, init.unit);
                assert_eq!(o.interval.duration_s, t);
                assert_eq!(o.postings.len(), req.bindings.len());
                assert!(plan.check(&o).is_ok());
                let mut x = 0.;
                let mut m = 0.;
                for q in &o.postings {
                    assert_eq!(q.changes[0], -q.changes[1]);
                    match q.flux {
                        Flux::Exchange => x = q.changes[1],
                        Flux::Meter => m = q.changes[1],
                    }
                }
                assert_eq!(o.after.stocks, [a - (x + m), b + (x + m)]);
                let mut bad = o.clone();
                bad.postings.push(o.postings[0]);
                assert_eq!(plan.check(&bad), Err(Error::Ledger));
                println!(
                    "ok {:?} {:?} {x:?} {m:?} {:?}",
                    o.after.stocks[0], o.after.stocks[1], o.residual
                );
            }
        }
    }
}
