# Coordinating the reviewed queue

Maintainer follow-up to the G00.02 scope check and G13.01 preflight. HARMONY main `3be1df082de978bdb56e75ec003f78c132c13dde`, clean tree, graph `0.2-proposed`, no active lease. Short reservation for /root from 2026-12-13 08:04 UTC through independent review. Scope includes the optional read-only summary in tools/preflight.py, summary tests, handbook CI, guidance in AGENTS, README, ROADMAP, STATUS and agent handoff, the local index ignore rule and this record. Preserve historical reviews, task status, permissions, model results, partner pins and the licensed scope of the existing handbook publication.

## Checks fixed before implementation

Can one local query report the scope of every dependency-ready ID without forwarding every task packet to an agent? Use the baseline `tools/preflight.py TASK_ID` for every ID from the stateful `--ready` command as an independent comparison. Every ID must appear once in the correct group. Refuse mixed summary and task/path/repository arguments. Retain the single-task outputs and all refusals including GERG, outside paths and missing dependencies. No permission grants, launch, automatic indexing or remote operations in the command.

Measure combined stdout and stderr in LF UTF-8 bytes and individual wall times including Python startup. Limit summary output to 512 bytes on this baseline. The summary answers only the scope question. Retain the canonical queue, packet, individual path checks, evidence checks and review. Run tests with and without MCL where applicable, the handbook check and locked offline Rust root tests. CPU only, up to 120 seconds per local command. Stop on mismatched results, input drift or reviewer objection.

During inspection the [scope instructions](../../docs/ECOSYSTEM_PROTOCOL.md#local-preflight-and-source-comparison) also pointed to a completed task as an example expected to pass. Added that example to the documentation reservation before editing it. The original task and its review remain historical evidence.

Baseline LF SHA-256

```text
2da9354d130a2d148fe65afbace3859a8b106c0953d362fd83adc09c38b49c74  AGENTS.md
180a33c67a635288ea60d5b6b7d0fb90434640cbecb4e62a0ee860d6916d7565  .gitignore
0b8885d28b903c4fab3080f996b0613abd0d5da52ba668010b5c55e2331d62ca  README.md
b2dce10fa101b0fa6195523fb48ab51fef63b022bdc2962102ee25b944da7490  ROADMAP.md
459aa11dbbae29f3b8934d56ed7e26437102a74d3804b372f08efae36acb5fd6  STATUS.md
909f55b9ca4d72d55ee93f1215f7266783049c9791fe993bf5af4bf72bd16879  docs/AGENT_HANDOFF.md
86b9205281eaec211f4729aec53dfdcb7d286384f0b539ed04c26a52bd76277f  tools/preflight.py
ed069ea65e6e4a5d3a2f1eb77867739619ab45b764d7abd736af84676b005ea8  tools/test_preflight.py
48be03f1dcf87816628132ecc1cb75fe23aa2e75c2d99c57447b46d150b55d9a  .github/workflows/handbook.yml
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
6add1d80fcda042123bbbc2e2d61cc742911b5ced41d3e802bcfcee431af9147  research/task-state.json
add70a52f0b6f222a1915828b25dd31f4d5b6caf4752fd1a444f45264aa3ab5c  research/task-events.jsonl
4803054af3ae4aff297dcece39bb483f8c80bf76e0048ac9401d2d1bd13297ad  research/authority.json
2f1f1aab55b0edb0a64e7124ed5a74a6c73a2e1defa563f1633034f4db4b9045  registry/research-submodules.json
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
```

## Outcome

The original [G00.02 protocol](https://github.com/clickbytes/HARMONY/blob/3be1df082de978bdb56e75ec003f78c132c13dde/docs/ECOSYSTEM_PROTOCOL.md) still matches its historical review digest above. The current [scope instructions](../../docs/ECOSYSTEM_PROTOCOL.md#local-preflight-and-source-comparison) update the command example and describe the new diagnostic. This follow-up does not amend that disposition. The roadmap and [agent handoff](../../docs/AGENT_HANDOFF.md#choosing-context) separate the coordinator's integrated checks from the individual evidence needed by a worker. Local CodeGraph indexes are ignored. Neither checkout had an index. No indexing or sync ran.

### Scope comparison

On Python 3.14.7 and Windows, `python -B tools/preflight.py --summary` returned 226 LF UTF-8 bytes in 0.132 s. A separate baseline process per ready task returned 1,172 combined bytes in 1.838 s. These are single observations for the same scope question. The summary omits full task and path details. It reduces output by 946 bytes here. Actual model tokens, cache behavior and end-to-end costs remain unknown.

| Scope result | IDs | Individual exit |
|---|---|---:|
| Matching local outputs | G13.01 | 0 |
| Missing or inconsistent mapping | G09.01, G12.02, G11.03, G11.02, G08.01 | 2 |
| External | G14.01, G14.15, G14.17, G14.03, G14.04, G14.08, G14.09 | 2 |

The three groups cover exactly the 13 IDs from `python -B tools/graph_plan.py --state research/task-state.json --ready`. The scope match returned `permission_granted=false`. The separate G13.01 check passed for `docs/RELEASE.md` and refused README and GERG. G13.02, G14.01, G12.03 and G00.01 were refused. The summary rejects all mixed task, repository and path calls with exit 2. Original and updated results for the 13 single-task calls and seven controls had the same digest, including exits and combined stdout and stderr.

### Replay

| Command or control | Exit | Observation |
|---|---:|---|
| Graph validation, state and events replay, G00.02 and G13.01 packets | 0 | 84 nodes and 166 edges. No graph changes. |
| `python -B -m unittest discover -s tools` with handbook dependencies | 0 | 74 tests, including seven preflight checks. |
| `python -B tools/handbook.py check` | 0 | 276 pages and 14 sources. No publication. |
| `cargo test --locked --offline --quiet` | 0 | 19 root tests across six suites. |
| `python -B tools/mcl_pilot.py --replay-h7` | 0 | 20 archived replies matched the original keys at MCL `ae08369681fa5c73a3a38e933371fa1dd8eba28e`. |
| Fresh checkout with no initialized sources | 0 | Summary and local pilot worked. All 18 preflight, source and MCL tests passed. Requiring the missing MCL checkout and attempting H7 replay each exited 1 as expected. |
| `git check-ignore -v .codegraph/test.db` | 0 | Only the root index directory is excluded by the new rule. |

LF SHA-256 for the changed implementation and guidance

```text
0109a8f8f18aeecf4f7ff73feb9de12e090d1ad0ffbda514e4491736b9d0e26f  .github/workflows/handbook.yml
e8c6e3ce75137194990739ab1e19c934662a1f86fbba5469047d9b45c5599245  .gitignore
e81e73c9f582b17353a0e71f5cb9896d6cf0b0d0abbb4ba944827733d5f2d22b  AGENTS.md
30734c4227549e50d2754f8562197450ac28ebbd9bef2915908c054e13c42588  README.md
e59d57dd73ed633da362c0d58ac984f2f447928b078834f105d0c07af0b4def9  ROADMAP.md
944c3570d1d01ab552e45df09ff14c995b871db00a26947ff2f8381aab092426  STATUS.md
6034e88debbba3784a5212bc57a97d3cf5ff6827217935679a1949b5dcf175ac  docs/AGENT_HANDOFF.md
db5c48e4be0704ee2b429551ac14b5c2790e418df4bce799346f362d706e4301  docs/ECOSYSTEM_PROTOCOL.md
f913ae4db0fe9d34ea1b87cea3351a56d5272ee54b8f5ccf7c9a58b7162e3538  tools/preflight.py
8ddc686e20cf4116e2db23e04327c46614a6f59e9fd1bcbc7d1c30305cba4e71  tools/test_preflight_summary.py
379361c7baeb2e8e6c8f552eeb9620cf3d43a548cc4642152a03b9945d8166b5  summary stdout
d1c0734936ab3baba04843dedee16b76167f5731f9722dea88de8025f6dfaca0  baseline and updated single-task comparisons
```

## Disposition

Independent reviewer `/root/score_audit` approved the staged changes after reproducing the per-ID comparison, positive and negative path checks, mixed-option refusal and four new tests. Reservation closed. No scientific claim, numerical experiment, upstream edit or change in reviewed counts (36/38 core, 11/28 extension and 0/18 partner). G13.01 remains the next core preflight. [Release requirements](../../docs/RELEASE.md) still need owner decisions and Windows evidence.
