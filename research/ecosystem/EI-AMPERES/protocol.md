# EI-AMPERES v1 · G07.03 · GAP-0004

13 December 2026 UTC. HARMONY main 8a31634aa84133e46442574e52a7cdbdd8f70f3d, tree d9c3c4ce249c01beffc5f1f206079bf0ac47746b, graph 0.2-proposed. Writer /root holds the local lease from scope reservation until independent disposition or resource stop. Scope /root/review_scope, science /root/review_numeric, implementation /root/review_baseline. Work within EI-AMPERES, research/results/battery.md, local evidence, scope, review, iteration and ledger/handoff. Reserve research:HARMONY/GAP-0004 and research:HARMONY/EI-AMPERES version 1 locally. G07.02 and G04.05 accepted for engineering. Preserve the prior graph, catalogs, thresholds, models, measurements and reviews.

## Decision and competing explanations

Can the available measurements resolve whether the 9 W, 3 V result meets the **sampled volume-mean temperature** objective under the G07.02 boundary? The highest model scenario, rounded outward to mK, leaves 26 mK. The model is sensitive to represented electrical losses. Potential causes of disagreement include thermal observation mismatch, preparation, boundary, load, unresolved model physics, integration and implementation. An unknown offset is not zero. No certified physical design or evidence of new physics follows.

Use the published [G07.02 protocol](../../experiments/R-CELL-SEARCH/protocol.md), exact forecast, scoring code, 48 held-out runs and independent review. Reproduce the conditional choice from all 12 held-out policies. Verify the finer and coarser SPMe observations, 300 s timing and endpoint, compare with the resolution and 1 s checks in the review. Reuse the primary model and all original controls without changing the registered estimates.

## Evidence review

Before freezing, inspected [Zenodo v1](SOURCES.md) metadata, file bytes for identity, column labels and mode/step group counts. Three downloads to external scratch verified the publisher MD5 values, with 0.496, 0.531 and 0.456 s per fetch. The publisher describes three M50 cells under constant current. These measurements come from the research programme that supplied the parameterization. They provide a useful negative control for matching and limited context for the G07.01 fixed-current comparison. Their common lineage precludes independent validation here. [Distributed thermal estimation](https://pure.coventry.ac.uk/ws/portalfiles/portal/94810489/Amietszajew2024VoR.pdf) distinguishes core and surface observations on M50T cells. Different cell and observables. AMPERES 3c70de41f113b75216e6a784890a46d7c20329a7 and PRISM 0e1f9429df6359a77e59238c7598cd3512f067af are read-only sources. The former's 15 W fixed approximation, different reference envelope and earlier recalibration result cannot answer this question. No matching independent trace identified in the inspected sources. Do not infer universal unavailability.

1. Read the three CSV files only after verifying exact SHA-256. Retain all discharge groups, count, extrema of V, absolute I, VI in W, cell surface and chamber °C and power deviation from 9 W. Identify by mode D and contiguous step. Report whether every recorded VI in a group meets the original numerical load tolerance of 1e−5 W. This diagnostic is deliberately strict. A real record needs a specified load and propagated uncertainty, even when its sampled powers agree. Independent exclusion reasons include wrong prescribed drive, missing volume-mean observation operator and shared data lineage.
2. As a secondary mismatch control, select step 7 for nominal 0.5 A and step 17 for nominal 5 A based on discharge order and source schedule. Require recorded currents within 2% of nominal before attaching a comparison. Retain any invalid group and its reason. From step time in seconds, linearly interpolate only between bracketing observations at 300, 600, 900 and 1200 s. Compare voltage with fine 80-shell SPM at those times in G07.01. Report signed differences, mean absolute and maximum absolute differences. Record the first descending measured 3 V bracket, linear crossing estimate and signed timing offset against the model event when present. No endpoint extrapolation, refit, accuracy pass, temperature equivalence or physical validation. Check arithmetic independently within 1e−8 V, 1e−7 W and 1e−5 s. Preserve signed negative differences.
3. Require a qualification candidate to have matched M50 identity, matched initial state and heat transfer boundary, traceable independent provenance and explicit rights, calibrated terminal voltage, current, load and clock through first cutoff, integrated Wh, synchronized temperature and chamber records, and a reviewed transfer from actual sensors to a volume-mean time series with joint uncertainty. Keep surface, core and volume observables distinct. A submitted archive could only advance to independent review. Check originals and controls on any future pin change. A response must explain preparation, losses, observation support and uncertainty before it can affect the decision.
4. Conditional arithmetic in integer mK. For an interval [L,U] enclosing the original sampled maximum, U ≤ 303150 supports the temperature screen, L > 303150 excludes it, overlap remains unresolved. Missing mapping yields unknown. Require exact agreement at equality and adjacent mK. Simulate an additive upward allowance from 0 to 2000 mK on all **modeled** upper temperatures, one mK at a time. Recompute the same ordering and controls. This sweep tests sensitivity, without estimating error or substituting for evidence. Construct two observationally indistinguishable states with different volume means at one identical boundary reading. Mark this an identifiability witness only.
5. Produce two typed gap events through triage and a separately reviewed local grant set, a bounded local validation request to AMPERES with PRISM advising, a candidate quarantine and replay dependencies. Reuse G04.01 replay, reject changed, incomplete and unauthorized ledgers. Keep local-only disclosure, zero transmission, no proposal/decision and no physical qualification. The G04.05 global snapshot predates G07.02. Check that snapshot and explicitly track new study pins locally, without pretending the global command covers them. Test source withdrawal, wrong duty, false qualification, malformed state, altered request and invalid uncertainty. No automatic external packet, partner contact, experiment or pin updates.

## Stop and outputs

Retain a data gap even after numerical success. No accepted response expected in this iteration. Produce Rust conditional screening and ledger replay, an attributed reduced observation table with offline verification, source transformation in Python, evidence and independent review. Two Cargo jobs, CPU only, 120 s process-tree limit per check, 2400 cumulative writer check seconds, stop if sampled tree RSS exceeds 4 GiB, unresolved provenance or numerical failure, or independent disposition. Check program errors separately from data absence. Recorded input hashes below use LF SHA-256 except the raw CSV pins in SOURCES.md. Partner paths refer to their respective git revisions.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
cc632724e53e57ec9282e057bcc832dfd5569df2f9bab1e543efa80202646be3  docs/MASTER_GRAPH_PLAN.md
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
8c39a5de680f84aa74e940845cde9831b58afc24ddd02c979c6afe4a61216a0b  docs/RESEARCH_INTERFACE.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473  docs/spec/feedback/capabilities.json
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
6ef6feed179047989d2c04662058ea77c77749df286aa9a6dd8c786c9c8f07a9  registry/consumers.json
9e989bebbe4ca19c97e4bf18a25bda645aa5b678b9ba8d13cfd27dff6b2aee6d  crates/harmony-research/impact/src/lib.rs
2037601e079c6bdee04fd0e422ef9cf7553761d241910aabf23a8456c0bf6b9e  crates/harmony-research/impact/README.md
46a152325655b2e22d1db15c24c273946af93e6d5d1221bfa8f320e9c1360349  schemas/gap/event-v1.schema.json
b181cd6c32ab60e682dbd4d515a1c0ae73f67cb38f6b0526686788dbb29434d1  schemas/gap/README.md
b64d1ab8dea04f26f83a109add219ea51cf2d8c04f86b0b957c044499dcabd9a  crates/harmony-research/src/lib.rs
ea24080883bfb21e91217254dc551cdd51e4d1e6491c173de28abfbe0ba66a8d  crates/harmony-research/src/record.rs
54c97c33bc69c6b1afd1612fae4159c9cd484b415488e0d2ec61fbab51d10057  crates/harmony-research/src/evidence.rs
ca3f2e3f5461536af70f12e13ba5ca2ecaf3c1bb48cd08c8bd6344093f7504d1  crates/harmony-research/src/journal.rs
348829910e6872d5102b4237a4dc2a6bb3633f96ae4753a81e41fa4120ea2471  crates/harmony-research/src/tutorial.rs
a08e304077fdd577110b0535f00dca842ce97c7fc708e67b57a7759daedc9289  crates/harmony-research/Cargo.toml
9622c27c426a89a4df7226c9731a502042647f82cc91d33ead492dc775d9c35f  research/gaps/catalog.json
194ef6336d4d25fe122c946c071ab34c92d61c4d47504d89b80031d89dde1b2c  research/reviews/G04.01.md
f28e4a2c5c551dfe48d1384d7c9f33cd3d73f93cc5a264ab37a985c9bfbda49c  research/reviews/G04.05.md
c4ed29c0ce0a358249daa9f3e8935d4dd8a8ef02e97033d477c1a4f5d227e7a1  research/reviews/G07.01.md
5ad44e4c24a809d1c8b2f4c0f105ed882889e2e5651fbd581003e28bb13217c2  research/reviews/G07.02.md
4319e0f4f3d201dedcff57e3c4de7b6ed3b8cae29cb258cca7c9a4c900acbe22  research/ecosystem/EI-0001/routing.json
e1983d969b4588e5158b9252891bc46b5000e7177ed6b226da207ffd0846d0ae  research/evidence/G07.01/pybamm.json
4e20f94579b20de16a0df0948f70b8b87497ca05ee93e38e987a0a8f679833b7  research/evidence/G07.01/audit.json
690ee35426c30b2dc34811c4de4025e56a0fa3d487105becd995ca1767dfc96a  applications/amperes/design/Cargo.lock
6f18f2b476d8a2cb2ab599eddda8b44e4594c9f4d009621c0d89d16de38132dc  applications/amperes/design/Cargo.toml
94fd49adf103bb892dfd714b4c103770e8453f67e1555399a08a522000aac16c  applications/amperes/design/envelope.json
fe185b8ce21d4e9e474147a25b28fcd521674bd201abd7b4ac3c03066b5d84a0  applications/amperes/design/src/bin/forecast.rs
2be2b3520a8647625f177b9cf2506d574e92d2e8c5f3b73a9fb06ff58dd105c2  applications/amperes/design/src/lib.rs
6b7e5a03499c8958da2592e1f9e30ae9605011d6a9810b6a90c40724fe2fc7eb  research/evidence/G07.02/development.json
9edfc14488d02803d87981a6e580b264db9c8612652f4f5f8cf7c438f2e887ac  research/evidence/G07.02/forecast.json
9b5a4e0a15a2f90e08d890c4cbd86cba1c95b83ff594af1b80088f09cd78f456  research/experiments/R-CELL-SEARCH/check.py
5a5ed8ecef389715c44669750fb9bc2d2472ad492348ab976a4cb2df4f28a3c5  research/experiments/R-CELL-SEARCH/forecast-lock.json
d0e4f3f831c7cfd98bb71857f24a1a35d4e79dc7fb6089cc434ae6885012cc59  research/experiments/R-CELL-SEARCH/live.py
75aac925950458199c0eb41e6cf3f35dad3b93890e86a46342bd4b4c9ec0fe84  research/experiments/R-CELL-SEARCH/prediction.md
cde17af73a054efef9e0f6846149156139042bb7a01442cea20ce71cc5d124b4  research/experiments/R-CELL-SEARCH/protocol.md
e1c84dcaf0b08095e9853fdafcf9a0516459b4849ffae791ba68b2895ec81acf  research/experiments/R-CELL-SEARCH/spme-files.json
e4074209f1968db51028477d0839e23a26b5f883fc91fd1dc4280d4e44c2e4cc  applications/amperes/design/README.md
4c04893d6d5235de9f60ad57ff8572356f33b3c3db519b8ecb8ced2440086d89  applications/amperes/design/src/bin/direct.rs
439f0e404e6201efac634a70a6e19c330c57fd7e0f5feb7edd2095c5ba2ac817  research/evidence/G07.02/evaluation/holdout.json
1ff9e3f2d5a97cb21042fba1598e2542e5d00a9ada0f1cca082e0c3d0e751fea  research/evidence/G07.02/evaluation/score.json
47dda79f30dd0d75ae271f33d77eb899c2a7bd19ffcd4d8bf50e75d6812fd738  research/experiments/R-CELL-SEARCH/README.md
ff7251635dee16e0adbe56fb75f065a0b83ee7278f0ac1fa39dec8e73d258286  research/experiments/R-CELL-SEARCH/browser.py
aa9fdb7d473d86b87ce86926363d964711e926d90e409d00f887a052f0508935  research/experiments/R-CELL-SEARCH/score.py
0e235eff62e72f9946b900fb4d3bdeed7e53eec34486fa213bcabf6bcd121d67  research/ecosystem/EI-AMPERES/SOURCES.md
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
d038844e3e5c7921c9644d741d71c599047b4392ceea36e4ea38c6339046d589  AMPERES/docs/BENCHMARK.md
c0bb84242ec85b3edb3336817832ababbd85a9bd8465449850c4117516189b94  AMPERES/docs/MATERIALS_ECONOMICS.md
500fc09cc7ee516c29e1e58850935d8de7fca286f0f5c13533268f4ed42f3ca6  AMPERES/docs/CANDIDATE_EVIDENCE.md
7e4e48bcf7328840afaa8a6c11f95560302935772d5ada4fb2946c5ab27155db  AMPERES/docs/SAFETY.md
80a9ca79f3d46041de1024e6399f7026286fce74e2a1b0d6a750a1f2849563ad  AMPERES/experiments/R03/I-0056/RESULT.md
afece246a117897a616912f19e18a899b197de5b5feab60f02f8bdfa342997d0  AMPERES/experiments/R03/I-0053/voltage_model.py
164c802cec2bd9d696e0cba70e8ba171ea008a0398ae27ecb7a63007e02ae12b  PRISM/AGENTS.md
52f2da1ee1415684739634d9515b0d05482744600b0da09e19176b7b3583c2d4  PRISM/docs/MATHEMATICS.md
28b67a1c5b0ac62123159fd9629e5811f901f4666bbb82478dc442084358ce3f  PRISM/docs/RESEARCH_PROTOCOL.md
```
