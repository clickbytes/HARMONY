# G12.01 · Offline research cockpit

13 December 2026 at 01:21 UTC. HARMONY main `8fcab30c1846352aeaac60a2e73d7e25232f0fad`, tree `c2781c9cd4b79d1db8647013fa018b488b238ef6`, graph 0.2-proposed. Sole local writer /root leases apps/cockpit and tests/cockpit plus local scope, evidence, integration snapshot, status and review. /root/review_scope reviews the map and prerequisites. /root/review_baseline and /root/review_numeric review operation and reported values independently. Stop on technical disposition, a blocker or 02:35 UTC. No release, upstream action, file modification by the dashboard, change to a prior study or new physical model. Use two offline CPU build jobs, 120 s and 2 GiB sampled process tree per check. Preserve failed attempts.

## Question and recorded sources

Can a reviewer recover the actual calculations, errors, applicable limits, computing costs, research questions and full iteration tree from a local checkout, including when part of the evidence is absent or corrupt? Keep graph status, numerical verification, mathematical statements and empirical support distinct. No empirical claim. Use the existing graph ledger and G01.04 audit. Check file identities before rendering. Trust the checkout’s application and tools, a stable filesystem and the reviewer’s selected snapshot. Local hashes establish consistency, not authentication.

1. Reproduce the two completed synthetic runs at all 31 observations from 0 to 30 s. Use the archived binary64 stock values as recorded. Evaluate the analytical expectation at 80 decimal digits from the conserved totals and first-order rates (0.15 and 0.05 s⁻¹). Require the G01.04 comparison, including the independent thermal mapping with 2 and 6 J/K, reference 300 K and 0.30 W/K, to pass. Use the original absolute stock limits 1e−14 mol and 1e−12 J. Record the two stock values, references, signed or absolute residuals, units and times. Never invent runtime or measured uncertainty. No interpolation of recorded readouts.
2. Keep G03.05 separate. Show full recorded pipeline wall time, numerical errors and workspace for each combination of two cases and two methods over the three matched one-second repeats. Keep workspace distinct from process RSS. Physical time is independent of browser timing. Never infer speedup or validation from this view.
3. Display counts and detail from 84 tasks, 166 dependencies, state and events with frozen totals 38 core, 28 extension, 18 partner. Preserve the baseline prefix, verify later reviewed events with the graph tool and current review digests. Show eligibility, dependency paths, acceptance and scope. No event or launch from the view. Preserve 10 inventory entries with their historical status and revision. Show both triaged local gaps with actual evidence and closure tests. Omit the tutorial. Provide links to 16 archived studies. Distinguish the eleven example G04.05 incidents from live research. Match all declared tasks, causes, retained branches and orders.
4. Generate deterministic terminal and offline HTML views. Embed escaped data, no manifest code or command execution and no network or remote assets. Test keyboard interaction, navigation, text alternatives and fit at 320 and 1280 CSS pixels. Independently compare every available stock sample, recorded benchmark group, task, gap and example against the source. Require zero missing reports, statuses, units or link targets. Verify browser numbers within the rounding of their displayed digits, and exact counts and identities.
5. Freeze the 52 static source identities, event prefix and denominators before implementation. Exercise altered and missing inputs, wrong digests, duplicate fields, states without events, evidence withdrawal, unsafe paths and text injection. Require a visible diagnostic in CLI and HTML with no substituted data for the affected section. A static export covers its generation time only. Produce the integrated HTML from the reviewed generator after recording acceptance so the snapshot contains that event. Independently verify the exported bytes and repeat the same derivation for later ledger changes. Keep this generated status view outside its own input hashes to avoid a cycle.

## Reuse and references

The existing [pair report](../../research/runs/report.html) and [audit](../../tools/compare_consumers.py) cover two runs. Keep the report intact and reuse the offline audit. The [graph tool](../../tools/graph_plan.py) checks current events and reviews. The cockpit adds the missing connection to questions, benchmark costs, support and evidence. The application is a reader of archived evidence. It does not verify CPU binaries, recompute benchmark timing, authenticate source authors or adjudicate H1–H4.

Read-only LINKZ `6bb4ebf0248f96c51084122420a3de337b0a9f01` (CC0 root) includes a browser view and hypothetical exported scenarios. Its coordinator is unnecessary. DFID `5c6cdb8eae68982785a8ed8f2f96cf93f3f0afa6` distinguishes reception and reference coordinates in [Core contracts](https://github.com/clickbytes/DFID/blob/5c6cdb8eae68982785a8ed8f2f96cf93f3f0afa6/sim/src/Core/Contracts.cs) and checks archived evidence separately in [the evidence test](https://github.com/clickbytes/DFID/blob/5c6cdb8eae68982785a8ed8f2f96cf93f3f0afa6/sim/tests/evidence.py). Its .NET console scope is separate. GitHub returned 404 for the DFID root LICENSE, sim/Cargo.toml and the attempted sim/Core/Contracts.cs location. No reliance on redistribution or missing files. No copied code or partner execution.

Use W3C guidance for [keyboard interaction](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html), [reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) and [meaning beyond color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) as design inputs. This is a bounded functional test, with no full accessibility conformance assertion.

## HARMONY inputs, SHA-256 LF

```text
98f27d0f0d4615ff0d869abba8d279a21cbe080be0ffbb4ea9aecace41fe3a02  research/task-state.json
ac78e28dcc9dabf3ddf776bed71dc3cfef41824cfd74d0fee8ed655a25a4274b  research/task-events.jsonl
c9841cf27f57c2f6a797c02ba5d21a721611b398e53eef504a2b33cd0e9b9ba5  docs/APPLICATION.md
8c39a5de680f84aa74e940845cde9831b58afc24ddd02c979c6afe4a61216a0b  docs/RESEARCH_INTERFACE.md
cc632724e53e57ec9282e057bcc832dfd5569df2f9bab1e543efa80202646be3  docs/MASTER_GRAPH_PLAN.md
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
3277e56dd14d93466286316431d4b65cdfbacca172b3d0fb297380bc3b46000b  tools/compare_consumers.py
5ff6dc98ee9bc92e676df6b8be82ae470b07e2922f2310e09f1d34ccec133e2a  tools/graph_plan.py
29af6d3db82c1dbb6e00156b69f2a2af90bf6df8fc70aa0975648c018df42713  research/reviews/G04.04.md
3be2c53183ab06affb7afba476f60d47ca6dfe49506e0dcc78636fe56ffb2568  research/reviews/G02.05.md
d313235a3579afc22e19901963ec6bc7959198a73ccc090317cd0560b8b57fe3  research/reviews/G06.05.md
194ef6336d4d25fe122c946c071ab34c92d61c4d47504d89b80031d89dde1b2c  research/reviews/G04.01.md
28c790a0e9ebdd17833966f275383c04e2b19c2681ea29118a4474d2124d379e  research/reviews/G00.03.md
51fb2ce1501c9306bdb35aee7a8c65275da8a6cda296d55b8f0bff1e89262055  research/benchmarks/pair.json
5894eb6ed4cc5907a4acd1603856e8fd7288533c6a76b7c7eab6a1e33fddc033  research/benchmarks/switch.json
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d  research/runs/manifest-index.json
80da7583a31fd6a7a50695f0424309c9e067856102e0fee34a77e152b06114fe  research/evidence/G00.01/exchange.csv
5c6998872511740066bb50addffb114bc4f3e13bdd295205c435274d348b2ffa  research/reviews/G01.04.md
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
3d8b747ab81fe2af1d4a745aa5cb6016de93e1c84a0a4ae304a65a49a89f908b  examples/exchange/context.json
9570dd2f03f3b6f25e17b6389748f943e23735a7f075014a89915972c432cf7f  research/runs/exchange/run.json
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  research/runs/exchange/scenario.json
3d8b747ab81fe2af1d4a745aa5cb6016de93e1c84a0a4ae304a65a49a89f908b  research/runs/exchange/context.json
ab4155c2c9dcc1116ef7e87dffd3e9ecc1ff1d39f908f807ef336da009969e41  research/runs/exchange/trace.csv
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf  examples/thermal/context.json
d2693697ef4ba732bc45eaaf7c14f083376fc9e819da3a5c4e910d1e7383a8c2  research/runs/thermal/run.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  research/runs/thermal/scenario.json
11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf  research/runs/thermal/context.json
dde7d79ea84194830b8ce3b1546492860e45cbcce0712e1b2e07c9ddd1271c05  research/runs/thermal/trace.csv
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
22d88ed75ba45f78f3683219c84fefef8db9260f730b7c04e72be967543acc14  research/reviews/G01.01.md
7e21eb0155569c7b822c698c94c555f2465c776174994280b1ab94b150f7da9c  research/reviews/G01.02.md
fc9d7336a1ff9f1dcc93a72cd7207272531e993c47831db43a3899871339ddb9  research/evidence/G01.03/checks.jsonl
d14342018bce33283585099d370d9d69381b0d27dd4ab1624ff8f34a1700c98d  docs/PROJECTS.md
9622c27c426a89a4df7226c9731a502042647f82cc91d33ead492dc775d9c35f  research/gaps/catalog.json
5a3293bb84ad20702dd66676e4ae557f5a1d66906333db5f2275a7b7a1b991af  research/gaps/research/HARMONY/GAP-0002/protocol.md
31973b4d3b4c8fda0ccff50574fdd772259557c7652fdfe266c2e19a9491850b  research/gaps/research/HARMONY/GAP-0002/events.jsonl
f5e41d9b1d6f43fe407fabf64c0e79efffaa63aa0fc14477d780078d80273ed9  research/gaps/research/HARMONY/GAP-0003/protocol.md
1c9b81c224ef838b63acb1242274242f7f3db78af5882944a08668c6888cf166  research/gaps/research/HARMONY/GAP-0003/events.jsonl
feffcbf5a7d9c9535337edcccba09e6d485a764a85177ad25e5c01eddfb372dc  research/iterations/2026-12-12-G03.02.md
fce4fd6fe5f6be8a4316572bae132aa406c904610f1ec08293c0f5610afdd91e  research/reviews/G03.02.md
bdbb06dab218e373cab4ba10102aba56650db33a9a7501ce47ff253234f4f264  research/evidence/G03.02/checks.jsonl
6ef6feed179047989d2c04662058ea77c77749df286aa9a6dd8c786c9c8f07a9  registry/consumers.json
b02e7b3c9ecd9646a28476e19889aaccc0e2e408cab7e7e6476163ace49cd9fb  research/evidence/G04.05/audit.json
f28e4a2c5c551dfe48d1384d7c9f33cd3d73f93cc5a264ab37a985c9bfbda49c  research/reviews/G04.05.md
02050b6e9ce47db6cc22c61fad87417077240d2f2912a09cb24c8ad40916f4b2  research/benchmarks/protocol.md
e70a864602ebc6681a409712ae9cc82c746c4fd523ee12f8654ce73dc5c64091  research/evidence/G03.05/benchmark.json
ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648  research/reviews/G03.05.md
b01763192e31c8e88814153a5a59acd6b909e4181828542eea7a3834bac3c6b3  research/benchmarks/diffusion/column.html
b1537267b4447d683bb311e9590129ef9188d7419a4a21c634b68297e9639991  research/evidence/G02.06/premises.html
709c106d58903543e61204411511984993d95f859e9fb62c1698f5fb9a159d13  research/evidence/G02.07/context.html
5a209eb1e04c07d796e1d76a2cbc642bb02935a6767f093b0468246fa1efd05d  research/evidence/G03.02/network.html
3e0bf38ec4123a665e1cf52e618377330c07db8b2447f05d32de3538f68e11c4  research/evidence/G03.03/events.html
37b0fa5551e13e2eb6f95799ee4bfb33724f1dca2674498d0f45a1b8f7d57e0e  research/evidence/G03.04/families.html
d0f0668e1c80ef831cf9e11dba4a2a1ac937d3bf2c693e725b1548cd3a4b8f83  research/evidence/G03.06/pilot.html
6b81df27ac204b962274926156e5af73d1b4a4a0dd5fa7d72b985000d707e592  research/evidence/G04.03/observation.html
ca79c3ba02700fc0d4ac75563bab8a2f8ccb582f15aabf70d7f8744acbc667e5  research/evidence/G04.04/split.html
fb60844377c0902ab47057fb602c47044182b664e68faaebd71179ae2199007c  research/evidence/G05.02/clocks.html
2545dc3dc7b159bd9dd439a5c4bd2d4d9fe4807f1f931220d3b94bae74c423c9  research/evidence/G05.03/choice.html
f44338b780861e27f48cbf8a1c8fbad8d9750b2695acd591815b019b49e18372  research/evidence/G06.01/equilibrium.html
c0d7843b979feffb83d01f51190f31ec64e0283971435e1e10c96d84e7e21017  research/evidence/G06.03/ions.html
6376eff402502f045e3bd8029ec1d7d8eaaba907818e596029517e08b386b59c  research/evidence/G06.04/dimer.html
77d584b590fe23af8349b196470e62b221545f09b2d03ccf1ea143ebcf262d1e  research/evidence/G06.05/ports.html
f5fb86fef86ad57ec7ba9d6dcbf5e7e318620c2e31716bdfe47cb7644a4a15d5  research/runs/report.html
```

## Adviser inputs

LINKZ SHA-256 LF, followed by DFID Git blob IDs at the revision above.

```text
6bbf3bce3c4a328e9e99b49316b99d81a6a61d6edc865d45e2ea4010672f3182  LINKZ/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  LINKZ/LICENSE
93f2e9b6993f656c401e1dc1df5f22d30515cc642f9939ebbc45528212fbbd82  LINKZ/prototype/app.js
0590177cff80fe9af11d79de949518a47bed4965d902ddfc24cad2d119820ef3  LINKZ/prototype/engine.js
8d5f22ff71dc3d1934221e1caac28ea30188d6fd  DFID/AGENTS.md
bdabf46ea20cf840c79de3c7b9941762eeac1ef6  DFID/README.md
bcabd08448c1b596b57b9561729f760f1047dd55  DFID/sim/README.md
cf5ac6e68216094c15c247bde1a833a1695163e5  DFID/sim/AGENTS.md
235850a46c3e971449ff39de3937abf86f3d1928  DFID/sim/verify.sh
2d3950ae38c610d3982a0ad4a19cdf19261d3c8e  DFID/sim/tests/evidence.py
1277b2a47782c7ae2154dbe8d714c41605a4eaf9  DFID/sim/src/Core/Contracts.cs
```
