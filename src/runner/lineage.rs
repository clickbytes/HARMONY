//! Read a single reviewed dependency inventory. Equations are display data.
#![forbid(unsafe_code)]
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::io::Read;
use std::path::Path;

pub const FORMAT: &str = "harmony.lineage/1";
const REGISTRY: &str = "registry/generator-candidates.json";
const PIN: &str = "f684651cacdced70012632c68daa50fd37d2a2feece381382f9af024cdab7484";
const SOURCES: &str = "research/seed-audit/sources.json";
const GRAPH: &str = "adapters/seed_g/upstream/data/graphs/diffusion.json";
const BINDING: &str = "adapters/seed_g/examples/diffusion.json";
const LIMIT: u64 = 1 << 20;

// Only fixed local names reach this reader. The registry pins its
// source inventory, which in turn supplies the digest of each fixture.
fn read(root: &Path, name: &str, digest: &str) -> Result<Value, String> {
    let path = root.join(name);
    if path.canonicalize().ok().as_ref() != Some(&path) || !path.is_file() {
        return Err(format!("missing or indirect input {name}"));
    }
    let mut raw = String::new();
    std::fs::File::open(path)
        .and_then(|f| f.take(LIMIT + 1).read_to_string(&mut raw))
        .map_err(|_| format!("unreadable input {name}"))?;
    let text = raw.replace("\r\n", "\n");
    if raw.len() as u64 > LIMIT || format!("{:x}", Sha256::digest(&text)) != digest {
        return Err(format!("changed input {name}"));
    }
    serde_json::from_str(&text).map_err(|e| e.to_string())
}

fn labels(list: &Value) -> Result<Vec<&str>, String> {
    list.as_array()
        .ok_or("missing dependency list")?
        .iter()
        .map(|v| v.as_str().ok_or_else(|| "invalid dependency".into()))
        .collect()
}

fn number(nodes: &Value, id: &str) -> Result<f64, String> {
    nodes[id]["value"]
        .as_str()
        .and_then(|s| s.parse::<f64>().ok())
        .filter(|n| n.is_finite() && *n > 0.)
        .ok_or_else(|| format!("invalid input {id}"))
}

pub fn trace(case: &str, options: &[&str]) -> Result<Value, String> {
    let (goal, group) = match case {
        "hartree" => ("E_h", "atomic"),
        "diffusion" => ("time", "diffusion"),
        "alpha-pair" => ("alpha_pair", "selected"),
        "alpha-copy" => ("alpha_copy", "lookup"),
        _ => return Err("unknown trace case".into()),
    };
    let mut root = None;
    let mut without = None;
    for pair in options.chunks(2) {
        match pair {
            [flag, value] if !value.is_empty() && !value.starts_with("--") => match *flag {
                "--root" if root.is_none() => root = Some(*value),
                "--without" if without.is_none() => without = Some(*value),
                _ => return Err("unexpected or repeated trace option".into()),
            },
            _ => return Err("expected --root CHECKOUT or --without ID".into()),
        }
    }
    let root = Path::new(root.unwrap_or("."))
        .canonicalize()
        .map_err(|_| "missing checkout")?;
    let registry = read(&root, REGISTRY, PIN)?;
    let source_pin = registry["sources_sha256_lf"]
        .as_str()
        .ok_or("missing inventory digest")?;
    let sources = read(&root, SOURCES, source_pin)?;
    let mut files = BTreeMap::from([(REGISTRY, PIN), (SOURCES, source_pin)]);
    let mut local = |name: &'static str| {
        let hash = sources["local_lf"][name]
            .as_str()
            .ok_or("missing local pin")?;
        files.insert(name, hash);
        read(&root, name, hash)
    };
    let nodes = &registry["nodes"];
    let path = &registry["paths"][goal];
    let context = &registry["groups"][group];
    let mut required = labels(&path["all_required"])?;
    let mut report = json!({
        "format":FORMAT, "case":case, "goal":goal, "path":path, "context":context,
        "result":null, "independent_prediction":false, "uncertainty_propagated":false
    });

    if group == "diffusion" {
        let graph = local(GRAPH)?;
        let binding = local(BINDING)?;
        let derivation = graph["relations"]
            .as_array()
            .and_then(|rows| rows.iter().find(|r| r["id"] == "relation.derive_diffusion"))
            .ok_or("missing graph derivation")?;
        let mut premises = labels(&derivation["inputs"])?;
        premises.extend(labels(&derivation["conditions"])?);
        if premises != labels(&binding["given"])?
            || graph["id"] != binding["graph"]
            || derivation["context"] != binding["context"]
        {
            return Err("incompatible graph and binding".into());
        }
        premises.extend(labels(&binding["assumptions"])?);
        if premises != labels(&context["premise"])? {
            return Err("inconsistent observation assumptions".into());
        }
        for id in &required {
            let input = &binding["inputs"][id];
            if input["unit"] != nodes[id]["unit"]
                || input["value"].as_f64() != Some(number(nodes, id)?)
            {
                return Err("incompatible numeric binding".into());
            }
        }
        required.extend(labels(&context["premise"])?);
        report["binding"] = json!({
            "graph":graph["id"], "revision":sources["repositories"]["SEED-G"],
            "graph_numerical_inputs":0, "required_laws":derivation["inputs"],
            "required_conditions":derivation["conditions"], "assumptions":binding["assumptions"],
            "decoder":binding["decoder"], "relation":derivation["id"],
            "observable":"one-coordinate RMS displacement from the initial position",
            "conversions":{"rms_m":"rms_nm / 1e9","d_m2_s":"diffusivity_um2_per_s / 1e12"}
        });
    } else if group == "atomic" {
        let si = local("knowledge/constants/si.json")?;
        let codata = local("knowledge/constants/codata.json")?;
        for id in &required {
            let file = if *id == "c" { &si } else { &codata };
            let entry = file["values"]
                .as_array()
                .and_then(|v| v.iter().find(|x| x["id"] == *id))
                .ok_or("missing atomic input")?;
            if ["value", "unit", "origin"]
                .iter()
                .any(|k| entry[k] != nodes[id][k])
                || entry["standard_uncertainty"] != nodes[id]["u"]
                || file["edition"] != nodes[id]["source"]
            {
                return Err("incompatible constant".into());
            }
        }
        report["calibration"] = registry["calibration"].clone();
    }
    let candidate = matches!(group, "selected" | "lookup");
    if let Some(id) = without
        && (candidate || !required.contains(&id))
    {
        return Err("expected a required premise of a reference case".into());
    }
    let mut records = BTreeMap::new();
    for id in labels(&path["nodes"])? {
        if Some(id) != without {
            records.insert(id, &nodes[id]);
        }
    }
    let supplied: Vec<_> = required
        .iter()
        .copied()
        .filter(|id| Some(*id) != without)
        .collect();
    let missing: Vec<_> = required
        .iter()
        .filter(|id| !supplied.contains(id))
        .collect();
    report["nodes"] = json!(records);
    report["files_sha256_lf"] = json!(files);
    report["required"] = json!(required);
    report["provided"] = json!(supplied);
    report["missing"] = json!(missing);
    if candidate {
        // Count target use during selection even when evaluation has no inputs.
        let leaked = labels(&path["selection"])?.contains(&"alpha");
        report["target"] = json!("alpha");
        report["target_leakage"] = json!(leaked);
        report["status"] = json!("isolated");
        report["selection"] = registry["selection"].clone();
        if group == "selected" {
            report["search"] = sources["search"].clone();
            report["selection_revision"] = sources["repositories"]["SEED"].clone();
        }
    } else if !missing.is_empty() {
        report["status"] = json!("unresolved");
    } else {
        // Only these two frozen reference paths have numerical implementations.
        let nodes = &report["nodes"];
        let value = match goal {
            "E_h" => {
                number(nodes, "m_e")? * (number(nodes, "alpha")? * number(nodes, "c")?).powi(2)
            }
            "time" => {
                let length = number(nodes, "rms_nm")? / 1e9;
                let diffusivity = number(nodes, "diffusivity_um2_per_s")? / 1e12;
                (length / diffusivity) * length / 2.
            }
            _ => return Err("no reference implementation".into()),
        };
        let result = json!({"value":value,"unit":nodes[goal]["unit"],"precision":"binary64"});
        report["status"] = json!("derived");
        report["result"] = result;
    }
    Ok(report)
}
