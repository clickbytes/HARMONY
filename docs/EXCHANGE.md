# Manual exchange of a bounded research question

[Run the offline examples](../research/handoffs/README.md) · [Frozen source fixtures](../research/handoffs/example/HARMONY/) · [Packet tool](../tools/packet.py) · [Operating protocol](ECOSYSTEM_PROTOCOL.md)

A reader must be able to ask what a proposed solution was allowed to know. In this example a common prediction fails with only the initial totals. It can succeed with a separate reading. Packaging those questions under one identity would hide an important change to the experiment.

## Two different questions

Two isolated portions convert A to B. The total starts at 1 mol of A with no B. The portion with half-life one second starts with fraction f. The remainder has half-life half a second. At 1 s the retained amount in mol is f/2 + (1 − f)/4 = (1 + f)/4.

| Local example | Permitted input | Best justified error at 1 s | Requested artifact |
| --- | --- | --- | --- |
| [GAP-0100](../research/handoffs/packages/0100-request.json) | Initial totals, both half-lives and time | At least 1/8 mol for any single common prediction, attained by 3/8 mol | Endpoint bound |
| [GAP-0101](../research/handoffs/packages/0101-request.json) | Same inputs plus a reading g with assumed error at most 1/4 in f | At most 1/16 mol using (1 + g)/4 mol | Conditional bound |

The threshold in both questions is a maximum absolute error of 1/16 mol. The first fails since f = 0 and f = 1 give 1/4 and 1/2 mol. The second meets the threshold conditional on the extra input. The wider reading error of 1/2 fails for g = 1/2 and f = 0. No sensor accuracy was measured. Equal half-lives make the observable independent of the split. Total A plus B stays fixed in each portion.

## Who could assess each issue?

The [capability inventory](../registry/capabilities.json) identifies a candidate by the specific capability. A unique source must match the [category directory](spec/feedback/capabilities.json), [pinned metadata](../registry/sources.lock.json) and evidence path. Advisers may cover a different category when their role is stated. Inventory command strings are documentation and never enter the package.

| Requested capability | Candidate and relevant source | Adviser | Evidence boundary |
| --- | --- | --- | --- |
| scale_loss | [FRACTALS scale bridges](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) | PRISM on separating observations | Document inspection, unknown licence |
| identifiability | [PRISM sensitivity example](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R01-qcd/analytic.py) | MATTER on input context | Source inspection of another problem, unknown licence |

The local list is a prior assessment. The owners have made no commitment. A review packet contains public metadata with precise source and rules revisions, without partner code. Only HARMONY synthetic data, protocol and evidence are included. No one was contacted.

## Review and refusal boundaries

1. **Find a question.** A qualified example ID selects a reviewed record. Resolve the specific capability first. Check source, scope, duplicate links and permission to prepare a local review copy. GAP-0102 is a simulated denial. GAP-0103 requires an unavailable calibration capability. GAP-0104 links to GAP-0100 because their scientific scope agrees. They remain unexportable. Unknown project identities fail. GERG is excluded.
2. **Prepare the local package.** The source is commit `7f6012027b748c06568d17a9579ecfc512327c45`. Eight LF-normalized input digests guard local files. The package is a single in-memory JSON envelope. Its four inline members are snapshot.json, protocol.md, derivation.json and disclosure.json. These relative names are inert labels. An importer never extracts or opens paths supplied by the packet. Only the selected question snapshot travels with its two shared scientific source documents and disclosure.
3. **Check the request.** Reconstruct it from independent local inputs and compare all content exactly. Rehashing an edited package does not change the local criterion. The snapshot follows the existing [triage schema](spec/feedback/gap-v1.schema.json). A protocol digest binds the exact LF text.
4. **Receive a local exercise reply.** The reply echoes the qualified identity, request digest, source, protocol, input privileges, comparison and requested artifact. It declares an unverified HARMONY example, never a response from a partner. Its status can be proposed, declined or needs_input. A separate receipt identifies the request, reply and response digest. Two replies with the same example label and different digests require separate review. No automatic history or identity service is implied.
5. **Keep the decision separate.** A syntactically valid claim may be wrong. Check evidence, assumptions, negative controls and the original experiment independently. No receipt closes a gap, authorizes a write or changes [the live ledger](../research/gaps/README.md).

## Wire profile and limits

Use Python's sorted compact JSON representation with ASCII escaping, finite numbers and UTF-8 bytes. One trailing LF or CRLF is optional. The whole input, including a terminator, must fit in 65,536 bytes. Duplicate keys, alternative number spellings, unknown fields and malformed text fail. This narrow profile deliberately excludes general JSON reformatting. The tool has no input file option, network operation or automatic script runner.

Each member digest covers the UTF-8 bytes of its text or the compact representation of its JSON content. Envelope digests cover the canonical body only. These differ from the hashes of entire files, which include outer fields and line endings. There are no digital signatures. Integrity depends on a trusted local installation and approved pins. Anyone can write a plausible proposal and compute its checksum. Identity authentication, remote exchange, novel cases, live proposal adoption, automatic release and general scientific validation are outside this exercise. Unknown conditions require a separately reviewed record.
