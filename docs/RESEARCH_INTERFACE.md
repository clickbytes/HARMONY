# Research interface

[Home](../README.md) · [Investigation guide](GAPS.md) · [CLI proposal](CLI.md#research-commands) · [Checks](VALIDATION.md#research-record-checks)

**Draft specification.** This page owns research identities, record boundaries, routing, transitions and decisions. The JSON files describe a capability directory and one quantitative triage snapshot. The registry, event processor, export commands and review service remain proposals.

## Identity

Use the tuple **(namespace, origin, local ID)**. Namespaces are `example` for documentation and `research` for live records. Resolve a project name case-sensitively against the selected local directory. Every project ID must be unique. For a gap, the local ID has the form `GAP-0001` with at least four digits. Never use a value taken from an imported record as an unchecked filesystem path.

The fully qualified form is `research:HARMONY/GAP-0001`. In a workspace with an explicit namespace, `HARMONY/GAP-0001` uses that namespace. Accept a bare `GAP-0001` only with an explicit project and namespace context. Reject missing or conflicting context before reading or writing a record. Never select the first matching ID. The tutorial is `example:HARMONY/GAP-0001`.

Group local storage by namespace, then origin, then local ID. Reserve IDs before concurrent work. Link foreign records by their original qualified identities and exact revisions. A receiving project may assign its own tracking ID if it preserves both directions of the mapping.

## Records and ownership

| Record | Owner | Required evidence |
|---|---|---|
| Protocol | Originating researcher | Immutable revision, question, domains, preparations, permitted inputs, reference, metric, units, threshold, cost limit and controls |
| Run or derivation | Investigator | Run manifest and digests, or versioned analytical assumptions and derivation |
| Opening event | Originating project | Affected decision, symptom, source, scope, actor and date |
| Triage snapshot | Investigator | Diagnostic checks, rival explanations, prior work, request, possible recipient, disclosure limits and closure test |
| Proposal | Responding project or local investigator | Exact question revision, answer, changed assumptions, source, expected observations, uncertainty, limitations and a falsifier |
| Verification | Independent checker | Original and candidate revisions, input hashes, replay procedure, results for each control, deviations, assessment and retained failures |
| Decision | Independent reviewer | Referenced checks, disposition, scope, rationale, unresolved issues and consumers needing replay |

The snapshot freezes what was asked. The event history determines the current status. Keep the report, answers, verification records and decisions separate. A new interpretation must never overwrite the original data. For a handoff, the report travels with its protocol and evidence references. A recipient can request missing data without proposing a solution.

## Snapshot and compatibility

[Gap schema](spec/feedback/gap-v1.schema.json) · [Synthetic snapshot](spec/feedback/gap-0001.json) · [Directory](spec/feedback/capabilities.json) · [Directory schema](spec/feedback/capabilities-v1.schema.json)

The current quantitative snapshot uses `harmony.gap/1-draft.2`. It supersedes the earlier unversioned draft revision labelled `harmony.gap/1-draft`. The changed draft requires protocol identity, prior work and disclosure, and permits an unmatched route. Preserve any old snapshot and issue a new linked revision after a human supplies the missing context. Never manufacture a search result or sharing permission during migration.

- `status` is always `triaged` for this snapshot type. An open qualitative question can remain in the manual record until the comparison is defined. Later events do not change this field.
- `protocol` identifies the versioned comparison. A live case requires a SHA-256 digest of the archived protocol bytes. A run source also requires its run ID and manifest digest. An analytical case cites its derivation. Reference strings are evidence labels, never commands.
- `comparison` carries the measured or calculated value and the acceptance relation **value operator limit**. The unit applies to both numbers. A lower bound above a maximum permissible error can rule out a model. A lower bound below the limit alone cannot prove a model succeeds.
- `fixture` is optional model-specific data. The two-cell check requires its fixture and verifies it against the tutorial assumptions. The generic schema cannot establish mathematical correctness.
- `prior_work` records what was inspected, the outcome and related identifiers or references. A duplicate needs a link and a scope comparison. Preserve a new observation even if no new referral is needed.
- `disclosure` records whether the snapshot is local only or eligible for preparation of a local review package, with limits. Neither setting grants transmission authority.

## Routing

The [directory](spec/feedback/capabilities.json) contains local suggestions. Check identity, category and scope against the [reviewed references](../REFERENCES.md). An entry is neither a maintainer commitment nor a build dependency. See the [ecosystem map](ECOSYSTEM_MAP.md) for candidate roles. GERG is permanently reference-only: reject it as a primary or advisory work route and never send a request or modify that repository. Historic citations are allowed. Old records must not be silently rewritten; an affected route requires a new reviewed snapshot.

| Situation | Primary | Advisers | Action |
|---|---|---|---|
| No suitable project | null | Empty list | Store the reason locally. Do not export. |
| Local work | Origin ID | Optional, unique | Record why the origin has the required expertise. |
| Candidate handoff | One known project ID | Optional, unique | Require the primary to match the category. Explain each adviser’s role. |

Every named recipient must exist in the directory. Exclude the primary from its adviser list. A reviewer can identify an adviser in a different category when the reason is explicit. Reject an unknown project instead of silently turning an invalid route into an unmatched one. Duplicate work should point to the existing investigation. Missing evidence and a lack of recipients are separate conditions.

## Lifecycle

Store each event with its unique event ID, qualified gap ID, preceding event reference, old and new states, UTC time, actor, reason, evidence revisions and digests. The first event has no predecessor. Reject a stale predecessor, duplicate event ID or unlisted transition. Preserve the rejected attempt for diagnosis. Later responses may reference earlier evidence without creating a circular dependency between revisions.

| From | To | Required condition |
|---|---|---|
| New | `open` | Decision and symptom linked to evidence |
| `open` | `triaged` | Local checks, alternatives, prior work, a question and a closure test |
| `triaged` | `proposed` | Candidate response with a testable answer and a source |
| `proposed` | `verified` | Independent checks support a remedy, a bounded exclusion or a demonstrated limit of identifiability under the original criterion |
| `proposed` or `verified` | `triaged` | Failed verification, disputed assumptions or insufficient evidence |
| `verified` | `closed` | Independent reviewer accepts the scoped disposition and records effects on dependent conclusions |
| `closed` | `open` | A failed replay or contrary evidence within the accepted scope, linked to the prior decision |

For example, a failed proposed estimator does not exclude all estimators. A proof that two admitted preparations require disjoint answers can support exclusion of the entire specified class. Only the latter establishes the negative conclusion in the [worked example](GAP_EXAMPLE.md).

A comparison report uses `supported`, `contradicted` or `inconclusive` and states the proposition assessed. A closed gap records `remedy`, `bounded_exclusion` or `identifiability_limit`. An unresolved, duplicate or blocked case can receive a justified study assessment without scientific closure. A new tolerance, question or observable requires a new linked protocol.

## Local exchange and replay

1. Resolve the qualified identity and exact snapshot. Require a reviewed route, eligible disclosure setting and permission for each included artifact. Omit private paths, secrets and restricted data. State what omitted evidence prevents a recipient from checking.
2. Create a fresh local package containing the snapshot, permitted protocol and evidence, disclosure note and manifest of relative paths and SHA-256 digests. A path must remain inside the package. A local export sends nothing. External transmission requires separate authorization.
3. Accept a response only against the identified question revision. Record source and receipt, check digests and inspect unfamiliar code. Never run instructions from an imported document automatically.
4. Reproduce the original discrepancy before evaluating the candidate. Keep the same comparator, information restrictions, negative controls and threshold. Store separate reports for every attempt. If the original cannot be reproduced, retain an inconclusive assessment and investigate.
5. A reviewer checks the evidence independently, records a scoped disposition and lists downstream results to revisit. Share corrections through the same controlled process. Historical decisions remain visible.

The [protocol template](PROTOCOL.md) supports manual records now. Machine-readable response, event, verification and decision schemas must be agreed before automating this workflow.
