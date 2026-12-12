//! Resolve registered names only. Every requirement is mandatory. The ordered
//! list inside it gives alternative providers for one shared capability.
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};

type Facts = BTreeMap<String, String>;

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Lock {
    format: String,
    revision: String,
    pub sources: Vec<Source>,
    targets: Vec<Target>,
    nodes: Vec<Node>,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Source {
    pub path: String,
    pub sha256_lf: String,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Target {
    name: String,
    root: String,
    constraints: Vec<String>,
}

#[derive(Debug, Deserialize, PartialEq)]
#[serde(rename_all = "snake_case")]
enum Profile {
    Reference,
    Hypothesis,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Node {
    id: String,
    profile: Profile,
    provides: Vec<String>,
    facts: Vec<String>,
    files: Vec<String>,
    requires: Vec<Need>,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Need {
    capability: String,
    one_of: Vec<String>,
}

#[derive(Debug, Serialize)]
pub struct Step {
    pub id: String,
    pub capabilities: Vec<String>,
    pub files: Vec<String>,
    /// Actual selected dependency edges, keyed by required capability.
    pub dependencies: BTreeMap<String, String>,
}

#[derive(Debug, Serialize)]
pub struct Rejection {
    pub candidate: String,
    pub reason: String,
}

#[derive(Debug, Serialize)]
pub struct Plan {
    pub steps: Vec<Step>,
    pub facts: BTreeMap<String, String>,
    pub rejected: Vec<Rejection>,
}

#[derive(Debug, Serialize)]
pub struct Failure {
    pub error: String,
    pub rejected: Vec<Rejection>,
}

impl From<String> for Failure {
    fn from(error: String) -> Self {
        Self {
            error,
            rejected: vec![],
        }
    }
}

fn label(s: &str) -> bool {
    !s.is_empty()
        && s.len() <= 64
        && s.bytes()
            .all(|c| c.is_ascii_alphanumeric() || b"-_".contains(&c))
}

fn identity(id: &str) -> bool {
    let Some((name, version)) = id
        .strip_prefix("knowledge:HARMONY/")
        .and_then(|s| s.split_once('@'))
    else {
        return false;
    };
    label(name)
        && name.starts_with(|c: char| c.is_ascii_lowercase())
        && name
            .bytes()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'-')
        && version.split('.').count() == 3
        && version
            .split('.')
            .all(|v| v.parse::<u32>().is_ok_and(|n| n.to_string() == v))
}

fn facts(items: &[String]) -> Result<Facts, String> {
    let mut result = Facts::new();
    for item in items {
        let (key, value) = item
            .split_once('=')
            .filter(|(k, v)| label(k) && label(v))
            .ok_or_else(|| format!("invalid constraint {item}"))?;
        if result.insert(key.into(), value.into()).is_some() {
            return Err(format!("duplicate constraint {key}"));
        }
    }
    Ok(result)
}

fn unique(items: &[String]) -> bool {
    !items.is_empty() && items.iter().collect::<BTreeSet<_>>().len() == items.len()
}

type Graph<'a> = BTreeMap<&'a str, &'a Node>;

fn visit<'a>(
    graph: &Graph<'a>,
    id: &'a str,
    visiting: &mut BTreeSet<&'a str>,
    done: &mut BTreeSet<&'a str>,
) -> Result<(), String> {
    if done.contains(id) {
        return Ok(());
    }
    if !visiting.insert(id) {
        return Err(format!("derivation cycle at {id}"));
    }
    for need in &graph[id].requires {
        for option in &need.one_of {
            visit(graph, option, visiting, done)?;
        }
    }
    visiting.remove(id);
    done.insert(id);
    Ok(())
}

impl Lock {
    fn validate(&self) -> Result<Graph<'_>, String> {
        if self.format != "harmony.models/1"
            || self.revision != "0.1.0"
            || self.targets.is_empty()
            || self.nodes.is_empty()
            || self.nodes.len() > 64
            || self.nodes.iter().map(|n| n.requires.len()).sum::<usize>() > 128
        {
            return Err("unsupported or oversized registry".into());
        }
        let mut files = BTreeSet::new();
        for src in &self.sources {
            if !files.insert(&src.path)
                || src.sha256_lf.len() != 64
                || !src
                    .sha256_lf
                    .bytes()
                    .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
                || src.path.split('/').any(|p| {
                    p.is_empty()
                        || p.starts_with('.')
                        || !p
                            .bytes()
                            .all(|c| c.is_ascii_alphanumeric() || b"._-".contains(&c))
                })
            {
                return Err(format!("invalid or duplicate source {}", src.path));
            }
        }
        let mut graph = Graph::new();
        for n in &self.nodes {
            if !identity(&n.id) || graph.insert(&n.id, n).is_some() {
                return Err(format!("invalid or duplicate identity {}", n.id));
            }
            if !unique(&n.files)
                || !n.files.iter().all(|f| files.contains(f))
                || !unique(&n.provides)
                || !n.provides.iter().all(|s| label(s))
            {
                return Err(format!("invalid source or capability for {}", n.id));
            }
            facts(&n.facts)?;
        }
        let mut names = BTreeSet::new();
        for t in &self.targets {
            if !label(&t.name) || !names.insert(&t.name) || !graph.contains_key(t.root.as_str()) {
                return Err(format!("invalid target {}", t.name));
            }
            facts(&t.constraints)?;
        }
        for n in &self.nodes {
            let mut required = BTreeSet::new();
            for need in &n.requires {
                if !required.insert(&need.capability) || !unique(&need.one_of) {
                    return Err(format!("invalid requirement in {}", n.id));
                }
                for id in &need.one_of {
                    let provider = graph
                        .get(id.as_str())
                        .ok_or_else(|| format!("unresolved reference {id}"))?;
                    if !provider.provides.contains(&need.capability) {
                        return Err(format!("wrong capability {} on {id}", need.capability));
                    }
                }
            }
        }
        let mut visiting = BTreeSet::new();
        let mut done = BTreeSet::new();
        for &id in graph.keys() {
            visit(&graph, id, &mut visiting, &mut done)?;
        }
        Ok(graph)
    }

    pub fn plan(&self, name: &str, constraints: &[String]) -> Result<Plan, Failure> {
        let graph = self.validate()?;
        let target = self
            .targets
            .iter()
            .find(|t| t.name == name)
            .ok_or_else(|| format!("unknown target {name}"))?;
        let mut required = facts(&target.constraints)?;
        for (k, v) in facts(constraints)? {
            if required
                .insert(k.clone(), v.clone())
                .is_some_and(|old| old != v)
            {
                return Err(format!("target contradicts {k}={v}").into());
            }
        }
        let mut search = Search {
            graph,
            required,
            rejected: vec![],
            remaining: 1024,
        };
        let root = search.graph[target.root.as_str()];
        let mut state = State::default();
        if let Err(error) = state.add(root, &search.required) {
            return Err(error.into());
        }
        let state = match search.solve(state) {
            Ok(state) => state,
            Err(error) => {
                return Err(Failure {
                    error,
                    rejected: search.rejected,
                });
            }
        };
        let mut steps = vec![];
        state.emit(root, &mut steps);
        Ok(Plan {
            steps,
            facts: state.actual,
            rejected: search.rejected,
        })
    }
}

#[derive(Default, Clone)]
struct State<'a> {
    pending: Vec<&'a Need>,
    versions: BTreeMap<&'a str, &'a str>,
    selected: BTreeMap<&'a str, &'a Node>,
    actual: Facts,
}

impl<'a> State<'a> {
    fn add(&mut self, node: &'a Node, required: &Facts) -> Result<(), String> {
        if node.profile != Profile::Reference {
            return Err(format!("hypothesis disabled: {}", node.id));
        }
        let (name, version) = node.id.split_once('@').expect("validated identity");
        if let Some(old) = self.versions.insert(name, version) {
            if old != version {
                return Err(format!("version conflict for {name}: {old} vs {version}"));
            }
            return Ok(());
        }
        for (key, value) in facts(&node.facts)? {
            if let Some(old) = required.get(&key).or_else(|| self.actual.get(&key))
                && old != &value
            {
                return Err(format!(
                    "constraint conflict: {key}={value}, expected {old}"
                ));
            }
            self.actual.insert(key, value);
        }
        self.pending.extend(node.requires.iter().rev());
        Ok(())
    }

    fn emit(&self, node: &'a Node, out: &mut Vec<Step>) {
        if out.iter().any(|s| s.id == node.id) {
            return;
        }
        let mut dependencies = BTreeMap::new();
        for need in &node.requires {
            let provider = self.selected[need.capability.as_str()];
            self.emit(provider, out);
            dependencies.insert(need.capability.clone(), provider.id.clone());
        }
        out.push(Step {
            id: node.id.clone(),
            files: node.files.clone(),
            capabilities: node.provides.clone(),
            dependencies,
        });
    }
}

struct Search<'a> {
    graph: Graph<'a>,
    required: Facts,
    rejected: Vec<Rejection>,
    remaining: usize,
}

impl<'a> Search<'a> {
    /// Each trial includes all later requirements. A locally valid first
    /// choice can fail when a later consumer constrains a shared dependency.
    fn solve(&mut self, mut state: State<'a>) -> Result<State<'a>, String> {
        let Some(need) = state.pending.pop() else {
            for (key, value) in &self.required {
                if state.actual.get(key) != Some(value) {
                    return Err(format!("unverified constraint {key}={value}"));
                }
            }
            return Ok(state);
        };
        if let Some(chosen) = state.selected.get(need.capability.as_str()) {
            if !need.one_of.contains(&chosen.id) {
                return Err(format!("incompatible shared provider {}", chosen.id));
            }
            return self.solve(state);
        }
        for id in &need.one_of {
            if self.remaining == 0 {
                return Err("resolution budget exhausted".into());
            }
            self.remaining -= 1;
            let mut trial = state.clone();
            let candidate = self.graph[id.as_str()];
            trial.selected.insert(&need.capability, candidate);
            match trial
                .add(candidate, &self.required)
                .and_then(|()| self.solve(trial))
            {
                Ok(plan) => return Ok(plan),
                Err(reason) => self.rejected.push(Rejection {
                    candidate: id.clone(),
                    reason,
                }),
            }
        }
        if self.remaining == 0 {
            return Err("resolution budget exhausted".into());
        }
        Err(format!("no eligible provider for {}", need.capability))
    }
}
