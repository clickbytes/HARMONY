# G04.05 · Selective replay after a withdrawal

Frozen 13 December 2026 at 01:10 UTC. HARMONY main `f6ea2602056951745b76439dcdac609ad0280b93`, tree `0a8b732f17866508558f2848f58f5cfc261fb2ea`, graph 0.2-proposed. Sole local writer /root leases crates/harmony-research/impact, tests/invalidation, registry/consumers.json, evidence, local scope, integration records and review. /root/review_scope checks the mapping and prerequisites. /root/review_baseline reviews implementation and independent controls. Stop at reviewed disposition, concrete blocker or 02:15 UTC. No edits to prior evidence, model pins, accepted claims, task graph or partner repositories. No execution of replay tasks. Use two offline CPU build jobs, 120 s and 2 GiB sampled process tree per check. Report wall time, sampled process working set and command digests.

## Decision

Can an offline consumer registry detect a changed or withdrawn exact artifact, queue only the affected work and preserve alternative support? Decisions, identities, paths, reasons, order and counts are discrete, with zero permitted discrepancies. No simulation clock, numerical accuracy claim or empirical claim. A stale input suspends reuse in this index. It does not erase historical evidence, formally retract the originating claim or change the graph.

Use 82 local file identities (last 82 rows of the local list below). Each version is the path, LF SHA-256 and HARMONY base revision. Bind the consumer file with a separate digest fixed in the Rust code. Use data only. Do not follow file indirection, update pins from input, load commands from a registry or access a remote. Assume a trusted build and stable, caller-selected checkout. Refuse an unreadable or altered registry. Distinguish changed, unavailable and deliberately withdrawn sources. The mock withdrawal must name the exact current registry and source versions and a bounded reason. A changed context or calibration must be reported distinctly. There is no approval field and no pin update operation.

## Consumers and controls

- Reuse the selected providers for exchange, thermal and hydrogen from G02.05. Confirm the three actual plans and archived report hashes. Preserve the context of each selected step, including the two different pair inputs. The lock, resolver implementation and their review evidence are shared across the three reports. Verify that changing the thermal context alone affects only the thermal report, changing CODATA calibration alone affects only hydrogen and withdrawing the scalar exchange affects exchange and thermal but spares hydrogen.
- Use the declared inputs in the G04.04 replay index and its output hashes. Treat the four-study numerical audit as a unit and the display as a downstream consumer. The scoped conclusion that no point achieves the uniform 0.01 mol limit has two supports, the checked numerical counterexample and the analytical argument in the EI-0001 README. The argument does not depend on the exchange executable. Both share the protocol, frozen example and technical review. Withdrawing only the calculation must keep this conclusion available with reduced support. Withdrawing only the proof must leave the numerical branch. Withdrawing both, or their common premise, must suspend the conclusion. This concerns the counterexample only.
- Exercise the new G06.05 shared law using its entire pinned package, numerical audit and review as one cross-domain comparison. The confirmation and figure are scoped consumers. Only the comparison uses both SI definitions and scalar exchange here. Withdrawing SI must also affect hydrogen. Withdrawing exchange must also invalidate the numerical EI-0001 replay. Keep the two archived displays separately dependent on their own stored data. This registry is selective and covers declared artifact dependencies. It cannot infer unrecorded consumers, the full build environment or every library dependency.
- Use one or more sufficient groups per record. Every member of a group is mandatory. A surviving group retains the record and prevents further invalidation through that record alone. Retain all missing paths and all blocking parents, including shared causes, with no duplicate replay. Return deterministic pending tasks for affected executable checks and displays, and review tasks for unsupported conclusions, with version, reason and provenance. No automatic task execution. A fresh clean check clears the hypothetical queue only.

## Verification and limits

Require the clean inventory, every single withdrawal and every unordered pair to agree with an independent expansion into sufficient source sets. Exercise all 82 actual changed-file cases in isolated copies, including calibration and context, deletions, simultaneous changes and CRLF copies. Require explicit invalidation of unavailable evidence without reading arbitrary manifest paths. Check at least one compound case with a shared provider, repeated runs, permuted events, duplicate events, changed content, malformed, missing or excessive fields, wrong path, version or reason, unreviewed pin update and tampered index. No difference to the old evidence is allowed. Confirm the original G02.05, G04.04 and G06.05 checks still replay unchanged. Stop on any unexpected result and retain failures before correcting local implementation defects.

## Prior work and reuse

[W3C PROV-DM §5.1.8](https://www.w3.org/TR/prov-dm/#term-Invalidation) and [PROV-O](https://www.w3.org/TR/prov-o/#wasRevisionOf) distinguish ending an entity’s availability from recording a successor. These are provenance references. HARMONY restricts reuse without deleting the original and does not claim a PROV serialization. The [G02.05 registry](../../crates/harmony-registry/) already checks selected sources. Its direct refusal alone cannot give a complete downstream replay queue. G04.04 already supplies a replay index, and G06.05 has a real shared dependency. The existing gap journal validates its own transitions. Keep those structures unchanged.

Inspected read-only local LINKZ `6bb4ebf0248f96c51084122420a3de337b0a9f01` and MATTER `4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7` (CC0 root licenses). LINKZ prototype/engine.js computes the closure of alternative support sets. Its draft impact record describes affected records but does not bind the exact HARMONY file pins and selected resolver plans. MATTER analysis/lib/routines.py uses LF source hashes and q0033 distinguishes lineage from inheritance. Adopt those limited ideas locally. No integration with a coordinator, no code copied and no partner action.

## Local input SHA-256, LF

```text
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
cc632724e53e57ec9282e057bcc832dfd5569df2f9bab1e543efa80202646be3  docs/MASTER_GRAPH_PLAN.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
8c39a5de680f84aa74e940845cde9831b58afc24ddd02c979c6afe4a61216a0b  docs/RESEARCH_INTERFACE.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
b64d1ab8dea04f26f83a109add219ea51cf2d8c04f86b0b957c044499dcabd9a  crates/harmony-research/src/lib.rs
be4413dc1c805f367039e5363853c5fd1bcb76538dae0385638c7bd98301f2e5  research/protocols/resolver.md
31de18811049cbd0b8ff8b3779abd0db183a60519aacc32ff4712f4b058dd4fe  tests/resolver/audit.py
0906cd93c78fe598e34522ef068f6d4f53e03033cd94f62dbad6e2b92b1fd740  Cargo.lock
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
0df59a360929306f454d8a23f9f329a09143f7da9a3522a617203104df54468b  crates/harmony-knowledge/Cargo.toml
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
36905bda56ecce4a4ec3d8743fe0c72a9d4885e4d48e8e55d6b8746365b4b84f  crates/harmony-registry/Cargo.lock
9e1d8b34c2d5015c4d92a1a3fe39ab976dce4b9cce86c73a5fb919685fafe279  crates/harmony-registry/Cargo.toml
eddc2392e50d9ddaf98ddda8cc26e33597e8d6b004d407d49a35a33e2c611c01  crates/harmony-registry/src/evaluate.rs
319e84b063ff27871a3092cfd9ad63412a1a2f76495364d2d22e3a487fc15d0f  crates/harmony-registry/src/lib.rs
e489ad5e7519656542abeebc2cb7645c44ca99834f412513e7284f0b222a31aa  crates/harmony-registry/src/main.rs
332fb22683bbe01eba0b910af4c9aeb2a5aa66ccfebefb0838815a05c065639d  crates/harmony-registry/src/plan.rs
348829910e6872d5102b4237a4dc2a6bb3633f96ae4753a81e41fa4120ea2471  crates/harmony-research/src/tutorial.rs
c0ede685d95717891b9d5cc9c3f5548fefcf0bc0d2f52ed99bd71f4e04433a93  docs/GAP_EXAMPLE.md
43c76374049f260f4466e2d029e60bd14785f63518be96a352a4b79e3ff69ecb  docs/MODEL.md
d14342018bce33283585099d370d9d69381b0d27dd4ab1624ff8f34a1700c98d  docs/PROJECTS.md
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473  docs/spec/feedback/capabilities.json
f2027bea3bcf93fdd55fc9568590dd5553d354b1979c8c379d96c2ed14ac9a49  docs/spec/feedback/gap-0001.json
3f5770423c2a7f6bc3f0b1cbcea3bf274d2c0dca07661c99bbb97e52a3be42cc  docs/spec/feedback/gap-v1.schema.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
3d8b747ab81fe2af1d4a745aa5cb6016de93e1c84a0a4ae304a65a49a89f908b  examples/exchange/context.json
11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf  examples/thermal/context.json
5e9f2b5dbf913b25db178e361ad26bb18f9f40430618097f3a68b794de846b8d  knowledge/constants/codata.json
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
753431a4e0906687aa32d32833ebd0381ef4e7aea720aa8f793a5e49ed1e51c3  knowledge/decoders/reference/Cargo.toml
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
3709fcc1acca29ce00ba929ed6afc187a505578435b90a801135554e81be8b48  knowledge/packages/transport/Cargo.lock
f02ed4902d1667a48e1491ec0a09cb1b4daa31dbae054172d7b4f0f87dfc1e00  knowledge/packages/transport/Cargo.toml
5ecc089bfe751cadb00a96847b5434d7b13c240eaa2935b9f8145d82e12688c9  knowledge/packages/transport/compartment.json
339330d3105a7a67cdb451dfdb8611a00af07ca200cec79eb5befe7f428f20c9  knowledge/packages/transport/package.json
0011b8a22d41706dcabe174c913664afc7b8948ea7ffba5f4cbd8f20e8394962  knowledge/packages/transport/slab.json
798d9d0bf6ab299e03cfeab3ba711a8fa34296a79f54d087420cf2670d78da8f  knowledge/packages/transport/src/law.rs
557932951d7fe44978a608adec4af1a3ba4d31bebe9f9ccb6bea65691204bcb3  knowledge/packages/transport/src/lib.rs
dca779352e89012d7b069af3998c09860164df0d74923f15c5d803882b29fbc7  knowledge/packages/transport/src/main.rs
ea797c8f2cb10bb85b73bc2c70cef7c28cb3d70a686f0d461602d736259d8710  knowledge/scale/reduction-pair/Cargo.lock
58ce0818e8f342adda0e5e7d27853109c621c21fc012e65b97575a30a0e89f66  knowledge/scale/reduction-pair/Cargo.toml
648f9acb27a04cf94e6f8fad59b19589be9e2eca9cd96beb05dd7c3736902f75  knowledge/scale/reduction-pair/interval.json
c60e5737b61e532a19dfc5fd6360cb06e333348274c27d5360d0592da90a5d2d  knowledge/scale/reduction-pair/src/lib.rs
3ab1688b2721b329c401b707530d053045a066e9d7f22dcb83a8024835083925  knowledge/scale/reduction-pair/src/main.rs
09e7f36251d790e4a66f0e6d44013642f91466b0315f6d715866f4678dfe393a  knowledge/thermo/src/lib.rs
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374  registry/models.lock.json
046b19bb31162b0ef643706545a5e0ead108fa44bbb7c30fb78ef50e4b48a7d7  registry/source-index.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
5e5cd7eca03bc2670d2f61d92c7fdad7233dd43eb42e99ad05e2923467a0a146  research/ecosystem/EI-0001/README.md
e2294354359a7564466e0e007655c9a3cb91ce89790640a49f343fbd4f081e68  research/ecosystem/EI-0001/audit.py
83778f4cba652c3c3b3ec6fb978cd7f57c4dd15560e6453c2ec36c2b9fe57329  research/ecosystem/EI-0001/protocol.md
4319e0f4f3d201dedcff57e3c4de7b6ed3b8cae29cb258cca7c9a4c900acbe22  research/ecosystem/EI-0001/routing.json
ce8715216e2888ea5810fb3c163d2c5b416c4e585a2253cac956e628a4aed80e  research/ecosystem/EI-0002/audit.py
7268f7cec3da752fbd4feaaaa9e97b0d152e42d5612e6281eb13b627a5bbbd9e  research/ecosystem/EI-0002/controls.py
5581b4458304d2b8867b8c6d8aefecb77d5a87e05386bbf04cf0f5e707dc470a  research/ecosystem/EI-0002/input-review.md
2aa22097b955a4b9a163bf468cf676c8ce4537e54f8350bb763873922a3642f7  research/ecosystem/EI-0002/protocol.md
b720aa1d69ba293dfdc818825d65fd493ea8db3aa3ec5421d27bda1c812df50b  research/ecosystem/EI-0002/reference.py
ba1e32563a4c3647f97cbd0b9d92981057188bfc3012a4486d7cce5914d76fe3  research/ecosystem/EI-0002/reply-review.md
fd0bdd68f562bf574183c73ae83ce0da11133627f43aba18502154fe447396eb  research/ecosystem/EI-0002/transfer.rs
8f296780107d02a3a5da5f48f6c9f02a662af6217ba8de8ffeb44a9d0145694e  research/evidence/G02.04/central-values.json
a850d13a95218bc4f494520ff59bda9da60679b8fff169d1782cc1c36f2ea9c5  research/evidence/G02.05/audit.json
2af8d3157cf51a1b3431b63a34893ab939fb052a65177b17e89764fea940f130  research/evidence/G04.04/audit.json
ca79c3ba02700fc0d4ac75563bab8a2f8ccb582f15aabf70d7f8744acbc667e5  research/evidence/G04.04/split.html
c5e09e79156fe977110326c1c691109e08bc9c29b4048649cd6e0854646bd640  research/evidence/G06.05/confirmation.json
dd2d1cb362794034134727761b9c328033c4183e0d86d9cf3f19710c7660ae95  research/evidence/G06.05/final.json
77d584b590fe23af8349b196470e62b221545f09b2d03ccf1ea143ebcf262d1e  research/evidence/G06.05/ports.html
9351d3257c4cbb16ab9913e2240e43a60150884a10fc4f4967aa82cf318a162f  research/protocols/closed-pair-cli.md
7f3c6a585458aa729be50b98f810f570b1e212a1ba0be666d0ca7758ca188f9f  research/protocols/decoder-reference.md
e50550e11be9893b2c851b79ab6c05b1fb1dacf9cf6d74d3338d278dce1f8694  research/replay-index.json
22d88ed75ba45f78f3683219c84fefef8db9260f730b7c04e72be967543acc14  research/reviews/G01.01.md
7e21eb0155569c7b822c698c94c555f2465c776174994280b1ab94b150f7da9c  research/reviews/G01.02.md
5c6998872511740066bb50addffb114bc4f3e13bdd295205c435274d348b2ffa  research/reviews/G01.04.md
cffc1d2faec40139404e3e3b5c8c0c5bdd8cb1887081ca1b522040124bdea649  research/reviews/G02.01.md
7c72a257a2bd6818dc71555c25302b4b656988879a2cd30837b2632a1cd06812  research/reviews/G02.02.md
1b727265f1a40c49542750a7ab8499896c47e1bf1050a80cd2f08ec73b3c6702  research/reviews/G02.03.md
153a65377cb16f98b7c1a700ba30bc5cbaf8c5a8fe1e0e2b28ad9f552fb3f13c  research/reviews/G02.04.md
3be2c53183ab06affb7afba476f60d47ca6dfe49506e0dcc78636fe56ffb2568  research/reviews/G02.05.md
29af6d3db82c1dbb6e00156b69f2a2af90bf6df8fc70aa0975648c018df42713  research/reviews/G04.04.md
a5da56c8d481053cb8327058d96123bffb5429a7b45d76fc8f197c3f6146a6c5  research/reviews/G06.03.md
d313235a3579afc22e19901963ec6bc7959198a73ccc090317cd0560b8b57fe3  research/reviews/G06.05.md
79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d  research/runs/manifest-index.json
96542a9bb03c64c72ec06f50b3286ded9723cac1eea00efbe40fed33ceb1abdd  schemas/knowledge/artifact-v1.schema.json
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
6f4f3b88d03ff2e95a317b23ba32dd2d2f4f009d8e74d960de9d7cc448afadc6  src/scenario.rs
c570600d2079f4a4b4b9d9d37b4890748175141b69ea22d941c07bab5c6a4d3e  tests/knowledge/exchange.json
c090de794f693d46654d4f9fc970b06c5cf659c71cbca04361ae59ef1f438bce  tests/knowledge/thermal.json
d24216d213e2118d193e64d8047691bea9be8dd369babf00a4abbffdc3b00a4a  tools/packet.py
```

## Adviser input SHA-256, LF

```text
6bbf3bce3c4a328e9e99b49316b99d81a6a61d6edc865d45e2ea4010672f3182  LINKZ/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  LINKZ/LICENSE
9ef73af3909aad7d507e3f59111158d5b8eabf57309eef70f8abdded39ddd6e9  LINKZ/spec/v2/impact.schema.json
0590177cff80fe9af11d79de949518a47bed4965d902ddfc24cad2d119820ef3  LINKZ/prototype/engine.js
d816f976c7363bf5a1db364c57b322d655017588abf79d72ac1b047132f71774  MATTER/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  MATTER/LICENSE
33f9f6ad7395d4f9c2d3cf9b5551d94be44b918b5864d1c9998264c62b019dfe  MATTER/analysis/q0033/run.py
f2e4457c2215b228ee2c9f3fa5f81ff71192e5bcd4ea030558ab6c3f829e1123  MATTER/analysis/lib/routines.py
943bcf443bd358e36f9b7204a3fd38b6a809122c307beb035f318c5538f68911  MATTER/analysis/lib/hostwork.py
```
