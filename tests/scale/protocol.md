# G05.01 · Which quantities survive a two-cell reduction?

12 December 2026 at 22:41 UTC. Graph 0.2-proposed. HARMONY main `cb5275cc68961aa91fb09645be772e031f3d5fe7`, tree `ac50b59bb05d188ed69cf90b596bc820ff58d510`. Local writer /root. Independent technical checks by /root/review_numeric and /root/review_baseline. The map amendment was reviewed by /root/review_scope. The lease covers sdk/scale_bridge, tests/scale, knowledge/scale/README.md and new knowledge/scale/bridge files, local evidence, scope, handoff, status and review only. Preserve the eight existing reduction-pair files under the broader graph output. No partner changes or transmission. End at independent disposition, a blocker or 23:50 UTC. Offline Rust CPU reference, two Cargo jobs, 120 s and 2 GiB sampled process tree per command.

## Fixed question and checks

Can one spatial restriction and conditional reconstruction interface preserve the reported additive quantities while explicitly declining predictions for which those quantities are insufficient? Retain the graph distinction between spatial resolution, temporal sampling, energy description, observable and evolution model. Exercise at least one invalid change to each axis and refuse incompatible requests. No dynamic refinement, coupling algorithm or automatic model selection in this task.

1. The initial fine state consists of two ordered cells. In the chemical example each holds nonnegative whole micromoles of A and B. In the thermal example each holds nonnegative whole millijoules of excess energy relative to the same 300 K reference. These are storage grids for synthetic initial states. Restrict by exact checked sum for each stock into unsigned 32-bit totals. Require zero integer residual, including zero and the representable boundary, and refuse overflow. Amount plus amount is meaningful here. No energy of reaction, energy-amount conversion or temperature summation is assumed.
2. Return an explicit unweighted set of compatible ordered pairs. Use deterministic indexing, no draws or implicit prior. With no additional information include every grid allocation. A supplied bounded reading of the first fraction is allowed only for the existing one-mole, zero-B experiment. A thermal constraint may bound the energy in the first cell. Reject incompatible bounds, unsupported requests for lost fields, unavailable observations and indices outside the set. For total A and B of 0 through 10 µmol and total energy 0 through 20 mJ, enumerate every allocation and compare exactly with independent products of integer ranges. Require complete distinct coverage and P(R(z)) = z for every member. Check full-size cardinalities and endpoint indices without allocating the sets. Show that R(P(x)) can include different states. Record the finite grid limitation explicitly.
3. For the [EI-0001 fixture](../../research/ecosystem/EI-0001/protocol.md), use the existing G04.04 continuous bounds and G01.01 single-cell evolution. Compare the projected fine trajectory at the initial and one-second samples against a pooled prediction. The exact combined A+B total remains 1 mol. Check both rates 1 s⁻¹ against the independently evolved pooled law and the rates 1 and 3 s⁻¹ against the pooled interval. Reject the uniform 0.01 mol point for unequal rates. Include the inappropriate average-rate law at 2 s⁻¹ as a negative control. Check a central reading with radii 0, 30,000, 31,437, 31,438 and 40,000 ppm and a clipped boundary. Require the exact decisions and outward excess ≤ 3e−15 mol of EI-0001. No silent approximation of an unsupported time or different preparation. Verify all 1,001 equally spaced initial fractions in each rate regime with at least 80-digit independent exponential values. Require absolute stock and balance error ≤ 1e−12 mol.
4. For the [insulated thermal pair](../../examples/thermal/context.json) with capacities 2 and 6 J/K, reference 300 K and constant conductance 0.30 W/K, restrict 20 J excess energy. Compare the energy-derived, capacity-weighted mean from the G02.03 temperature decoder with independently evolving the pair at every integer second from 0 to 30. Use the archived 31 samples and additional initial splits from 0 to 20 J in steps of 1 J, including the equilibrium preparation. Require ≤ 1e−12 J stock and balance error and ≤ 1e−12 K mean or temperature error against the analytic solution. Reject the arithmetic mean as a general energy-preserving projection using the archived initial preparation. Require a refusal for an individual cell temperature from the combined energy alone. Do not interpret the weighted mean as either instantaneous cell temperature.
5. Preserve every failed check. Retain the prior G04.04 digest inventory, independent control results, costs and review. A passing result establishes bounded engineering and numerical behavior for these examples. No empirical conclusion, general H2 acceptance, recovery of a hidden state or unconditional partner approval follows.

## Basis and reuse

HARMONY fixes the distinction between projection P and reconstruction R in the [mathematical foundation](../../docs/MATHEMATICAL_FOUNDATION.md). The existing G04.04 crate supplies the point exclusion and interval in femtomoles. The chemistry evaluator and thermal trajectory reuse the closed-pair CPU function. The thermal decoder converts excess energy and total capacity to K. No manifest imports executable instructions. The prior pinned inspections of [FRACTALS](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) and [MATTER](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/docs/SEMANTICS.md) inform the spatial and context checks. No external code is imported, executed or modified. Their source pins match EI-0001.

The [linear lumping criterion](https://academic.oup.com/bioinformatics/article/37/12/1732/6126795) motivates a separate row-space check. For first-order A with a diagonal generator, the sum row stays invariant under right multiplication up to a scalar exactly when the rates agree. The finite-time bound still needs its own calculation. [Calorimetry](https://openstax.org/books/university-physics-volume-2/pages/1-4-heat-transfer-specific-heat-and-calorimetry) gives the energy balance under the fixed heat-capacity assumptions. The [AMRClaw flowchart](https://www.clawpack.org/list/_static/flowcharts/AMRClawMonsterFlowchart.pdf) distinguishes averaging fields onto a coarser mesh from flux correction. Here each cell contains an integrated stock. No field interpolation or flux correction is attempted. These references supply context. No external simulation result is asserted.

## Frozen SHA-256 digests

HARMONY text uses LF normalization. The reviewed state and local map are the pre-evaluation versions. External paths refer to the read-only revisions above, using the same source file digests as EI-0001.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
ea24c20b269f0683d6f9d8ee2e69d43e394c2b9e7e1ba86d997cb3ec6b964117  research/task-state.json
0251c6f59f2189f8dfb272e1925478935b6f52d7b1b6214b4e64d6f428de76e3  research/authority.json
0fba088b40c0afce53bdc8bd7a284b9c87eef35d7ed6f5ca79cd3f3c9f436845  research/reviews/G03.06.md
29af6d3db82c1dbb6e00156b69f2a2af90bf6df8fc70aa0975648c018df42713  research/reviews/G04.04.md
01419214c64d52534724ed652e3a88a886e6dda6334e1e751d8a688c08c90c05  research/results/H1.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
6ac09bcd38dcb5901e238edd3c5f453e32e9bb3254d937c1964c0b3c1da41bfc  docs/VISION.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
a7b596731442322cc85993615b75d4645b41ce2512db92467048d1a8af340290  docs/ECOSYSTEM_PROTOCOL.md
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
e50550e11be9893b2c851b79ab6c05b1fb1dacf9cf6d74d3338d278dce1f8694  research/replay-index.json
83778f4cba652c3c3b3ec6fb978cd7f57c4dd15560e6453c2ec36c2b9fe57329  research/ecosystem/EI-0001/protocol.md
2af8d3157cf51a1b3431b63a34893ab939fb052a65177b17e89764fea940f130  research/evidence/G04.04/audit.json
c60e5737b61e532a19dfc5fd6360cb06e333348274c27d5360d0592da90a5d2d  knowledge/scale/reduction-pair/src/lib.rs
648f9acb27a04cf94e6f8fad59b19589be9e2eca9cd96beb05dd7c3736902f75  knowledge/scale/reduction-pair/interval.json
58ce0818e8f342adda0e5e7d27853109c621c21fc012e65b97575a30a0e89f66  knowledge/scale/reduction-pair/Cargo.toml
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
0df59a360929306f454d8a23f9f329a09143f7da9a3522a617203104df54468b  crates/harmony-knowledge/Cargo.toml
0d36f4773dc754c016c029fbfe0981b5b12559d3299c878bbdea3af6e2e440af  sdk/decoder/README.md
e419a97199a3e1a73120ddb2f7d36556425e534ccae1dc0afa38dd7b06d6d528  tests/decoders/pair.rs
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
823ec5e3dd55133a7499254f7ba413c034d3e4e8e40f8f18eec4d9499b262596  src/lib.rs
11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf  examples/thermal/context.json
3c356c03308e95afacef455ff9e6c845141e61bbc0e031961f133b8bfc50004a  examples/thermal/README.md
301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75  docs/spec/thermal.json
dde7d79ea84194830b8ce3b1546492860e45cbcce0712e1b2e07c9ddd1271c05  research/runs/thermal/trace.csv
9351d3257c4cbb16ab9913e2240e43a60150884a10fc4f4967aa82cf318a162f  research/protocols/closed-pair-cli.md
02e7b40893c74a993a139de7b0f85d8cf2eaea57d544effd576920a514872af4  knowledge/scale/reduction-pair/.gitignore
ea797c8f2cb10bb85b73bc2c70cef7c28cb3d70a686f0d461602d736259d8710  knowledge/scale/reduction-pair/Cargo.lock
5d33f3e01f9dc928c82a4f4196c97ef15efafac253daabca853e1f2a13a55c16  knowledge/scale/reduction-pair/README.md
3ab1688b2721b329c401b707530d053045a066e9d7f22dcb83a8024835083925  knowledge/scale/reduction-pair/src/main.rs
3a53f79e5b27dbcf8e2e364021a0f017f617a67625f41c7def7fc67ac338c0c6  knowledge/scale/reduction-pair/tests/reduction.rs
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
fc6837ce3a46a35b262f4e77bf77ed8eae6b92185c5a3ab149c5cae6baec8831  FRACTALS/HYPOTHESIS.md
be87ac2a782f339913a8dcba0a793b02d3c1158d0bf59141134352cfcb393e5e  FRACTALS/README.md
4d0f49c4dcbb2f0e766e139b38add4dab617a58abeeb19de754c92d40241a6c3  FRACTALS/docs/RESEARCH_PROTOCOL.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
a40598d9dd6e5aee49f62a37af49c8b9bba94edb10e4094510b83d599abd3bd4  FRACTALS/STATUS.md
fe9f5fce9444b6d0f22e04c80200eb9f2941732d59ee4d9b4845159710ac8bc8  FRACTALS/experiments/R00/PLAN.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
d816f976c7363bf5a1db364c57b322d655017588abf79d72ac1b047132f71774  MATTER/AGENTS.md
6f4b446231726798da8bd5668252fd80c2296faa9ac1e60210210bc38520942d  MATTER/docs/SEMANTICS.md
f38d16b2b29a7be8d66a7ccd046ede461295fab9d4582797604f8b6a7e63c7ca  MATTER/REUSE.toml
```
