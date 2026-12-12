# G02.05 · Offline model resolution

12 December 2026. Working lease for Codex in HARMONY, one independent read-only technical reviewer. Base main 7b6a947705dc2f9a0fe78cbb92e4fb3b4f7af14f, graph 0.2-proposed. No new physics, graph edits, changes to partner projects, executable plugin discovery or release decisions. Stop at independent review or a concrete blocker. CPU only, two build jobs, 120 s per command, no network dependencies after the source check.

## Question and decision criteria

Can a local user request a known result with explicit context and obtain either a reproducible plan with verified inputs and a bounded calculation, or an actionable reason why the calculation is ineligible? Use the existing Rust sources. The G02.01 candidate manifests describe inputs. Their candidate state stays unchanged. Reference eligibility here means only the reviewed engineering fixtures in the named contexts.

1. For the exchange and thermal cases select the compatible fixture using the explicit case and unit. Resolve every required dependency and one permitted provider per alternative group, in fixed order. Report rejected choices with reasons. Refuse missing targets, unknown versions, duplicate or unresolvable identities, cycles including inactive edges, conflicting dimensions or source constraints and unverified hypotheses. No silent fallback after a selected source changes. Unknown facts cannot satisfy a requirement. Exercise a case where an early choice conflicts with a later prerequisite.
2. Keep the executable's lock identity separate from caller files. Verify pinned LF-normalized hashes before use. Preserve exact model versions, dependency edges and source references. Read inputs as data only. Require byte-identical JSON from repeated invocations on the same platform and build, including a working directory containing spaces. Missing, altered or conflicting inputs must produce a failing exit and a diagnostic without a successful payload. Include provenance for any derived quantity. Do not silently combine distinct versions of the same model.
3. Replay the two G01.04 endpoints at 30 s. Compare both stock values with the independent 80-digit formulas in [the closed-pair protocol](closed-pair-cli.md). Absolute limits are 1e−14 mol and 1e−12 J, including balance. Reconstruct both final temperatures via the SDK within 1e−12 K and both rates within 1e−15 per second. Use [the G02.04 hydrogen convention](decoder-reference.md) for positive ground-state ionization in eV with relative numerical error ≤ 1e−13. Compare to the same published reference without fitting it. Keep the extra proton mass explicit and deduplicate the shared CODATA source. Reject joint uncertainty requests given the missing covariance.
4. Use Rust regression tests, an independent Python process and Decimal oracle, preflight and the existing Python and Rust suites. Record exits, observed cost and negative controls. Check the actual output versions with an independent reviewer. No inference about generality, measurement, uncertainty propagation or new scientific validity.

## Input freeze

The base contains all the files below. The source index gives the exact BIPM and CODATA edition references. The only material used from G02.04 central-values.json as an input is its declared proton mass (inputs[1]). The reference output cannot be used to calculate the answer. Values below are SHA-256 after CRLF to LF normalization.

```text
0906cd93c78fe598e34522ef068f6d4f53e03033cd94f62dbad6e2b92b1fd740  Cargo.lock
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
6f4f3b88d03ff2e95a317b23ba32dd2d2f4f009d8e74d960de9d7cc448afadc6  src/scenario.rs
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
43c76374049f260f4466e2d029e60bd14785f63518be96a352a4b79e3ff69ecb  docs/MODEL.md
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
3d8b747ab81fe2af1d4a745aa5cb6016de93e1c84a0a4ae304a65a49a89f908b  examples/exchange/context.json
11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf  examples/thermal/context.json
c570600d2079f4a4b4b9d9d37b4890748175141b69ea22d941c07bab5c6a4d3e  tests/knowledge/exchange.json
c090de794f693d46654d4f9fc970b06c5cf659c71cbca04361ae59ef1f438bce  tests/knowledge/thermal.json
5c6998872511740066bb50addffb114bc4f3e13bdd295205c435274d348b2ffa  research/reviews/G01.04.md
cffc1d2faec40139404e3e3b5c8c0c5bdd8cb1887081ca1b522040124bdea649  research/reviews/G02.01.md
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
0df59a360929306f454d8a23f9f329a09143f7da9a3522a617203104df54468b  crates/harmony-knowledge/Cargo.toml
1b727265f1a40c49542750a7ab8499896c47e1bf1050a80cd2f08ec73b3c6702  research/reviews/G02.03.md
046b19bb31162b0ef643706545a5e0ead108fa44bbb7c30fb78ef50e4b48a7d7  registry/source-index.json
5e9f2b5dbf913b25db178e361ad26bb18f9f40430618097f3a68b794de846b8d  knowledge/constants/codata.json
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
7c72a257a2bd6818dc71555c25302b4b656988879a2cd30837b2632a1cd06812  research/reviews/G02.02.md
7f3c6a585458aa729be50b98f810f570b1e212a1ba0be666d0ca7758ca188f9f  research/protocols/decoder-reference.md
8f296780107d02a3a5da5f48f6c9f02a662af6217ba8de8ffeb44a9d0145694e  research/evidence/G02.04/central-values.json
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
753431a4e0906687aa32d32833ebd0381ef4e7aea720aa8f793a5e49ed1e51c3  knowledge/decoders/reference/Cargo.toml
153a65377cb16f98b7c1a700ba30bc5cbaf8c5a8fe1e0e2b28ad9f552fb3f13c  research/reviews/G02.04.md
d14342018bce33283585099d370d9d69381b0d27dd4ab1624ff8f34a1700c98d  docs/PROJECTS.md
```

## Development correction before re-evaluation

Independent review found an omitted transitive evidence requirement. The first proposed lock bc816ac548de0d5feaba62b456a3ba9a1aa3a469f6fa451a10d85026c38c40df allowed both pair requests to exit 0 in a clean checkout lacking the following four mandatory files. The writer reproduced both failures. The numerical outputs had passed, but these results could not establish complete provenance. Freeze the existing G02.01 pins below, require each selected manifest's sources, implementation and check references to be covered, and test removal and changed bytes of each file for both targets. Preserve all prior criteria and the failed first observation.

```text
9351d3257c4cbb16ab9913e2240e43a60150884a10fc4f4967aa82cf318a162f  research/protocols/closed-pair-cli.md
22d88ed75ba45f78f3683219c84fefef8db9260f730b7c04e72be967543acc14  research/reviews/G01.01.md
7e21eb0155569c7b822c698c94c555f2465c776174994280b1ab94b150f7da9c  research/reviews/G01.02.md
79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d  research/runs/manifest-index.json
```
