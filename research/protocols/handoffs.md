# G04.02 · Can another reader check the original question offline?

## Local reservation

12 December 2026, 22:14 UTC. Sole writer Codex (/root), HARMONY main `619212270cf784a1b1cea4f559496549d14a2932`, tree `14f467e25ce586f0b9f1aeab052d2d255a36d697`, graph 0.2-proposed. /root/review_scope verified the three-path authority change from `3adf341e6827f419c5485b05d28f9c894d59143920dd9aa8f9fea2267607b43a` plus G04.01 and G00.03 prerequisites. Only research/handoffs, tools/packet.py, docs/EXCHANGE.md and local review, graph state, evidence and handoff records. CPU only, offline, two Cargo jobs, 120 s and 2 GiB sampled tree RSS per command. Stop at independent review, blocker or 23:40 UTC. No release, live proposal or external action. A separate local fixture commit will identify the exact question source before export.

## Design and source decisions

Use [the existing snapshot schema](../../docs/spec/feedback/gap-v1.schema.json), [routing categories](../../docs/spec/feedback/capabilities.json), [capability inventory](../../registry/capabilities.json) and [pinned source inventory](../../registry/sources.lock.json). The [research interface](../../docs/RESEARCH_INTERFACE.md) distinguishes permission to prepare a local review package from permission to transmit. The [ecosystem protocol](../../docs/ECOSYSTEM_PROTOCOL.md) already incorporates the research template at `6a4b5c47813bae2562486289996d2f348b4a77fe`. Manual exchange suffices. No exchange service, delivery, remote command or new dependency on an orchestration project. No execution of inventory commands.

The [tutorial](../../docs/spec/feedback/gap-0001.json) explicitly excludes live use, and both live triage records have local-only disclosure. Leave those records intact. Use separate synthetic examples with half-lives chosen to give exact fractions. Reserve example:HARMONY/GAP-0100 through GAP-0104 only in the example namespace. The local writer can include the new synthetic protocol, evidence, approved example snapshot and public directory metadata in an offline demonstration. It carries no authorization to distribute any material. The [gap lifecycle](../../schemas/gap/README.md) remains authoritative for live work. No import may append a decision.

## Fixed controls

1. Two isolated stores each convert A to B irreversibly. Initial totals are 1 and 0 mol, with arbitrary initial fraction f of A in the slower store. Half-lives 1 and ½ seconds give retentions ½ and ¼ at 1 s. The shared input hides f. The exact minimum worst absolute point error for A at 1 s is ⅛ mol. Require at most 1/16 mol. Given an independent reading of f with absolute error at most ¼, the sensitivity bound is 1/16 mol. Check analytically with rational arithmetic and an independent 70-digit exponential calculation within 1e−60 mol. Include equal rates, total balance and a too-wide reading. These are engineering fixtures for the packet mechanism. They do not replace the G04.04 counterexample.
2. Select primary by requested capability and matching category, validate every suggested participant against the pinned source and local directory. Both scale loss and identifiability must select the matching candidate. Report unknown licences, evidence limits and exact revisions. An unsupported capability remains unmatched, an explicit local-only instance stays denied, and a duplicate links to the original with scope comparison. Unknown project identities must fail rather than become unmatched. Never route work to GERG.
3. Issue a deterministic self-contained local manifest with inert, relative member names and digests, exact originating commit, original question, protocol, minimal data, disclosure, controls, artifact requested, allowed writes, time and budget. Keep payloads inline so readers need no manifest-directed filesystem operations. Verify each member and all request metadata against local immutable bytes, even after rehashing a changed request. Qualified identities only. No path, URL, recipient, executable or shell command supplied by an import is actionable.
4. A separate synthetic reply must cite the exact request and origin criterion, responder identity, source revision, declared artifact or refusal and limitations. Bind its content digest and reject changes to the immutable envelope, swapped cases, mixed origins, changed thresholds, units and hidden inputs. Even a syntactically valid but scientifically false proposal stays pending independent replay. Record a separate receipt. Never promote a claim or grant permission.
5. Check every allowed and refused case through the CLI. Require zero hidden writes or outbound requests, fail closed for altered local inputs, oversized or malformed UTF-8/JSON, duplicate keys, unsupported fields, numeric ambiguity, path substitution, stale pins or escalation. Exercise at least one original refusal before recovery. Log negative controls separately. Independent read-only reviewers /root/review_baseline and /root/review_numeric.

## Original input pins

LF-normalized SHA-256. The updated authority map is a local planning boundary only.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
297ee3b2c9137aa856e48ce83d3e7101e5cbd02d8d0ba2020b05681c4ed6a1b3  research/task-state.json
7f43e4cfeebd95bb5e1ee5dd4fefa5a839db6cf8118c07ce5820001e12a4c8f1  research/authority.json
28c790a0e9ebdd17833966f275383c04e2b19c2681ea29118a4474d2124d379e  research/reviews/G00.03.md
194ef6336d4d25fe122c946c071ab34c92d61c4d47504d89b80031d89dde1b2c  research/reviews/G04.01.md
9622c27c426a89a4df7226c9731a502042647f82cc91d33ead492dc775d9c35f  research/gaps/catalog.json
d580b4c86c9811aa4f5ec4ff28b4242c436777c005683e28fd0ce52b5385ef4f  research/gaps/README.md
46a152325655b2e22d1db15c24c273946af93e6d5d1221bfa8f320e9c1360349  schemas/gap/event-v1.schema.json
b181cd6c32ab60e682dbd4d515a1c0ae73f67cb38f6b0526686788dbb29434d1  schemas/gap/README.md
348829910e6872d5102b4237a4dc2a6bb3633f96ae4753a81e41fa4120ea2471  crates/harmony-research/src/tutorial.rs
ea24080883bfb21e91217254dc551cdd51e4d1e6491c173de28abfbe0ba66a8d  crates/harmony-research/src/record.rs
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
8c39a5de680f84aa74e940845cde9831b58afc24ddd02c979c6afe4a61216a0b  docs/RESEARCH_INTERFACE.md
f0681a3883765592096020f8c31b63a247443292795d090e8ca68ed51a60859e  docs/GAPS.md
c0ede685d95717891b9d5cc9c3f5548fefcf0bc0d2f52ed99bd71f4e04433a93  docs/GAP_EXAMPLE.md
f2027bea3bcf93fdd55fc9568590dd5553d354b1979c8c379d96c2ed14ac9a49  docs/spec/feedback/gap-0001.json
3f5770423c2a7f6bc3f0b1cbcea3bf274d2c0dca07661c99bbb97e52a3be42cc  docs/spec/feedback/gap-v1.schema.json
aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473  docs/spec/feedback/capabilities.json
4f58168d72c61ad1f350331274ee55482877171ff27cf86764950dd8125b71b9  docs/spec/feedback/capabilities-v1.schema.json
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
1d9f855130f224f5a9749246c8e11c390af5541fdb183746c3e1cf88caf8adbd  research/inventory.md
3132c57b27e9d540d6157467ce1d87db76365836806ae6a6a6ecb7dcc9a61a7f  docs/PROTOCOL.md
d007709b51686f82703944f6085f625a5fa75141c670657b5b746a9b95bec6bd  REFERENCES.md
```
