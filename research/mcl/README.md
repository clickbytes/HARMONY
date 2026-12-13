# Evidence for the design of Model Context Language

[HARMONY requirements](../../AGENTS.md#mcl-evidence-is-a-repository-requirement) · [Offline pilot](../interop/mcl.md) · [Routing trial](../coordination/README.md) · [Register checks](../../tools/mcl_evidence.py)

**HARMONY retains evidence about how agents communicate.** A future MCL designer should be able to ask which representation preserved a decision, which information was lost, what the result cost and where the result stopped holding. The language can change. Keep the observations that led to each change.

## What we have learned

| Study | Evidence and population | Observation | Implication to test |
|---|---|---|---|
| [MCL-0001](MCL-0001.json) | Three local numerical fixtures, no readers | Labeled input used 836 bytes against 866 for JSON. Both preserved the fields. | Keep stock accuracy and conservation separate. A missing measurement must remain unknown. |
| [MCL-0002](MCL-0002.json) | H7 archive, 20 distinct calls including four shared extractions | Labels saved 17 total client tokens across the logical comparison, yet consumed 11,218 more uncached input tokens. | Measure the entire handoff, including cache behavior. |
| [MCL-0003](MCL-0003.json) | Two live readers, one 16-row batch each | Both scored 16/16 with zero false advances. A shared header saved 26.59% or 26.94% of application tokens depending on encoding. | Try shared headers for repeated records. Test new tasks and measure full client use. |
| [MCL-0004](MCL-0004.json) | Post-hoc first row of MCL-0003, no new calls | The table cost one more token under o200k_base and tied under cl100k_base. | Retain a simple single-record form as a control. |

Four records do **not** mean four independent replications. MCL-0004 reuses MCL-0003. The 11 comparisons within each live reply overlap. H7's four senders count once in each logical arm. Adding those two arms would double-count the senders. See the [original H7 use](../interop/mcl.md#replay-the-pinned-mcl-archive).

## Finish an iteration

Every new report in [research/iterations](../iterations/) must include exactly one line in this form. Use the actual IDs for the work.

```text
MCL evidence — MCL-0003, MCL-0004
```

For unrelated work, give a short reason. No call, telemetry or placeholder study is required.

```text
MCL evidence — none — Only the Rust balance check changed.
```

A replay that confirms an existing result cites that record. A new measurement, failed transfer, invalid reply, timeout, competing design or counterexample gets a new record. Attribute each observation to a particular revision and study. Preserve first attempts, including failures. Do not retry until a result looks favorable.

From the repository root, inspect the existing findings and print a blank draft.

```sh
python -B tools/mcl_evidence.py --summary
python -B tools/mcl_evidence.py --template
```

Save the completed UTF-8 draft in this directory using the ID as the filename. Confirm the next unused ID before writing. Copy the arm object for each actual alternative. Link the record in the iteration report. Run the following checks, replacing BASE_SHA with the full commit from the start of the iteration.

```sh
python -B tools/mcl_evidence.py --base BASE_SHA
python -B -m unittest discover -s tools -p 'test_mcl_evidence.py'
```

The standard-library check reads existing files without network access. The history check compares against local Git objects. Push and pull request CI use the prior commit or pull request base. A check without a base validates the records and their evidence only. Keep historical reports bearing the MCL evidence line unchanged. Add subsequent findings in a new report. A source change that affects a historical study needs a new, separately named evidence file. Preserve the old file and append a correction with `supersedes` set to the earlier ID. Record the reason for the change. The summary marks earlier findings superseded.

## What to preserve

| Field | Recording rule |
|---|---|
| Identity | Use `harmony.mcl-evidence/1`, a unique MCL ID, ISO recording date and full source revision. Use the report to identify the exact upstream pin when applicable. |
| Question and method | State the design decision and the feature that changes. Mark `live`, `archive`, `offline` or `analysis`. Record the model when known and the unit of assessment, such as a row, message, task or call. |
| Evidence | Map immutable repo-relative research files to SHA-256 after LF normalization. Include the protocol, inputs, answer key, first replies and replay instructions when disclosure permits. Keep restricted originals local and cite only a cleared summary. |
| Per layout | Record assigned and completed units, correct units and false REVIEW decisions. Record physical or logical calls and retries, identifying shared calls. Keep the denominator for timeouts and abandoned attempts. An unscored field is `null`. |
| Application measurements | Use `input_bytes`, `output_bytes`, `o200k_input`, `o200k_output`, `cl100k_input`, `cl100k_output`, `elapsed_ms`, `review_ms` and `tool_calls` as measured. Omit unmeasured keys. Use an empty object when none apply. Document the tokenizer and what the timer included. |
| Client measurements | Use `client` for aggregate observed input, cached input and output tokens including failed calls. Cached input is a subset of input. Use `null` if client usage is unavailable. Keep reference tokenizer counts separate. |
| Interpretation | Give the finding, limits and next falsifiable test. Document missing evidence, uncertainty, changes in task mix and the reason for any failed or incomplete run. Independent review checks the source and scoring. |

Do not collect credentials, account identifiers, private conversations, hidden reasoning, unapproved prompts or raw client logs. Keep private data outside the repository. No automatic transfer to MCL or any partner is authorized.

## How this informs the eventual language

Compare candidates within the same task, reader population, trust boundary and evidence budget. Start with a deterministic operation where possible, then compare plain language, keyed JSON and a proposed rendering. Change one feature at a time. Include altered sources, order, unknown values, stop conditions, units and changed thresholds. Reserve unseen cases and keep the original scoring rule.

Report the cost of **all attempts per correct decision**, alongside correct decisions per assigned unit and unsafe advances. When no decision was correct, report the failure count and leave cost per correct decision undefined. Include reviewer and tool overhead. Never pool bytes, reference tokens and client usage into one score.

The current proposal asks for at least 25% lower total token use without regression on any required decision or refusal in a reserved comparison. The register does not select a winning syntax. A language recommendation must cite supporting and conflicting IDs, identify its limits and receive separate review. The [H4 study](../../HYPOTHESIS.md) remains independent.
