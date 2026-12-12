//! Synthetic histories only. The test host controls authorizations explicitly.
use harmony_research::{Disposition, Event, Evidence, Grant, Registry, Status, VERSION, sha256};
use serde_json::{Value, json};

const PROTOCOL: &str = "synthetic decision\n";
const GAP: &str = "research:HARMONY/GAP-9000";

fn digest(text: &str) -> String {
    sha256(text.as_bytes())
}

fn make(kind: &str, previous: &str, n: usize) -> Value {
    let (from, to, actor, fields) = match kind {
        "open" => (
            "new",
            "open",
            "origin",
            json!({
                "decision":"Can one output cover both cases?", "scope":"Two synthetic inputs",
                "symptom":"Distinct references with the same observation", "severity":"blocking"
            }),
        ),
        "triage" => (
            "open",
            "triaged",
            "origin",
            json!({
                "diagnosis":"inference", "checks":["Equality of observations"],
                "alternatives":["Rounding","Many-to-one observation"],"prior_work":"Manual comparison",
                "question":"Is a common estimate possible?", "closure_test":"Check both intervals",
                "route":"local","routing_reason":"Local synthetic models","disclosure":"metadata_only"
            }),
        ),
        "propose" => (
            "triaged",
            "proposed",
            "writer",
            json!({
                "answer":"No common estimate", "assumptions":"Unit interval, two inputs",
                "prediction":"Disjoint intervals", "uncertainty":"Exact rational endpoints",
                "limitations":"Two observations only", "falsifier":"Any point in the intersection"
            }),
        ),
        "verify" => (
            "proposed",
            "verified",
            "checker",
            json!({
                "candidate_sha256":previous,"procedure":"Compare endpoints independently",
                "original_result":"Empty intersection", "deviations":"None",
                "controls":["Coincident intervals overlap","Separated intervals do not"],
                "disposition":"bounded_exclusion"
            }),
        ),
        "review" => (
            "verified",
            "closed",
            "reviewer",
            json!({
                "verification_sha256":previous,"disposition":"bounded_exclusion",
                "scope":"Synthetic pair","unresolved":"Other observations","impact":"Exclude this pair"
            }),
        ),
        "return" => (
            "proposed",
            "triaged",
            "checker",
            json!({
                "failure":"Missing overlap control","next_check":"Repeat with equal intervals"
            }),
        ),
        "reopen" => (
            "closed",
            "open",
            "origin",
            json!({
                "decision_sha256":previous,"contrary_evidence":"Replay used the wrong interval"
            }),
        ),
        _ => unreachable!(),
    };
    let mut event = json!({
        "format":VERSION,"gap_id":GAP,"event_id":format!("event-{n}"),"previous_sha256":previous,
        "from":from,"to":to,"utc_seconds":1_780_000_000+n,"actor":actor,
        "reason":"Check a synthetic case in C:\\private\\secret.txt",
        "protocol_sha256_lf":digest(PROTOCOL),"evidence_id":format!("report-{n}"),
        "evidence_sha256_lf":digest(&format!("report-{n}")),"action":fields
    });
    event["action"]["kind"] = json!(kind);
    event
}

fn grant(line: &str) -> Grant {
    let e = Event::parse(line).unwrap();
    Grant {
        gap_id: e.gap_id,
        stage: e.action.stage(),
        actor: e.actor,
        evidence_id: e.evidence_id,
        evidence_sha256_lf: e.evidence_sha256_lf,
        protocol_sha256_lf: e.protocol_sha256_lf,
        event_sha256: digest(line),
    }
}

#[derive(Default)]
struct Case {
    book: Evidence,
    log: String,
    reg: Registry,
}

impl Case {
    fn next(&self, kind: &str) -> Value {
        let head = self
            .reg
            .summary()
            .map(|s| s.last_sha256)
            .unwrap_or_default();
        make(kind, &head, self.reg.events().len())
    }

    fn attempt(&mut self, data: &Value) -> Result<(), &'static str> {
        let line = data.to_string();
        let g = grant(&line);
        let source = g.evidence_id.clone();
        let protocol = if g.protocol_sha256_lf == digest(PROTOCOL) {
            PROTOCOL
        } else {
            "changed"
        };
        self.book.register(g, protocol, &source).unwrap();
        self.reg.apply(&line, &self.book)?;
        self.log.push_str(&line);
        self.log.push('\n');
        Ok(())
    }

    fn steps(&mut self, kinds: &str) {
        for kind in kinds.split_whitespace() {
            self.attempt(&self.next(kind)).unwrap();
        }
    }

    fn reject(&mut self, data: Value) {
        let before = self.reg.summary().unwrap();
        self.attempt(&data).unwrap_err();
        let after = self.reg.summary().unwrap();
        assert_eq!(
            serde_json::to_value(before).unwrap(),
            serde_json::to_value(after).unwrap()
        );
    }
}

#[test]
fn exclusion_is_scoped_and_reopening_preserves_the_prior_decision() {
    let mut c = Case::default();
    c.steps("open triage propose verify review");
    let result = c.reg.summary().unwrap();
    assert_eq!(result.status, Status::Closed);
    assert_eq!(result.disposition, Some(Disposition::BoundedExclusion));
    let mut bad = c.next("reopen");
    bad["action"]["decision_sha256"] = json!(digest("other decision"));
    c.reject(bad);
    c.steps("reopen");
    let replay = Registry::replay(&c.log.replace('\n', "\r\n"), &c.book).unwrap();
    let s = replay.summary().unwrap();
    assert_eq!(s.events, 6);
    assert_eq!(s.status, Status::Open);
    assert!(s.disposition.is_none() && s.diagnosis.is_none());
    assert_eq!(s.decisions, [result.last_sha256]);
    assert!(replay.preview().is_err());
    c.steps("triage propose verify review");
    assert_eq!(c.reg.summary().unwrap().decisions.len(), 2);
}

#[test]
fn roles_and_exact_revisions_apply_even_to_registered_events() {
    let mut c = Case::default();
    c.steps("open triage propose");
    let mut v = c.next("verify");
    v["actor"] = json!("writer");
    c.reject(v);
    let mut v = c.next("verify");
    v["action"]["candidate_sha256"] = json!(digest("old"));
    c.reject(v);
    let mut copied = c.next("verify");
    copied["evidence_id"] = json!("report-2");
    copied["evidence_sha256_lf"] = json!(digest("report-2"));
    c.reject(copied);
    c.steps("verify");
    for actor in ["writer", "checker"] {
        let mut r = c.next("review");
        r["actor"] = json!(actor);
        c.reject(r);
    }
    let mut r = c.next("review");
    r["action"]["verification_sha256"] = json!(digest("old"));
    c.reject(r);
    let mut r = c.next("review");
    r["action"]["disposition"] = json!("remedy");
    c.reject(r);
    c.steps("review");
}

#[test]
fn failed_verification_and_disputed_review_return_to_triage() {
    let mut c = Case::default();
    c.steps("open triage propose return propose verify");
    let mut dispute = c.next("return");
    dispute["from"] = json!("verified");
    dispute["actor"] = json!("reviewer");
    c.attempt(&dispute).unwrap();
    assert_eq!(c.reg.summary().unwrap().status, Status::Triaged);
    c.steps("propose verify review");
    assert_eq!(c.reg.summary().unwrap().decisions.len(), 1);
    assert_eq!(c.reg.events().len(), 10);
}

#[test]
fn preview_is_a_projection_and_never_grants_a_route() {
    let mut c = Case::default();
    c.steps("open triage");
    assert_eq!(
        c.reg.preview().unwrap(),
        json!({
            "gap_id":GAP,"status":"triaged","diagnosis":"inference",
            "severity":"blocking","transmission_authorized":false
        })
    );
    c.steps("propose");
    assert!(c.reg.preview().is_err());
    for (gap, route, mode) in [
        (GAP, "local", "local_only"),
        (GAP, "unmatched", "local_only"),
        ("example:HARMONY/GAP-9000", "local", "metadata_only"),
    ] {
        let mut c = Case::default();
        for kind in ["open", "triage"] {
            let mut e = c.next(kind);
            e["gap_id"] = json!(gap);
            if kind == "triage" {
                e["action"]["route"] = json!(route);
                e["action"]["disclosure"] = json!(mode);
            }
            c.attempt(&e).unwrap();
        }
        assert!(c.reg.preview().is_err());
    }
}

#[test]
fn predecessor_time_gap_and_protocol_are_immutable() {
    let mut c = Case::default();
    c.steps("open");
    for (field, val) in [
        ("event_id", json!("event-0")),
        ("to", json!("closed")),
        ("previous_sha256", json!(digest("stale"))),
        ("from", json!("new")),
        ("protocol_sha256_lf", json!(digest("changed"))),
        ("gap_id", json!("example:HARMONY/GAP-9000")),
        ("utc_seconds", json!(1_779_999_999)),
    ] {
        let mut bad = c.next("triage");
        bad[field] = val;
        c.reject(bad);
    }
    c.steps("triage");
    for invalid in [
        c.log.trim_end().to_owned(),
        c.log.repeat(2),
        c.log.replace("open", "changed"),
        format!("\n{}", c.log),
        c.log.lines().rev().collect::<Vec<_>>().join("\n") + "\n",
    ] {
        assert!(Registry::replay(&invalid, &c.book).is_err());
    }
}

#[test]
fn all_enums_require_strings_including_nested_fields() {
    for kind in [
        "open", "triage", "propose", "verify", "review", "return", "reopen",
    ] {
        let v = make(kind, &digest("previous"), 1);
        for key in ["from", "to"] {
            let mut bad = v.clone();
            bad[key] = json!({ (v[key].as_str().unwrap()): null });
            assert!(Event::parse(&bad.to_string()).is_err());
        }
        for key in [
            "kind",
            "severity",
            "route",
            "disclosure",
            "diagnosis",
            "disposition",
        ] {
            if let Some(value) = v["action"][key].as_str() {
                let mut bad = v.clone();
                bad["action"][key] = json!({ (value): null });
                assert!(Event::parse(&bad.to_string()).is_err());
            }
        }
    }
}

#[test]
fn reject_ambiguous_and_unsafe_fields() {
    let sample = make("triage", &digest("head"), 1);
    for (k, v) in [
        ("route", json!("GERG")),
        ("route", json!("PRISM")),
        ("route", json!("unmatched")),
        ("diagnosis", json!("unknown_physics")),
        ("path", json!("/private/data")),
        ("disclosure", json!("external")),
        ("alternatives", json!(["same", " same "])),
        ("checks", json!([])),
        ("question", json!(" \n")),
    ] {
        let mut bad = sample.clone();
        bad["action"][k] = v;
        assert!(Event::parse(&bad.to_string()).is_err());
    }
    for (k, v) in [
        ("actor", json!("Author")),
        ("actor", json!("actor\n")),
        ("event_id", json!("../out")),
        ("gap_id", json!("GAP-9000")),
        ("gap_id", json!("research:HARMONY/GAP-0001\n")),
        ("reason", json!("a".repeat(1025))),
        ("command", json!("execute")),
        ("utc_seconds", json!(1.5)),
    ] {
        let mut bad = sample.clone();
        bad[k] = v;
        assert!(Event::parse(&bad.to_string()).is_err());
    }
    let line = sample.to_string();
    for pair in [
        r#""kind":"triage""#,
        r#""actor":"origin""#,
        r#""diagnosis":"inference""#,
    ] {
        let bad = line.replace(pair, &format!("{pair},{pair}"));
        assert_ne!(line, bad);
        assert!(Event::parse(&bad).is_err());
    }
}

#[test]
fn authentic_bytes_are_insufficient_without_applicable_trusted_grants() {
    let line = make("open", "", 0).to_string();
    let mut book = Evidence::default();
    let mut reg = Registry::default();
    assert!(reg.apply(&line, &book).is_err());
    for (p, e) in [
        (PROTOCOL, ""),
        (PROTOCOL, "changed"),
        ("changed", "report-0"),
    ] {
        assert!(book.register(grant(&line), p, e).is_err());
    }
    let mut wrong = grant(&line);
    wrong.actor = "unrelated".to_string();
    book.register(wrong, PROTOCOL, "report-0").unwrap();
    assert!(reg.apply(&line, &book).is_err());
    let mut good = Evidence::default();
    good.register(grant(&line), "synthetic decision\r\n", "report-0")
        .unwrap();
    assert!(good.register(grant(&line), PROTOCOL, "report-0").is_err());
    assert!(
        reg.apply(&line.replace("synthetic", "other"), &good)
            .is_err()
    );
    reg.apply(&line, &good).unwrap();
}
