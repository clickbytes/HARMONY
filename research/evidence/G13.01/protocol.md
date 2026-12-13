# G13.01 · Local release rehearsal only

HARMONY main d19a59da015ef180fe720deeb095e409dae0870d, tree 40c150b9a362ffc1b7af2ee4dd6e827df2181df5, graph 0.2-proposed. Local lease /root 2026-12-13 from 03:43 UTC to technical review or blocker. Scope review /root/review_scope and implementation /root/review_baseline. Use .github/workflows and docs/RELEASE.md plus local map, evidence and reporting. Owner has not selected the project license. Do not write LICENSE, Cargo.toml, existing lockfiles, archives or state events. No release, publish, package upload, tag or hosted dispatch. G13.01 remains open.

## Fixed rehearsal

Can the initial exchange example migrate to the current CLI while retaining archived data and refusing unsupported changes? Source f1423a585a7c1225dcac91bdbedaf72cd587f9f4, existing exchange example unchanged. Use Windows release Rust 1.99, dry local locked offline builds, two jobs and temporary outputs. Exercise root tests, both CLI fixtures and original example. Require original nine-decimal output exactly after LF normalization, identical displayed values on the 31 exchange trace rows, exact fixture units and time grid, historical arithmetic and digest checks via G01.04, fresh two-run arithmetic audit and successful replay using the current executable. Preserve the two original run records. Require exit 2 on unknown scenario version, exit 3 on output reuse, exit 4 on trace alteration. Refuse changed pins. No change in scientific accuracy gates. Record commands, cost, failures and intent to support the root CPU package only.

Record local dependency metadata and missing distribution decisions. Keep existing internal package name, no registry reservation. Add a manual CI entry using [checkout v6.1.0](https://github.com/actions/checkout/releases/tag/v6.1.0), pinned commit d23441a48e516b6c34aea4fa41551a30e30af803 verified by ls-remote. [Manual dispatch](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) only. Allow [locked cache preparation](https://doc.rust-lang.org/cargo/commands/cargo-fetch.html) on hosted runners, then offline fixture replay. No update, caching service or upload. Local results are distinct from hosted CI. Consulted [research-boilerplate](https://github.com/clickbytes/research-boilerplate/tree/6a4b5c47813bae2562486289996d2f348b4a77fe) AGENTS blob c1285a92f68838c14ab00f7ab2fa48c3a320f31e and README a3682f70fdb6cdadfaa6cadb9f8b072dcddcb722. Its release policy stays with that repository.

120 s per command, target sampled RSS <2 GiB and ≤300 s cumulative writer commands. Stop after partial review pending owner decision or earlier on unresolved discrepancy. No migration to an invented future schema. LF SHA-256 of local inputs follows.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
4803054af3ae4aff297dcece39bb483f8c80bf76e0048ac9401d2d1bd13297ad  research/authority.json
0fba088b40c0afce53bdc8bd7a284b9c87eef35d7ed6f5ca79cd3f3c9f436845  research/reviews/G03.06.md
29af6d3db82c1dbb6e00156b69f2a2af90bf6df8fc70aa0975648c018df42713  research/reviews/G04.04.md
f24eb38726d4185e790f71630a6dea1ab2dfdab610aec4d0492b60b1b0ba9605  research/reviews/G05.03.md
eeddebdb35931d516f1796dcc8a70703431862c6de7ea8c9f4fe42d818b4f1cb  Cargo.toml
0906cd93c78fe598e34522ef068f6d4f53e03033cd94f62dbad6e2b92b1fd740  Cargo.lock
373d809772ec68e951749ab8e15ef403d780ca1107efc95c9408d6624e80b34e  examples/exchange.rs
05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d  docs/spec/exchange.json
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
79c4c46ddc2172fe6973c385f205060139e3838192a2bac31332facd4e76590d  research/runs/manifest-index.json
00bd77083fffd9f6d16aa5be6e71e37767328c04f12bfabe2122fba9d706015b  docs/spec/scenario-v1.schema.json
7b3273304e162e67edad48104537e70e0dcd7fd3011dd6640fe166fbd338e15a  docs/spec/run-v1.schema.json
392d968a69d5128212c0b942367c3cc3e55e219967c7f3bc01156444abb5c31a  docs/CLI.md
413da7c0d04437f96eccd782b7c4013a41f21faac23a5d87aaf9b1b734aa5d99  research/baseline.md
3277e56dd14d93466286316431d4b65cdfbacca172b3d0fb297380bc3b46000b  tools/compare_consumers.py
259a7e6abbd55caded3aab5ccce77122cbd5c0a6f4b6a83b043d10ad67863a53  tests/cli.rs
80da7583a31fd6a7a50695f0424309c9e067856102e0fee34a77e152b06114fe  research/evidence/G00.01/exchange.csv
5ff6dc98ee9bc92e676df6b8be82ae470b07e2922f2310e09f1d34ccec133e2a  tools/graph_plan.py
```
