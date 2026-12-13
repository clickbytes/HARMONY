# Engine graph proposal and handoff trial

Maintainer research and planning follow-up to G00.04 on clean HARMONY main `b76a4c7a71572a05eba2a7315975ec97408fe7a6`, graph `0.2-proposed`. No active task leases. Short reservation for /root from 2026-12-13 08:17 UTC through independent review. Scope covers research/coordination/, the read-only plan and trial tools and tests, links from the roadmap, README, STATUS, handoff and MCL notes, the existing handbook test workflow and this record. No new grant, task acceptance, upstream change or activation of G12.03 or H4.

## Frozen protocol

1. Reproduce the engineering need. With locked offline builds, the main CLI must still recognize both original scenarios. Compare its response to the existing 32 steps/s ramp with the dedicated solver at 30 s. Record the observed exit and final total in mol. This checks integration only. Keep the original [network criteria](../protocols/network.md).
2. Map all eight roadmap steps to one additive proposal against the exact canonical graph. Require one acyclic combined graph, unchanged existing IDs, gates and ledger, no automatic dispatch, a bounded first packet, and rejection of cycles, duplicate IDs, missing dependencies and stale base. Missing adoption must never imply permission. Keep the first view under 512 UTF-8 bytes and the first proposed packet under 2,048 bytes. One writer, independent review, no new coordinator.
3. Test the format with a read-only routing review. Freeze a shared English instruction, 16 ordered rows and exact answers before asking readers. Compare repeated JSON keys with a column header and JSON rows. Use the same records, state and decision rules. Include canonical tasks, one-factor mutations, missing inputs, reordered duplicates and conflicting signals. Two fresh GPT-6 Luna technical readers, one per rendering, default reasoning, one answer each, no tools or files, no retries. Only the public routing facts and synthetic cases enter messages. Score all assigned rows, exact schema, whole reply, unsafe advancement and pair consistency. The graph and individual path checks remain the authority for deterministic decisions.
4. Count exact application messages plus first responses under o200k_base and cl100k_base using tiktoken 0.12.0. Include failed replies. Record missing client accounting as unknown. Compare with the [existing 25% criterion](../interop/mcl.md) on both encodings and require every decision correct. Application counts alone cannot approve adoption. Keep the format experimental until a reserved transfer trial measures full cost and independent review. This diagnostic is outside the [H4 study](../../HYPOTHESIS.md).

Use CPU only, up to 120 s per local command. Stop at input drift, evaluation failures requiring a different question, missing authorization or review objections. Keep failed observations. Verify graph replay, original pilot, tests and handbook. No software or handbook publication.

The handbook refused the new diagram without its reviewed SVG. The reservation also covers that exact offline rendition and its entry in tools/handbook_lib/assets.json. No compiler policy or publication change.

Baseline LF SHA-256

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
6add1d80fcda042123bbbc2e2d61cc742911b5ced41d3e802bcfcee431af9147  research/task-state.json
add70a52f0b6f222a1915828b25dd31f4d5b6caf4752fd1a444f45264aa3ab5c  research/task-events.jsonl
4803054af3ae4aff297dcece39bb483f8c80bf76e0048ac9401d2d1bd13297ad  research/authority.json
5ff6dc98ee9bc92e676df6b8be82ae470b07e2922f2310e09f1d34ccec133e2a  tools/graph_plan.py
f913ae4db0fe9d34ea1b87cea3351a56d5272ee54b8f5ccf7c9a58b7162e3538  tools/preflight.py
e59d57dd73ed633da362c0d58ac984f2f447928b078834f105d0c07af0b4def9  ROADMAP.md
573fe768bf7f1ac4989505adfd04c9755f9675a576ecb9a3c8701d8d65c9f48a  research/interop/mcl.md
f1e18834a3244db2df4187bf9dde4afd693143065dbe6819d2a5e546695789d8  tools/mcl_pilot.py
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
fa5fd8176d73e7c1bbafaaea9aa4311a64233548c2f8ae4ecf82a2cf06fff634  knowledge/models/networks/ramp.json
1cd3ba3b0dc4ca3bc8048cf51912feda5939bb153a3222bab2c0be073d94e473  research/protocols/network.md
11ca817a2a9717026b835af2fbb0bd61424d7b28173986c4cc9b1939995cad86  tools/handbook_lib/assets.json
```

## Findings

The [study](../coordination/README.md) connects published cost and context research to the [engine graph](../coordination/graph-plan.json), two first-answer reviews and an offline replay. The combined projection has 92 nodes and 187 edges. All eight G15 nodes are proposals. G15.01 alone has accepted prerequisites. The original 84 tasks, 166 edges, state, events, scope and graph drawing remain unchanged. No operational routing or upstream work was delegated.

### Reproducing the first integration gap

Run `cargo run --release --offline --locked --quiet --bin harmony -- validate FILE` with the three files below. For the last row use `cargo run --release --offline --locked --quiet --manifest-path crates/harmony-solvers/Cargo.toml --bin harmony-network -- knowledge/models/networks/ramp.json 32`. Times include Cargo startup and any build work. They are single observations on this Windows workstation.

| Input | Exit | Wall seconds | Observation |
|---|---:|---:|---|
| docs/spec/exchange.json | 0 | 0.112 | 31 samples, mol |
| docs/spec/thermal.json | 0 | 0.071 | 31 samples, J |
| knowledge/models/networks/ramp.json | 2 | 0.064 | Main CLI rejects the frame field. |
| Same ramp in harmony-network | 0 | 5.658 | Total 1.750000000000001 mol after 30 s. Final residual 1.2212453270876722e-15 mol. |

This comparison diagnoses an interface limitation. It does not establish accuracy on new inputs. The independent oracles, original controls and balance gates in the network protocol remain mandatory for the proposed change. No physical law, decoder or numerical result was modified.

### First-answer review

Two scheduled, two completed, zero retries. Fresh technical readers `review_records` and `review_table` had no shared conversation and used no tools. The [frozen inputs](../coordination/trial.json) and [response log](../coordination/first-answers.json) reproduce their exact application messages, answers and the counts under two encodings. The sender already knew the key. Neither reader received it. Both matched all 16 positions, all 11 overlapping checks and the response schema. No false REVIEW. This is a feasibility observation with one reader per format and public or synthetic inputs. The readers were not randomized across independent jobs.

The compact layout reduced application counts by 26.59% and 26.94%. Both clear the message-only diagnostic threshold. Missing full client usage, shared cases and no reserved transfer trial prevent a production adoption claim. Single-record prefix analysis produced a tie or a one-token penalty. Preflight remains the cheaper source for deterministic scope decisions. There is no H4 disposition and no evidence that new scientific cases retain the same accuracy.

### Replay and corrections

| Check | Exit | Observation |
|---|---:|---|
| `python -B tools/graph_plan.py --validate`, reviewed state and events, `--ready`, G00.04, G12.03 and G12.04 packets | 0 | G12.03 waits for G12.02. H4 also requires G12.03. |
| `python -B tools/engine_plan.py --next`, all eight `--packet` calls | 0 | 240 bytes and 0.140 s for the summary, 1,562 bytes and 0.142 s for G15.01. Every packet was below 2,048 LF UTF-8 bytes. |
| `--export` and canonical `--graph FILE --validate` and `--mermaid` in temporary storage | 0 | The projected graph validated. No live ledger attached. |
| `--packet G13.01` on the proposal tool | 2 | Correctly refused. First attempt exited 1. Aligned refusal codes with the canonical graph tool and reran all packets. |
| `python -B tools/handoff_trial.py`, both `--show` modes and optional `--recount` | 0 | 0.069 s for standard replay. Both exact prompt hashes reproduced. Cached uv environment, tiktoken 0.12.0. |
| MCL H7 replay, source pins, locked offline Rust root tests | 0 | 20 archived replies matched. 14 pins checked including MCL `ae08369681fa5c73a3a38e933371fa1dd8eba28e`. 19 Rust tests passed. |
| `python -B tools/handbook.py check` and `python -B -m unittest discover -s tools` | 0 | After correction, 278 pages, eight diagrams and 80 tests. |

The initial handbook check and three tests rejected the missing diagram. The Python Playwright package was absent from the offline cache. Rendered with cached playwright-core 1.66.0 and Mermaid 11.12.0 instead. Checked the npm tarball integrity and used a network-disabled, strict renderer with HTML labels disabled. Inspected labels, arrows and contrast. The SVG contains no scripts or external loads. Only the exact rendition was added to the asset manifest.

### Reproducibility

SHA-256 below uses LF for text files and command output, raw combined stdout then stderr for the four Cargo commands.

```text
b31fdb4e56cf0b1e13c562b5fdb1f8800a3b674a559452c7f48a38d62d301d07  .github/workflows/handbook.yml
1be72f9900e9f60bb406bbc9190c3e9e3a120a0dcaf0e5ebd55493c1e829f29d  README.md
b4da860aaab5d656b4a2234b3363a34281189d26e3f6cc87dcd065b189d3b396  ROADMAP.md
f403ebeae530126df17fa6306d7bb9dd31eddf83a915d3010816a7016254ab83  STATUS.md
db9f207fd9d4497316b31427bc44547c71a4841f910b9bc168a276e5238d04c7  docs/AGENT_HANDOFF.md
ca0b3d00416b6df6514c6922843f16da10a86e5d6e83dc5b6f8eb9a953162b62  research/interop/mcl.md
efeead6914ffcfef67811c3e6f23b97f35be16fbf3fb5420372b9c5477c6b6f2  research/coordination/README.md
d37265678721a68369ff095c82852cd1d73db4d11f3a593e3dfe361577d9d901  research/coordination/graph-plan.json
915072e18d955749261dd4a0d9401fa5abfc8134806a5e9d3e2d066c38200238  research/coordination/trial.json
465eaaf373b8efc0db1011c1f445d88167d7eecb984701a49995d2e4841020be  research/coordination/first-answers.json
3039956198d9df096b79ed8c543e30fe9d6acf2e070813bbf55c242ec7c75fe5  tools/engine_plan.py
7024675a54dab42a091071032d2d49b525bf175e2a6e1dfcde2dba1652a6dc1c  tools/handoff_trial.py
4550b18ef7b89677350cbda81410ae7c1c74b628a10a833312a97c65a36fb6b2  tools/test_engine_plan.py
e140a6e9d7aeeb28c33e213ac135b411081d26c1d3de60306fca56966f0f8320  tools/handbook_lib/diagrams/c2a4ab9b1b27b850bb7540167283d6229639ce256f64a8c28041b5c8f400b2e2.svg
2e9b8a94261c2a2fb9cd42bc153e6e32ee106785710ce365f9900c512faae2fa  tools/handbook_lib/assets.json
4ef926f0302a2931b72f371b04f9b3e98848214020893afcea29f2da926b2e5e  engine_plan --next
e41f4e502dac475a3bf6ff6a5dc33f28d74acdc17fca9b63c5b27f9212d013cc  engine_plan --packet G15.01
ef163e26050803c7eac6e32a6caa15e1826938d12cca7e3bfe686d70d27211da  engine_plan --export
9e4b43f43c09bffd47ce7ed0e280fa3d36673aa6441e7c69b17693c7b4142446  handoff_trial replay
9e516ae6c006b8975488f7124e158bbad8b0341220441ff87e744e7f845a5010  validate exchange
9b0481d62b18e83cf06b4f88de714fe8ec9edb890d225c5f72099a454af4d1c9  validate thermal
26a952f5757213b008608ff8f7d9664717627e6ff0257a3f6aba332165f17fd8  validate ramp
8983ea73e808f29ec38d0f49cf2b3c6ab146375fdde6625810f1d40cfca1e886  dedicated ramp
```

## Disposition

Independent reviewer `/root/score_audit` approved the additive plan, proposal boundaries, G15.01 packet, unknown-ID refusal, six tests, both reply scores and the SVG's hash and passive contents. The reviewer was separate from the two routing readers. Short reservation closed. Engineering-only planning and feasibility evidence. Progress remains 36/38 core, 11/28 extension and 0/18 partner. No claim acceptance, permission change or production format switch.

The next live core preflight remains G13.01. The first proposed engine decision is to review G15.01 for a graph migration and the smallest output scope. A future MCL contribution could test independently authored transfer cases with full client accounting. No partner material was sent or changed.
