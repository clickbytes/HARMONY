# MCL evidence retention requirement

Maintainer requirement for HARMONY, clean main `794c1ce5f8d647812a47386ef597d829ea3aee46`, graph `0.2-proposed`. No competing lease. Short reservation for /root from 2026-12-13 08:59 UTC through independent review. This follow-up to the G00.02 operating agreement covers the MCL records and guide, offline validator and tests, agent instructions, status, README, roadmap, pilot links, handbook CI and this report. G12.04 is still blocked by G12.03. No alteration to the graph, permissions, partner projects, historical trials, release status or H4.

MCL evidence — MCL-0001, MCL-0002, MCL-0003, MCL-0004

## Gate fixed before implementation

Can later researchers compare specific MCL choices without treating replays as new observations or missing costs as zero? Preserve four evidence groups from the earlier work. Check all recorded observations against the existing local inputs, source reports and answer keys, with an explicit optional H7 checkout check. Separate outcome counts, byte lengths, reference token counts and observed client counts. Retain the single-row penalty. Require provenance, known denominators, design limitations, a next test and a path for corrections.

Require new iteration reports to reference evidence or give a reason for no new observation. Refuse missing evidence links, rewritten history, unsafe paths, drifting hashes, duplicate identities and invalid counts. Support failed or incomplete work. Check a fresh checkout without MCL. No telemetry or experimental calls. Standard library for the default check. CPU only, up to 120 seconds per local command. Stop on unresolved drift or review objection.

Baseline LF SHA-256

```text
e81e73c9f582b17353a0e71f5cb9896d6cf0b0d0abbb4ba944827733d5f2d22b  AGENTS.md
1be72f9900e9f60bb406bbc9190c3e9e3a120a0dcaf0e5ebd55493c1e829f29d  README.md
b4da860aaab5d656b4a2234b3363a34281189d26e3f6cc87dcd065b189d3b396  ROADMAP.md
f403ebeae530126df17fa6306d7bb9dd31eddf83a915d3010816a7016254ab83  STATUS.md
db9f207fd9d4497316b31427bc44547c71a4841f910b9bc168a276e5238d04c7  docs/AGENT_HANDOFF.md
ca0b3d00416b6df6514c6922843f16da10a86e5d6e83dc5b6f8eb9a953162b62  research/interop/mcl.md
b31fdb4e56cf0b1e13c562b5fdb1f8800a3b674a559452c7f48a38d62d301d07  .github/workflows/handbook.yml
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
6add1d80fcda042123bbbc2e2d61cc742911b5ced41d3e802bcfcee431af9147  research/task-state.json
add70a52f0b6f222a1915828b25dd31f4d5b6caf4752fd1a444f45264aa3ab5c  research/task-events.jsonl
4803054af3ae4aff297dcece39bb483f8c80bf76e0048ac9401d2d1bd13297ad  research/authority.json
915072e18d955749261dd4a0d9401fa5abfc8134806a5e9d3e2d066c38200238  research/coordination/trial.json
465eaaf373b8efc0db1011c1f445d88167d7eecb984701a49995d2e4841020be  research/coordination/first-answers.json
39a4bda1c89459a53619e3dd051b5774ac376fd202b936ed4c1add3c3ad29e35  research/iterations/2026-12-13-engine-plan.md
de43661549f0a03493c4506a33a53f411d95a46f1c1b3a93a4688a06c49fd36b  research/iterations/2026-12-13-mcl.md
073cddd7cfb82c37c3d00053985f9ec8358722f2ac08915c518e7b097e68d7fb  research/evidence/G04.01/audit.json
5a3293bb84ad20702dd66676e4ae557f5a1d66906333db5f2275a7b7a1b991af  research/gaps/research/HARMONY/GAP-0002/protocol.md
f1e18834a3244db2df4187bf9dde4afd693143065dbe6819d2a5e546695789d8  tools/mcl_pilot.py
7024675a54dab42a091071032d2d49b525bf175e2a6e1dfcde2dba1652a6dc1c  tools/handoff_trial.py
```

## Findings

HARMONY now requires evidence for MCL design decisions. The [register](../mcl/README.md) connects versioned observations to original inputs and limitations. The [validator](../../tools/mcl_evidence.py) checks strict fields, counts, evidence paths and hashes. Its history mode compares the working tree with a Git base. The handbook workflow invokes that comparison on pushes and pull requests with a prior revision. Local checks make no model calls and do not read session history. Reviewers remain responsible for disclosure decisions and scientific interpretation.

| ID | Type | Verification |
|---|---|---|
| MCL-0001 | Host check | Rebuilt both messages on three fixtures. Totals were 866 and 836 UTF-8 bytes. No live reader or accuracy score. |
| MCL-0002 | Archive | Replayed 20 distinct calls from model-context-language `ae08369681fa5c73a3a38e933371fa1dd8eba28e`. Four shared senders yield 12 logical calls per arm. Preserved total and cached input separately. |
| MCL-0003 | Live comparison retained from the previous iteration | Two original first replies each scored 16/16. Cached tiktoken 0.12.0 reproduced the 519 versus 381 and 516 versus 377 application totals. Client costs remain unknown. |
| MCL-0004 | Later analysis of the same messages | The single-row prefix cost 131 versus 132 tokens under o200k_base and 131 versus 131 under cl100k_base. No new reader. |

The counterexample rules out a blanket assertion that a header always shortens the input. It leaves the decision for new task families open. The next comparison needs reserved cases with changed field order, missing information and complete usage for tools, readers and review. A possible future contribution to MCL is a comparison across batch sizes. No partner action or disclosure.

### Verification

On Windows with Python 3.14.7, `python -B tools/mcl_evidence.py --base 794c1ce5f8d647812a47386ef597d829ea3aee46` exited 0 in 0.188 s. The summary returned 493 LF UTF-8 bytes in 0.114 s and the blank template took 0.135 s. These single wall times include startup. The first history check deliberately omitted the required line and exited 1. Adding the four IDs resolved it.

| Command or control | Exit | Observation |
|---|---:|---|
| Graph validation, stateful queue, G00.02 and G12.04 packets, state and event replay | 0 | Existing 84 tasks and 166 edges unchanged. |
| `tools/mcl_pilot.py`, `--replay-h7`, `tools/handoff_trial.py --recount` | 0 | The retained observations above reproduced from sources. |
| `python -B -m unittest discover -s tools` with handbook dependencies | 0 | 87 tests passed with MCL available. |
| `cargo test --locked --offline --quiet` | 0 | 19 tests passed. No runtime edits. |
| `tools/handbook.py check` | 0 | 280 pages and eight diagrams. No public edition change. |
| Isolated checkout with zero initialized submodules | 0 | Four records verified. Six register tests passed. Only the optional live checkout of the archive was skipped. |
| Scratch history controls against the candidate tree | 1 each | Missing line, edited record, unreferenced correction and changed input refused. A reason for no trial and an explicitly linked correction each passed. |

The register preserves failed attempts and does not infer a production language, scientific acceptance or cost savings from entry counts. There were no new experimental reviewers or inference trials for this backfill.

### Historical report control

The first independent review identified a gap. Historical JSON was protected but an old report could lose its MCL reference. The corrected validator also refuses a changed or removed historical report containing the evidence line. Unrelated legacy reports remain outside that rule. A seventh register test covers removal, content changes and substituting an empty trial. In a separate scratch checkout, editing and renaming an earlier report both exited 1. Restoring it exited 0. No historical evidence was edited in the working repository.

LF SHA-256 for the implementation, registered evidence and UTF-8 output

```text
528fb658f81a5cebcf51f4fe8b1666ee2026093c9658186b27079ebb32062dde  .github/workflows/handbook.yml
bceff63f275c3b5410d585a1d5319ac47e29a336a25e959e70d493cb4b0fef02  AGENTS.md
e6c4324457f5c05f1e7ff2a8002aa3fbbb9c2d0c38af657523b9483f536f7ffe  README.md
fca5d362dac9d2a065d3bd88491385f78af8f88dddd4937d581066ae7838d695  ROADMAP.md
5bb398f48530cefb45751e04613320020b27328127b443ceea2787cd039b1c15  STATUS.md
435b17e8b2ecde9e29e1567287221ea490a3310b04dce3cc67809d0aa365d7d6  docs/AGENT_HANDOFF.md
a565e42452716a49e8b93272610dff24a255b381f2dfa23de99f7b34d3baf6ee  research/interop/mcl.md
550808ee73fea8130f0484e4abb0d10fbce314abf164387d6f6d695509baad52  research/mcl/README.md
55ee91ddf3720c54e0a6946b3155d70392daef600502a810d66a4116ee1c92f0  research/mcl/MCL-0001.json
595165006229e54f38e882b8d43eaea809575d4ef131248d4fddd696c7c812dc  research/mcl/MCL-0002.json
f61f88b25bb55e056407a8c379258f1fe7955b85e53a6acb7f275f67bb31f80a  research/mcl/MCL-0003.json
c7ca2722b07a8316fe5c54bf79cf72f7eae1b3bec84c904841c4e6915ef5f5b1  research/mcl/MCL-0004.json
bb62147a0175415cff7c008e9ef44b2b52a7ff14b442ae0b8efd652f4ff54c4d  tools/mcl_evidence.py
2ca2bfdb7a10336f4b1fbe84d521fd10eb3d73fde2f0d7f2d5fbe7e650f094eb  tools/test_mcl_evidence.py
fec58a591f2c0b2d91acc284f75059420189d4efe6c3748129d9a5bb9f8c0c86  register check against base
027acb671f536738ab702b6018dc95069719806becf2016c7b721fb07ed2199a  register summary
d09be04badef274f9bcc1bc54bbadb5210f5d3b60f701aaa16a64d8af41e7e63  blank template
```

## Disposition

Independent reviewer `/root/score_audit` approved the correction after the base replay and seven register tests. Reservation closed. The new requirement governs evidence retention. It does not choose MCL syntax, promote the G12.04 study or grant upstream access. No change in accepted counts (36/38 core, 11/28 extension and 0/18 partner). G13.01 remains the next live core preflight. G15.01 remains the first engine proposal for review.
