# Can a short handoff hide a failed check?

[Roadmap](../../ROADMAP.md) · [Source guide](../../docs/RESEARCH_SOURCES.md) · [Pilot code](../../tools/mcl_pilot.py) · [Iteration record](../iterations/2026-12-13-mcl.md)

In [GAP-0002](../gaps/research/HARMONY/GAP-0002/protocol.md), the simulation conserved the total but missed the accuracy target for stock B. A single “looks good” would lose the most important result. This offline experiment checks whether a reviewer can receive both measurements and report two independent decisions.

## Try it without submodules

From the repository root with Python 3.10 or later, compare the two messages and check a sample reply.

```sh
python -B tools/mcl_pilot.py
python -B tools/mcl_pilot.py --show json
python -B tools/mcl_pilot.py --show labels
echo '{"stock":"FAIL","balance":"PASS"}' | python -B tools/mcl_pilot.py --score
```

The [MCL design](https://github.com/clickbytes/model-context-language/blob/ae08369681fa5c73a3a38e933371fa1dd8eba28e/docs/language.md) separates the instruction (L0), data (L1) and answer (L2). Both formats use the same English instruction. Only L1 changes. The host checks a proposed JSON answer from standard input. A wrong or malformed answer returns a nonzero exit code. Nothing is sent to a model. Keep the fixture local.

| Choose with `--case` | Input | Stock | Balance |
|---|---|---|---|
| `observed` (default) | [Archived audit](../evidence/G04.01/audit.json), 32 steps/s | FAIL | PASS |
| `boundary` | Synthetic, both values equal their limits | PASS | PASS |
| `missing` | Synthetic, stock error withheld | UNKNOWN | PASS |

The JSON and label inputs span 305 and 295 bytes for the observation, 273 and 263 at the limits, and 288 and 278 with a missing measurement. The comparison counts UTF-8 bytes in the two message contents. It excludes transport wrappers and replies. The reference decisions test the host and its score key. Model behavior, reliability and total token costs remain unmeasured on HARMONY.

## Replay the pinned MCL archive

The optional source is [clickbytes/model-context-language](https://github.com/clickbytes/model-context-language/tree/ae08369681fa5c73a3a38e933371fa1dd8eba28e) at `ae08369681fa5c73a3a38e933371fa1dd8eba28e`. Only [results/h7-first-attempts.jsonl](https://github.com/clickbytes/model-context-language/blob/ae08369681fa5c73a3a38e933371fa1dd8eba28e/results/h7-first-attempts.jsonl) is needed. The first command downloads that checkout. The other commands work offline.

```sh
git -c submodule.recurse=false submodule update --init --checkout --depth 1 -- related/model-context-language
python -B tools/check_submodules.py --require model-context-language
python -B tools/mcl_pilot.py --replay-h7
```

H7 uses four logs, each with a sender and two readers per format. Check the archived replies against the [reported cases](https://github.com/clickbytes/model-context-language/blob/ae08369681fa5c73a3a38e933371fa1dd8eba28e/results/h7.md). A proposed time can exist with no confirmation. An empty list of open dependencies conveys different information from a missing field. The reader treats the archive as data and imports no upstream code. No archive is redistributed here.

Each format uses the same four archived extractions and eight distinct reader calls. The archive reports these client token counts. Cached tokens are already included in the input column. Compare the rows separately because the four extractions are shared.

| H7 format | Input | Cached input | Uncached input | Output | Input + output |
|---|---:|---:|---:|---:|---:|
| JSON | 143,611 | 90,880 | 52,731 | 964 | 144,575 |
| Labels (`dialect`) | 143,565 | 79,616 | 63,949 | 993 | 144,558 |

Labels saved only 17 total tokens across that comparison and used 11,218 more uncached input tokens. These observations refer to MCL’s archived synthetic tasks. They cannot establish a cost advantage on HARMONY.

## Retaining results

Use the [MCL evidence register](../mcl/README.md) for all future comparisons. MCL-0001 describes this numerical fixture, MCL-0002 records the H7 archive and MCL-0003 and MCL-0004 cover the routing study. Replaying a known observation keeps its original identity.

## Follow-up on a different task

The [routing trial](../coordination/README.md#did-the-handoff-work) compared repeated keys with a table using public task states and synthetic mutations. It measured application tokens and first-answer correctness. The local GAP-0002 case above was excluded from both messages.

## Decision before adoption

Keep the normal [assignment template](../../ROADMAP.md#dispatch-one-task) and independent review. This comparison cannot launch work, authorize changes or close a gap. A future paired trial needs approved inputs, frozen cases and first replies from fresh readers. Include missing evidence, changed thresholds and reordered fields. Count the complete cost of instructions, tool results, replies, retries and review per correct job. The proposed adoption target is at least 25% fewer total tokens with no observed loss on any required decision or refusal. No such trial has run here.
