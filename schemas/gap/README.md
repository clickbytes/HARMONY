# Local gap event v1

The [JSON schema](event-v1.schema.json) describes the shape of one event. The [Rust replay](../../crates/harmony-research/src/lib.rs) enforces the history and authorizations. This implements the local lifecycle in the [research interface](../../docs/RESEARCH_INTERFACE.md). Its draft header describes the earlier design stage. The quantitative tutorial retains its original snapshot format.

One UTF-8 JSON object per line, one qualified gap per ledger, LF or CRLF, including the final line ending. An event begins with an opening brace. Maximum sizes are 16 KiB per object, 1 MiB per file including line endings and 1024 UTF-8 bytes per text field. Use unique keys, integer UTC seconds in 2000–2099 and lowercase actor and event labels. No control characters or blank text. Arrays of checks and alternatives need distinct entries after trimming. The reader enforces these additional lexical constraints. Event IDs are unique within each gap.

An opening has an empty previous digest. Each subsequent event binds the exact preceding line by SHA-256, excluding the line ending. Whitespace within a line counts. Text evidence and protocol digests normalize CRLF to LF. Time can stay equal or advance. The qualified ID and protocol stay fixed. A new question needs a linked record.

| Event | Transition | Required evidence |
|---|---|---|
| open | new → open | Decision, scope, symptom, severity |
| triage | open → triaged | Diagnosis, checks, alternatives, prior work, question, closure test and disclosure |
| propose | triaged → proposed | Candidate, assumptions, prediction, uncertainty, limitations and falsifier |
| verify | proposed → verified | Separate checker, proposal digest, replay, controls, deviations and disposition |
| return | proposed or verified → triaged | Failed or disputed check and next test |
| review | verified → closed | Third actor, verification digest, matching disposition, scope, unresolved issues and impact |
| reopen | closed → open | Prior decision digest and contrary evidence |

Verification, review and reopening require fresh evidence digests. Earlier reports may be cited. Reopening retains decision hashes, clears the active disposition and requires new triage. The [synthetic tests](../../crates/harmony-research/tests/lifecycle.rs) exercise every transition. The two [live histories](../../research/gaps/README.md) stop at triage.

## Operator boundary

The host supplies reviewed grants and actual source bytes through `Evidence::register`. A grant binds the event digest to a gap, protocol, evidence, actor and stage. The CLI compiles the [local catalog](../../research/gaps/catalog.json) and checks all its evidence from a trusted checkout at run time. A new authorization requires separate review and a rebuild. A missing catalog source blocks all live replays. The candidate record cannot supply its own authorization.

Use `harmony-gaps append ROOT LEDGER EVENT` only with a trusted operator-selected local ledger and one already authorized event file. Each append locks the file, checks the entire prefix and validates the incoming record before writing. A partial final line blocks replay. Keep attempted inputs and diagnostics apart from accepted history. The caller retains them. Confirm the final digest against the reviewed record when a complete history is required. A valid historical prefix can still replay.

`preview ROOT LEDGER` is limited to a triaged local research case explicitly eligible for metadata. It returns the gap ID, status, severity, diagnosis and an explicit false transmission flag. Live cases are local only and refuse preview. Unmatched cases stay local. The CLI has no export or send operation. Errors return 2 with diagnostics and empty stdout.

This is single-writer local storage with cooperating readers. It assumes a trusted operator, stable paths and independently assigned identities. It cannot authenticate people, detect collusion, guarantee recovery after interrupted writes or prove the content of a report. A Git revision and independent inspection remain necessary for accountability.
