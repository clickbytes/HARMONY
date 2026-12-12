# EI-0001 · What can total A predict when the split is hidden?

G04.04, graph 0.2-proposed. 12 December 2026 at 22:25 UTC. HARMONY main `8c6e889627409f9ea997e17d275492353b9d0441`, tree `0bd754f70205239fefa5128e7f07d51b7d29004c`. Sole writer Codex (/root). /root/review_scope verified the three-path amendment from `7f43e4cfeebd95bb5e1ee5dd4fefa5a839db6cf8118c07ce5820001e12a4c8f1`, prerequisites and disclosure boundary. Local lease for research/ecosystem/EI-0001, knowledge/scale/reduction-pair and research/replay-index.json plus preflight, evidence, status, handoff and review. End at independent review, blocker or 23:40 UTC. Two offline Cargo jobs, CPU only, 120 s and 2 GiB sampled process tree per command. No upstream writes or transmission.

## Fixed question and linked alternatives

Reproduce the known [HARMONY counterexample](../../../docs/GAP_EXAMPLE.md) and its unchanged [tutorial-1 snapshot](../../../docs/spec/feedback/gap-0001.json). Its qualified ID remains example:HARMONY/GAP-0001. It is local-only, triaged and excluded from live referrals and study counts. The new local assessment uses research:HARMONY/EI-0001, with separate evaluations **P** for the pooled point, **I** for an interval and **M** for an assumed bounded measurement. No external reply is asserted. Preserve the immutable example, original assumptions and threshold throughout. This is a replay and mathematical exercise, neither a novel observation nor a test of H2 across unseen families.

Two isolated cells undergo irreversible first-order conversion A → B. Total A initially equals 1 mol and B equals zero. The accessible parameters for P and I are only those totals, the known rates 1 and 3 s⁻¹, and time 1 s. The slow fraction f is anywhere in [0,1]. No transport, noise, coupling, memory or hidden preparation label. Treat the [first-order integrated law](https://openstax.org/books/chemistry-2e/pages/12-4-integrated-rate-laws) as the exact model assumption, using fixed individual volumes. At time 1 s total A in mol is f exp(−1) + (1−f) exp(−3).

- P requires one absolute point error ≤ 0.01 mol uniformly. Check the original f = 0, 1/2, 1 and the full continuum by affine extrema. Bound the unavoidable error below by half the endpoint separation. Require disjoint acceptance bands and midpoint attainment for the unequal rates, with the opposite result when both rates are 1 s⁻¹. A failed implementation alone cannot exclude every deterministic estimator.
- I replaces the output with a closed enclosure. Require both analytical endpoints enclosed outward with ≤ 3e−15 mol excess on each side and inclusion of all intermediate values by monotonicity. Do not count this as meeting P.
- M adds the slow fraction reading g with declared absolute error δ. Intersect [g−δ,g+δ] with [0,1]. Check g = 0.5 for δ = 0, 0.03 and 0.04. Require a feasible point for the first two, exclude the last using the same 0.01 mol threshold. Verify clipping near each boundary and the two consecutive integer parts-per-million radii bracketing the exact critical value. No measured split is provided. Test gaps in input, unit changes and out-of-range observations as refusals.

## Independent tests and reuse

1. Reuse the G04.01 Rust tutorial hash checks and ordering of inputs, then the original HARMONY exchange function separately for each cell. The interval construction uses integer arithmetic outside that function. At rates 1 and 3, bound exp(−k) by the odd and even Taylor sums through orders 31 and 32. The tail decreases after the initial terms, so the [alternating series remainder](https://openstax.org/books/calculus-volume-2/pages/5-5-alternating-series) gives strictly ordered bounds. Round endpoints outward to integer femtomoles. Enclose interpolation with integer weights in millionths. Return a decision only from proven bounds. Retain the unresolved case if rounding straddles the target. No floating-point percentage inferred from a missing argument.
2. Compare with at least 80-digit independent exponential values and rational series checks. On a deterministic grid f = j/1000 for j = 0…1000 in both regimes check A, B and each balance within 1e−12 mol. Verify the three archived preparations separately. The sharp lower bound must match tutorial-1 within 1e−12 mol. Check equal-rate collapse, reversed endpoints, midpoint misuse, omission of inputs, changed source bytes, wrong units, an invented split and the claim that a finer grid recovers missing information. Check every allowed integer reading radius at the central reading against the analytic decision boundary. Report the cost and actual scope, retaining all failed attempts.
3. For the information test, compare the kernel of the total operator [1,1] with the target row and with an independent split observation. Use the exact witness (1,−1). Check numerical ranks separately with a declared relative cutoff 1e−12 via NumPy. [MIT linear algebra, lecture 6](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/resources/lecture-6-column-space-and-nullspace/) gives the nullspace background. A numerical rank alone does not establish global identifiability.
4. Save explicit local routing decisions by capability, inspect pinned work, distinguish a HARMONY answer from partner work, and replay the unchanged original after the linked alternatives. Preserve point failure, separately verified alternatives, affected inputs and consumer status in the replay index. No external proposal, issue or release. Check that the G04.02 exporter continues to refuse the example. Independent reviewers /root/review_baseline and /root/review_numeric.

## Partner inspection

- [FRACTALS](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) proposes additive restriction and conditional reconstruction. Its R00 is a plan. The exact local HEAD has no operational bridge for this test.
- [PRISM](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/docs/MATHEMATICS.md) distinguishes algebraic null directions from numerical rank and observability. Its pinned local R01 Python implementation uses a different dimensionless problem. Keep the distinction, derive the two-cell witness locally. The source inventory records unknown licence for these two projects. No source was copied or executed.
- [MATTER](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/docs/SEMANTICS.md) explicitly discusses the same lower-bound argument. Its local head matches the pin. This is shared prior reasoning. [SEED-G](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/docs/DATA_MODEL.md) distinguishes quantities, conditions and observations. Its local head is `e2963985e8cf8a0b15367b091dbdf57c8767543b`. Read the existing earlier pin. No change to source pins. Retain explicit hidden-input and applicability ledgers here. Neither adapter is an independent physical oracle.

## Source digests

HARMONY, SHA-256 LF.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
71acf21e96066b1d166feb5cc0fab303f835bbb0b801ba8deefa0361a328f26f  research/task-state.json
3f0ca9992411dd119cdb88bcf70d1e0eee3e571ed36825a8edfe953b96d9b4b4  research/authority.json
0fba088b40c0afce53bdc8bd7a284b9c87eef35d7ed6f5ca79cd3f3c9f436845  research/reviews/G03.06.md
4f2d018964bfce8a54d03b4f7e2ba023d55bec3ce5e727e08b22c8391ff3f103  research/reviews/G04.02.md
1e40042cb505aeeb8e5de71af6e13809d4a2775076a284b6d22fc9710a0395cc  research/reviews/G04.03.md
c0ede685d95717891b9d5cc9c3f5548fefcf0bc0d2f52ed99bd71f4e04433a93  docs/GAP_EXAMPLE.md
96c4dde20fe642d6982da30891873e5674e71f4abd14ff07cbe1e08783de1e05  docs/SCOPE.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
8c39a5de680f84aa74e940845cde9831b58afc24ddd02c979c6afe4a61216a0b  docs/RESEARCH_INTERFACE.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
e374b119cd73dc3780ad099e4edcef8339929ef16df12b9e2ee1d458ea28fa59  docs/EXCHANGE.md
f2027bea3bcf93fdd55fc9568590dd5553d354b1979c8c379d96c2ed14ac9a49  docs/spec/feedback/gap-0001.json
3f5770423c2a7f6bc3f0b1cbcea3bf274d2c0dca07661c99bbb97e52a3be42cc  docs/spec/feedback/gap-v1.schema.json
aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473  docs/spec/feedback/capabilities.json
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
d24216d213e2118d193e64d8047691bea9be8dd369babf00a4abbffdc3b00a4a  tools/packet.py
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
823ec5e3dd55133a7499254f7ba413c034d3e4e8e40f8f18eec4d9499b262596  src/lib.rs
348829910e6872d5102b4237a4dc2a6bb3633f96ae4753a81e41fa4120ea2471  crates/harmony-research/src/tutorial.rs
d48ac6ad6da7093376fc18eb41c1900dfa4e7fa0767e7af26e10e5d286d28608  crates/harmony-observe/src/lib.rs
5484edf8d1c7d554df38a595ceb6f8c4a389cc4b026e6dd44dbfbff41cd40e82  research/uncertainty.md
b7593c1a9311bb79f3433b7f8c9624c8ba2b6758a006ae3db9f262ee5220c77a  adapters/matter/__init__.py
b862dfe66ccd66009025c9ba5815aaae8d59bb3112e55286d953746daf5ef51a  adapters/seed_g/__init__.py
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
```

Inspected upstream paths, SHA-256 of Git blob contents at the revisions linked above.

```text
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
fc6837ce3a46a35b262f4e77bf77ed8eae6b92185c5a3ab149c5cae6baec8831  FRACTALS/HYPOTHESIS.md
be87ac2a782f339913a8dcba0a793b02d3c1158d0bf59141134352cfcb393e5e  FRACTALS/README.md
4d0f49c4dcbb2f0e766e139b38add4dab617a58abeeb19de754c92d40241a6c3  FRACTALS/docs/RESEARCH_PROTOCOL.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
a40598d9dd6e5aee49f62a37af49c8b9bba94edb10e4094510b83d599abd3bd4  FRACTALS/STATUS.md
fe9f5fce9444b6d0f22e04c80200eb9f2941732d59ee4d9b4845159710ac8bc8  FRACTALS/experiments/R00/PLAN.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
164c802cec2bd9d696e0cba70e8ba171ea008a0398ae27ecb7a63007e02ae12b  PRISM/AGENTS.md
cb929492c6c5c449931ed36383a7371b32809f28204e8b163f2b21d25395b695  PRISM/HYPOTHESIS.md
29b4e5606868bc1ac7dac422fd6a364aa11505deb485365f8876d410755599a0  PRISM/README.md
28b67a1c5b0ac62123159fd9629e5811f901f4666bbb82478dc442084358ce3f  PRISM/docs/RESEARCH_PROTOCOL.md
89dec177b722affb69feb5edfbaa3b77780b75585a656da19bc2c95a7ae56c15  PRISM/research/R01-qcd/analytic.py
535e0cf186db89611991c6c06947a3a66dfb1a598a5c069366dab4bae93854d5  PRISM/STATUS.md
4a5302b7c7d9f15594caa785d17529d6ce0c9d49a4801b2047f3104d32827537  PRISM/ROADMAP.md
52f2da1ee1415684739634d9515b0d05482744600b0da09e19176b7b3583c2d4  PRISM/docs/MATHEMATICS.md
26d12206e3a697303c883b8c2c4f8ac815c48c7e9c068f22a9e233889a71f0a1  PRISM/research/R01-qcd/FREEZE.md
d816f976c7363bf5a1db364c57b322d655017588abf79d72ac1b047132f71774  MATTER/AGENTS.md
6f4b446231726798da8bd5668252fd80c2296faa9ac1e60210210bc38520942d  MATTER/docs/SEMANTICS.md
f38d16b2b29a7be8d66a7ccd046ede461295fab9d4582797604f8b6a7e63c7ca  MATTER/REUSE.toml
3b1bfdd42ca44c3f57bbc5ceafd3a0c3dd3dea30a485cfde579ff69c33cc2df2  SEED-G/AGENTS.md
2b54321f746f7f4323c27809038eb0f96b210e0d5906d856ee51f5fa23bb420d  SEED-G/docs/DATA_MODEL.md
2e2a7455e4476323d883c60755ed5467cf70c80ed1f663f9c1530acfd80520a7  SEED-G/src/seed_g/graph.py
65641e4d51e4cf8ef5c1c576ed370ce5a2e3eff4d6238c3c93dff05dfef6144a  SEED-G/REUSE.toml
```
