# Research sources · Optional checkouts and attribution

Maintainer follow-up to G00.03 and G12.01 on HARMONY 6789c61dacf86d39339f82e19d20d07dd4af9e9e, graph 0.2-proposed. Writer /root, local lease 13 December 2026 from 06:19 UTC through disposition. The owner explicitly requested optional submodules for sources already used at verified revisions. No updates to upstream repositories, earlier evidence, release state or task ledger.

## Check fixed before adding any links

Can readers retrieve an exact source and distinguish its role from HARMONY's own scientific claims? Require public upstream identity, an exact commit already cited in a HARMONY study, a specific artifact and a recorded use in the study. Include source inspection to reproduce a method or audit. Keep unrelated tooling, background reading, rejected candidate mechanisms and downstream consumers separate. Preserve the downstream AMPERES boundary in [the adoption process](../../REFERENCES.md#adoption-process) and the original frozen inventories.

Verify a source file at every admitted commit against its recorded identity or the pinned public blob. Inspect immediate Git links as data. No nested initialization or imported program execution. In a separate scratch checkout test explicit path selection and verify Git commit, path, source and digest. Preserve an uninitialized default checkout. Reject altered pins and mismatched paths. Verify default tests, the archived comparisons, task replay and reader links. Two minutes per individual network or test invocation, two concurrent Git downloads at most. Stop on an unresolved identity conflict or exclude the source with reasons. The check is about source identity. No physical accuracy threshold or model admission changes.

Original LF SHA-256

```text
169e7b447dc2cf7e59fa6ccd7b6bb14259ca9e4bff8b3d6b7244390c3f55b500  README.md
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
bc27a7b55435c6527de9934f81ba4de0a78b6821510c0fd23156f30ad700ab3e  research/seed-audit/sources.json
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
6add1d80fcda042123bbbc2e2d61cc742911b5ced41d3e802bcfcee431af9147  research/task-state.json
f8e7e8381f1a8789050d69899058f686bbdd598d6258816a3b18dd8732678d29  research/experiments/R-RG/protocol.md
ed3381cb3017ed84f2ee69e0b5ca137b6f615c65a5686b14007bb604a5c476c2  research/interop/seed-g.md
04e7f6ee3e3a4b59c9633dc504ac0ff2a73a26c0b81e45384774c915ee660301  research/seed-audit/README.md
05e68386181772d16be5d17d01eaad2cce651e1fdbab8116ad7c051630ec38a3  research/interop/matter.md
078f7d15dd8c0192d66eb334b167892b37b0decfd56cdeacb9ca9b76e38552c3  research/benchmarks/gravity/protocol.md
8dce8912c1b3b671c8d0040ed16bcabb5a6cc31856f72329edad07e971bdb909  research/experiments/R-TIME/protocol.md
75a5ee2c078f504e468c12c9d3b4dbb090faa37fced9c1ffceba0aa3459d4e65  research/protocols/observation.md
e374b119cd73dc3780ad099e4edcef8339929ef16df12b9e2ee1d458ea28fa59  docs/EXCHANGE.md
4e20ea4039e0791748e95e6eb5aa51846ad17e48ce535cae3d991eafa665fa14  docs/AMPERES.md
2aa22097b955a4b9a163bf468cf676c8ce4537e54f8350bb763873922a3642f7  research/ecosystem/EI-0002/protocol.md
```

## Decision and scientific boundary

Adopt 13 optional, direct Git links under `related/`. The [catalog](../../registry/research-submodules.json) records the exact commits, selected paths, Git blob IDs, uses and existing research records. The [source guide](../../docs/RESEARCH_SOURCES.md) links to the original files and separates direct reuse, method references and unresolved questions. The [README](../../README.md#independent-research-shared-experiments) introduces HARMONY as the integration project with a local diagram.

This is a narrower use of source checkouts than making every project a runtime dependency. [DIR-0001](../decisions/DIR-0001.md) remains in force. The earlier reference snapshot records the absence of submodules at that date and remains frozen. Upstream projects own development. HARMONY owns the version selection and the scope of any claim based on it. A revision identifies source material even when it cannot supply a missing physical parameter.

The GitHub metadata review covered 33 named public projects from the existing map, excluding the portfolio index and immutable historical reference. Scope review considered 14 concrete uses. AMPERES remains an external downstream application and has no HARMONY submodule. No benchmark or approval is implied by a Git link. File-level and dataset rights require separate review. Five selected projects had no root LICENSE at these commits.

## Retrieval and replay

The GitHub connector supplied one blob ID per selection at the previously used revision. In an isolated clone at the baseline with the proposed index, first selected SEED-G alone, then the remaining sources individually with `git -c submodule.recurse=false -c fetch.recurseSubmodules=false submodule update --init --checkout --depth 1 -- related/PROJECT`. All 13 exited 0. No nested checkout was populated, including historical links. The 59 entries count immediate Git links in those trees, with repeated destinations. The selected commits preserve the different nested SEED and dessert revisions. All 13 source blobs matched. Seconds include retrieval and local identity checks and are specific to this machine and cache.

| Project | Nested links | Seconds | Selected file SHA-256, LF |
|---|---:|---:|---|
| SEED | 0 | 1.776 | `657db71080aa51a102e97bbcdb00392697f4599cc9c0e1a7c5d5d37f42349528` |
| SEED-G | 2 | 1.538 | `8993be987f15f25ff3cb060d1f9bfae283d78551fcb22ec3a7b2d94e4e0f5995` |
| AVED | 2 | 1.620 | `84c715e06c6231dd04e99d02bddb478cd48b1683ea497eca2fe83a41dba48772` |
| dessert | 1 | 3.088 | `6940c935cd87156af936576661e0305e2273e147ff512e87316b79d6a12dc174` |
| MATTER | 1 | 1.726 | `30ce011f7ad5914a0e17bbf48d33e14b2cd157b9bef4bf662d698990242c58b9` |
| BABE | 0 | 2.973 | `41a61a5b3b1b36586e8d53812b80c6287113a460e74d598966441a04df122510` |
| time-matters | 6 | 1.734 | `df831ee9079c5645dfe4dce7f75434bccbf7a89a24cdd276c3adc0504c8a9b79` |
| SPECIAL-THEORY-OF-OBJECTIVITY | 5 | 1.532 | `1779945e64ce948efed47a89a4bf17fdf4614dcbd24f994095b59e6165f91c30` |
| PRISM | 14 | 2.532 | `89dec177b722affb69feb5edfbaa3b77780b75585a656da19bc2c95a7ae56c15` |
| FRACTALS | 12 | 1.242 | `c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9` |
| TRUTH | 0 | 1.621 | `8795bbb55bd1539726f43e04b049c4220ad3179b5f7c18e534301bb15944ff7d` |
| ASAP | 16 | 4.691 | `19fc9de9c89f008f739032bd6c6b30a1c93627fe010bff8368ae284a8f054bae` |
| origins-of-organization | 0 | 1.662 | `12c8243390436e55c6937bb137602bdc63d73ae78e67d5c2513976f7b9a3bd99` |

### Uninitialized integration checkout

RTK proxy used for local commands. Requiring an absent source correctly exits 1. The Python suite passed all 54 tests. The graph and reviewed events agree. Archived pair checks, the cockpit export, both offline Rust suites and Windows release rehearsal passed.

| Command | Exit | Wall seconds |
|---|---:|---:|
| `python -B tools/check_submodules.py` | 0 | 0.156 |
| `python -B tools/check_submodules.py --require SEED-G` | 1 | 0.148 |
| `python -B -m ruff check --no-cache tools/check_submodules.py tools/test_submodules.py` | 0 | 0.086 |
| `python -B tools/graph_plan.py --validate` | 0 | 0.090 |
| `python -B tools/graph_plan.py --state research/task-state.json --events research/task-events.jsonl --validate` | 0 | 0.162 |
| `python -B tools/graph_plan.py --state research/task-state.json --ready` | 0 | 0.159 |
| `python -B tools/graph_plan.py --state research/task-state.json --summary` | 0 | 0.166 |
| `python -B -m unittest discover -s tools` | 0 | 2.139 |
| `git diff --check` | 0 | 0.071 |
| `git diff --cached --check` | 0 | 0.060 |
| `python -I -B tests/cockpit/audit.py --published` | 0 | 1.029 |
| `python -B tools/compare_consumers.py` | 0 | 0.116 |
| `cargo test --locked --offline -j 2` | 0 | 0.498 |
| `cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --locked --offline -j 2` | 0 | 0.113 |
| `python -I -B .github/workflows/rehearsal.py target/release/harmony.exe target/release/examples/exchange.exe` | 0 | 0.350 |

### Populated test clone

A repeat batch initially targeted the uninitialized working copy. The first four commands below refused missing checkouts with exit 1. The unit suite passed. Corrected the working directory and repeated the batch using the existing local HARMONY clock binary, shown here as the equivalent repository-relative path.

| Command | Exit | Wall seconds |
|---|---:|---:|
| `python -B tools/check_submodules.py --require SEED SEED-G AVED dessert MATTER BABE time-matters SPECIAL-THEORY-OF-OBJECTIVITY PRISM FRACTALS TRUTH ASAP origins-of-organization` | 0 | 0.669 |
| `python -I -B research/seed-audit/check_sources.py related` | 0 | 0.445 |
| `python -I -B research/experiments/R-RG/source.py related/SEED` | 0 | 0.090 |
| `python -I -B research/experiments/R-TIME/audit.py research/experiments/R-TIME/target/release/harmony-clock.exe related/time-matters` | 0 | 0.327 |
| `python -B -m unittest discover -s tools` | 0 | 2.474 |

The seed audit reproduced 24 source hashes, two nested Git links, seven decimal triples and two archived matches. The high-energy audit matched the original 36-line selection. The clock audit checked all 180 archive rows, with grid SHA-256 `3adcb3cb72f60f537623aebd1d8f11783a090824fe8816f43960d316b04b6b76`. No new empirical observations or accuracy thresholds. Local Markdown and Chrome checks passed for the 135 distinct README destinations, 83 source guide links and five figures, with widths 320, 390 and 1,050 px. The final browser check took 2.219 s.

## Independent disposition

- /root/review_scope checked the 14 candidate commits and the application boundary. Repeated the initial Git tree inspection after fixing a parser for submodule entries. Recommended keeping AMPERES downstream. The adopted scope follows this advice.
- /root/review_baseline verified the selected commits, blob IDs, studies and guide in both configurations. The initial checker allowed a truncated source path or a role differing from the guide. It now requires exact tree, file, role and study links in the same row. The reviewer reran five tests and rejected 39 mutations across 13 projects. Accepted for optional source inspection only. Final figure spacing adjusted after review.

### Output hashes

The catalog identifies all Git link revisions. Text files use LF SHA-256.

```text
2532f16c873e73304d86bc47a0ef1f8348db99e17878195afad67580a88c0695  README.md
33859f6761aa26735db8e018750da577d8caa4f5b44592aa4ea5d0c45ab8a9e2  docs/RESEARCH_SOURCES.md
25a3c45efada0aadd3d442c356ec1b7117e597bc2e37cf50ee908a3c197f8b23  docs/figures/research-network.svg
dcada6729b5653a183146e1aa3556308e4170f850f7045c01d1216bc49f18c8d  registry/research-submodules.json
399834e7540ffef5b6f8cfced543b892b48852230a1dd37fd6ab2b7e71f995ed  tools/check_submodules.py
99ccd395b31496a679f3ca978328d6d785d6c538531d9045f991b6901baf1192  tools/test_submodules.py
8a56b236ee34ec2d7c8dcbc8f1e34470138cd1ec10702fff30414e74e3660156  .gitmodules
```

No task events or upstream changes. Core 36/38, extensions 11/28 and partners 0/18 remain engineering dispositions. G13.01 still awaits an owner license decision and hosted CI evidence. G08.01 can use the cited transport and observation work to test a bounded question about incomplete state information.
