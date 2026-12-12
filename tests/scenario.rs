use harmony_core::scenario::{MAX_INPUT_BYTES, Scenario, Unit};

const EXCHANGE: &str = include_str!("../docs/spec/exchange.json");
const THERMAL: &str = include_str!("../docs/spec/thermal.json");

#[test]
fn both_original_inputs_and_random_access() {
    for (input, symbol, factor) in [(EXCHANGE, Unit::Moles, 1.), (THERMAL, Unit::Joules, 20.)] {
        let scenario = Scenario::parse(input.as_bytes()).unwrap();
        assert_eq!(scenario.unit(), symbol);
        assert_eq!(scenario.rows(), 31);
        assert_eq!(scenario.end_s(), 30.);
        assert_eq!(scenario.sample(0).unwrap().stocks, [factor, 0.]);
        assert!(scenario.sample(31).is_none());
        for i in (0..31).rev() {
            let p = scenario.sample(i).unwrap();
            let expected = 0.25 + 0.75 * (-p.seconds / 5.).exp();
            assert_eq!(p.seconds, f64::from(i));
            assert!((p.stocks[0] - factor * expected).abs() <= 1e-14);
            assert!((p.stocks[1] - factor * (1. - expected)).abs() <= 1e-14);
        }
    }
}

#[test]
fn reject_invalid_fixtures() {
    for (input, code) in [
        (
            include_str!("fixtures/invalid/duplicate.json"),
            "invalid_document",
        ),
        (
            include_str!("fixtures/invalid/missing-unit.json"),
            "invalid_document",
        ),
        (
            include_str!("fixtures/invalid/unit.json"),
            "invalid_document",
        ),
        (include_str!("fixtures/invalid/underflow.json"), "underflow"),
        (
            include_str!("fixtures/invalid/domain.json"),
            "numeric_domain",
        ),
        (
            include_str!("fixtures/invalid/unknown.json"),
            "invalid_document",
        ),
    ] {
        assert_eq!(Scenario::parse(input.as_bytes()).unwrap_err().code, code);
    }
}

fn replaced(before: &str, after: &str) -> String {
    assert!(EXCHANGE.contains(before), "absent test token {before}");
    EXCHANGE.replacen(before, after, 1)
}

#[test]
fn reject_lossy_or_ambiguous_documents() {
    for (before, after) in [
        ("\"exchange\"", "\"\""),
        ("\"exchange\"", "\"a\\n\""),
        ("\"exchange\"", "\"../case\""),
        ("\"exchange\"", "\"A\""),
        ("\"exchange\"", "\"x\", \"id\":\"y\""),
        ("\"exchange\"", "\"x\", \"\\u0069d\":\"x\""),
        ("\"closed_pair/1\"", "\"closed_pair/2\""),
        ("\"synthetic\"", "\"observed\""),
        ("\"mol\"", "null"),
        ("\"mol\"", "{\"mol\":null}"),
        ("{ \"a\": 1, \"b\": 0 }", "[1,0]"),
        ("0.15", "-1."),
        ("0.15", "-1"),
        ("0.15", "-1E-999"),
        ("0.15", "\"0.15\""),
        ("0.15", "null"),
        ("0.15", "1e309"),
        ("0.15", "NaN"),
        ("0.15", "Infinity"),
        ("0.15", "true"),
        ("\"a\": 1, \"b\": 0", "\"a\": 1e308, \"b\": 1e308"),
        ("0.15, \"b_to_a\": 0.05", "1e308, \"b_to_a\": 1e308"),
        ("\"period_s\": 1", "\"period_s\": 0"),
        ("\"period_s\": 1", "\"period_s\": 1e308"),
        ("\"period_s\": 1", "\"period_s\": 1e-500"),
        ("\"period_s\": 1", "\"period_s\": 1,\"period_s\": 1"),
        ("\"intervals\": 30", "\"intervals\": 0"),
        ("\"intervals\": 30", "\"intervals\": 1.5"),
        ("\"intervals\": 30", "\"intervals\": 1000001"),
        ("\"intervals\": 30", "\"intervals\": null"),
    ] {
        let input = replaced(before, after);
        assert!(
            Scenario::parse(input.as_bytes()).is_err(),
            "accepted {after}"
        );
    }
    for data in [
        b"[]".to_vec(),
        vec![0xff],
        vec![b' '; MAX_INPUT_BYTES + 1],
        format!("{EXCHANGE} {{}}").into_bytes(),
    ] {
        assert!(Scenario::parse(&data).is_err());
    }
}

#[test]
fn identifiers_zero_and_limits() {
    for (n, ok) in [(64, true), (65, false)] {
        let input = replaced("\"exchange\"", &format!("\"{}\"", "a".repeat(n)));
        assert_eq!(Scenario::parse(input.as_bytes()).is_ok(), ok);
    }
    let input = replaced("0.15", "0.0e-500");
    let case = Scenario::parse(input.as_bytes()).unwrap();
    assert_eq!(case.sample(30).unwrap().stocks, [1., 0.]);
    let input = replaced("\"intervals\": 30", "\"intervals\": 1000000");
    assert_eq!(Scenario::parse(input.as_bytes()).unwrap().rows(), 1_000_001);
}
