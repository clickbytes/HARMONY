# G02.06 · Can a typed graph declare all the inputs to a real calculation?

## Reservation

12 December 2026 at 21:35 UTC. Sole writer Codex (/root), clean HARMONY main `126b126e5f7b347bd61b4aafe741d32758407ff2`, tree `1e341e0e833cc3225092df07b201efc586af143f`, graph 0.2-proposed. Stop at independent review, a blocker or 23:00 UTC. Limit implementation to adapters/seed_g, tests/seed_g and research/interop/seed-g.md with local preflight, protocol, evidence, status and handoff. /root/review_scope checked prerequisites and map change from `b0c992f9fc49b36063c7de3dc92c2a3ce16dc4c58ddc392bd650575e9a8e397a`. No partner edits or release actions, registry promotion, hypothesis changes or external requests.

## Source decisions

Use [SEED-G](https://github.com/clickbytes/SEED-G/tree/c0584e7f0e127f667127c2bdbb1712d8582d86e6) at the existing REFERENCES pin. Its local head `e2963985e8cf8a0b15367b091dbdf57c8767543b` also has the same schema, loader, graph fixtures, data model and license files. No pin change. Inspect its operating rules and domain documents. The [R01 plan](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/experiments/R01/PLAN.md) treats the two public cases as known instrument fixtures. This comparison belongs to HARMONY only. Use the actual CC0-1.0 [loader](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/src/seed_g/graph.py) and schema, not a second implementation of native policy. Retain the selected source files and licenses locally with exact pin and hash, separate from HARMONY logic. Import only reviewed static application code. No code, paths, external references or URLs from submitted documents are run or fetched.

The [knowledge contract](../../docs/KNOWLEDGE_CONTRACT.md) and [resolver](../../registry/models.lock.json) require typed inputs and immutable evidence. A valid graph is an intake record. It has no authority to alter the resolver. Preserve source, context, scientific role, original verification metadata and the distinction between an equation, a numerical realization and an observation.

Checked [Feynman II.12, equations 12.20–22](https://www.feynmanlectures.caltech.edu/II_12.html) for the flux and balance relation and [I.23, equation 23.17 and table 23-1](https://www.feynmanlectures.caltech.edu/I_23.html) for the unforced, undamped equation correspondence. No microscopic model is needed. The [UCSD free diffusion notes, section 1.1](https://neurophysics.ucsd.edu/courses/physics_171/Diffusion%20text%20and%20graphics.pdf) give the one-coordinate mean square displacement. Use that additional relation explicitly. An RMS displacement is a statistic, not a first-passage distance. The spring uses the existing [velocity Verlet implementation](../../knowledge/models/mechanics/src/lib.rs) and [G03.04 assumptions](families.md).

## Fixed controls

1. Round-trip both native documents through a distinct HARMONY representation and back with zero differences in parsed JSON fields, values or array order. Allow formatting and object key order to change. Check output with the pinned validator and independent Draft 2020-12 schema engine. Report lexical loss, unsupported scientific inferences, unbound values and absence of empirical admission. Preserve all four node types, five quantity roles and nine relation kinds. Exercise missing types on explicitly synthetic structural controls. A graph may contain dynamic coupling cycles. It cannot certify a circular derivation. Reject duplicate keys, unknown references, inappropriate quantities, invalid identifiers and tampered interchange forms. Bound input, depth and result size. Never evaluate expressions.
2. Require graph identity, the appropriate context and all independently given premises. Resolve the specific diffusion relation only on the reviewed content. Require the exact continuity and Fick laws together with constant positive diffusivity, smooth fields and no sources. Check all 32 premise subsets, including the empty set. Exactly one must qualify. A missing premise cannot be supplied by an incidence edge. Resolve the conditional equation only, without inferring a field solution. Unreviewed content may round-trip as inert data. It cannot authorize calculations, including after relabeling, adding a mapping, changing units or omitting a condition. Refuse analogy, correlation, hypothesis and all other non-derivation roles as proof. Keep all oscillator mappings, including stiffness to reciprocal capacitance. No derivation of the spring law from variables or of an electrical state from a mechanical one.
3. Produce an explicit, checkable input ledger for each fixed decoder. Distinguish graph declarations from supplied values, local assumptions, unit conversions, numerical choices, rules and outputs. The graph supplies no numerical parameters. Refuse missing, duplicated, extra, wrongly typed or dimensionally mismatched requests and incompatible context or content. Unknown data never become zero. Compare declared inputs with the actual call signatures of the trusted libraries via a small offline Rust test driver calling those libraries. Perturb each numeric field and check the response or observation grid. Keep expressions inert in both the adapter and the test driver.
4. Synthetic one-coordinate free diffusion. Use 2000 nm and 1000 µm²/s with the [existing static decoder](../../knowledge/decoders/reference/src/lib.rs). Compare to t = L²/(2D) at 70 or more decimal digits, absolute tolerance 1e−14 s on the baseline and relative tolerance 5e−15 on nonzero perturbations. Zero length returns zero. Require explicit conditions on displacement, drift, domain and moment relation. No density field, guessed diffusivity or empirical result.
5. The mechanical spring uses the displacement fixture, an externally supplied equation and ideal-spring condition. Match the actual G03.04 family executable at 256 steps/s on the baseline. Compare synchronized endpoint position, velocity, energy and step count between the driver and family CLI for each perturbation. Require identical binary64 values in this build. Recheck the two G03.04 numerical controls at their original scope. No transfer of fixture accuracy tolerances to other inputs.
6. Locked offline CPU, two Cargo jobs, 120 s and 2 GiB sampled tree memory per command. Use the graph adapter and review in English, preserve all failures and produce source, loss report, controls, independent review and reproduction instructions. No validity beyond engineering.

## Input digests

HARMONY LF SHA-256, including the three new requests frozen before adapter evaluation.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
b4c1f4c146f445effb99bbe737c5d7905bf573012b694b795f7754a19eefe69f  research/task-state.json
20e4ec3d95c6aa05014007ed271e7b39ece98604469f32f4792bfc607d0483f2  research/authority.json
153a65377cb16f98b7c1a700ba30bc5cbaf8c5a8fe1e0e2b28ad9f552fb3f13c  research/reviews/G02.04.md
3be2c53183ab06affb7afba476f60d47ca6dfe49506e0dcc78636fe56ffb2568  research/reviews/G02.05.md
dccf71c009bd3850a6b77cf0c1ed37a9215dfc330124f36626e3740861ab6bc2  research/reviews/G03.04.md
7f3c6a585458aa729be50b98f810f570b1e212a1ba0be666d0ca7758ca188f9f  research/protocols/decoder-reference.md
3e122f4b471f0331211a0ba3ec62ae26fa585b46b473804ef878b1416adb2043  research/protocols/families.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
d945e623762d82f93e7bd7fbc0492c7b46a686f630b38b7b81d6193e91326567  knowledge/decoders/reference/src/main.rs
c3c948142ac336e71b394df766f04e843d73a1750a6a99d9aa907e206dd018bf  knowledge/decoders/reference/audit.py
bc3e313b1cab28e41119396547ecb9de33248ac503c10533ee09a37f22eba490  knowledge/models/mechanics/src/lib.rs
eb6810d4f1207e5ee33d2268cbe1d6af753ad9e16d96cec9ef873d94ff288c3e  knowledge/models/mechanics/displaced.json
9c426b1e818f1b352a27b2212b99f6ea177dbc0c52496f0392aabcfb03da6205  knowledge/models/mechanics/moving.json
22359a14fbeeb43482706b15b6a726d6ef3955a6656f8c876b67efbb725db803  tests/families/src/main.rs
0d36f4773dc754c016c029fbfe0981b5b12559d3299c878bbdea3af6e2e440af  sdk/decoder/README.md
808eb48502bc3d446baffe60ce29e87cfe2ddb528f99e17b35b68b86d6419a80  adapters/seed_g/examples/diffusion.json
c008decf00c7c7a915d1491f147b6aa4ff448e8a0265451974dd454ebe01581f  adapters/seed_g/examples/spring.json
d055de107c9a595cd2c235623a8f4fed6d9e0369a50c85888cd0bfcbff57efc5  adapters/seed_g/examples/derive.json
```

SEED-G Git blob contents at `c0584e7f0e127f667127c2bdbb1712d8582d86e6`, SHA-256.

```text
3b1bfdd42ca44c3f57bbc5ceafd3a0c3dd3dea30a485cfde579ff69c33cc2df2  AGENTS.md
65641e4d51e4cf8ef5c1c576ed370ce5a2e3eff4d6238c3c93dff05dfef6144a  REUSE.toml
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  LICENSE
df7740c6543089ae4d5f7ef17775bb9157115771663519a228053d58c16c7eef  schemas/graph.schema.json
8993be987f15f25ff3cb060d1f9bfae283d78551fcb22ec3a7b2d94e4e0f5995  data/graphs/diffusion.json
ad814bc9e05a2266974961beabaa3f811e4136c41759444fd8b3a7159ba03f28  data/graphs/oscillators.json
2e2a7455e4476323d883c60755ed5467cf70c80ed1f663f9c1530acfd80520a7  src/seed_g/graph.py
4e36622522a886f5bbf3cf94e0169b065b47d62a3549a5ee1fc7a96b6dc17b7b  tests/test_graph.py
d0f178b661bce8b3935621a7e97c821ea8692cb833c6b097ff2cfe6c9fc63f84  HYPOTHESIS.md
a61afef3530447cdae30f8848a70c84563ad8b90af6b4bcf8c4bb7215b698d85  README.md
0dff90575217ef35a5410c76fc7a70c682fac54df21d168ebe09dc8a472baa26  pyproject.toml
0c7c9a6fc2a6814be3e5e93166bf5618a20000764ac43d97e4f94d2db7b964c9  graph.py
a9c2f0bb499b87e1bc00296414d97b1b2a2f881f94204e55ec22a836cc0e6bc0  build/BRIEF.md
2b54321f746f7f4323c27809038eb0f96b210e0d5906d856ee51f5fa23bb420d  docs/DATA_MODEL.md
bdaaa57cd97d2a2e019b15f26a614cee064f434cc828e314c2bf16ab98a4b7e6  docs/PROBLEM.md
b4a0aefebbed0d500a0fbf361c4ab4c883208d95266d7d8393d79f30da1eb507  docs/RESEARCH_PROTOCOL.md
127e2cf478c6ed7ee1c8479daeeb9ef3700f96b3fc81ad16b52f65ffa0616fed  experiments/R01/PLAN.md
c04331dfc05aae88cfd326714b2348ab9d8ccddb08927ed68104a186c78ea729  src/seed_g/__init__.py
```
