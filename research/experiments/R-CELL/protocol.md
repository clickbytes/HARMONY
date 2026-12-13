# R-CELL · G07.01 · forward calculation

13 December 2026 UTC, before evaluating the model. Exclusive local writer /root from scope reservation until independent disposition or resource stop. /root/review_scope checks authority, /root/review_numeric and /root/review_baseline independently check scientific arithmetic and implementation. Clean HARMONY main d444ceeb2db30fdd291c8518c3c41646cc4d0fdb tree 497d31b4e08793c053773dd6724182e3365cd919, graph 0.2-proposed. G06.05 accepted. Only the two packet paths, scope entry, evidence, review, iteration, ledger and local handoff/export integration may change. No foreign writes, designs, empirical or release claims.

Can a CPU uniform-particle, lumped-thermal discharge calculation reproduce a separately implemented single-particle model under the same assumptions? Separately, how much accuracy is lost against a model that resolves radial gradients?

## Sources and decision

- Use [Marquis et al.](https://arxiv.org/abs/1905.12553) for the distinction between reduced particle dynamics and electrolyte corrections. Use the [Chen et al.](https://doi.org/10.1149/1945-7111/ab9050) LG M50 study through [PyBaMM's Chen2020 implementation](https://github.com/pybamm-team/PyBaMM/blob/313dd7f5793ae24429b1c5f814bd795637600305/src/pybamm/input/parameters/lithium_ion/Chen2020.py), tag v25.10.2. Include the host's small endpoint OCP correction. Compare against its [SPM](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/SPM.html) and [lumped thermal model](https://docs.pybamm.org/en/v25.10.2/source/examples/notebooks/models/thermal-models.html). Parameters include fits, approximations and model defaults. No fitted uncertainty distribution or cell-by-cell measurements supplied here. Keep upstream notice.
- Read-only AMPERES 3c70de41f113b75216e6a784890a46d7c20329a7 offers a useful **terminal** service load and independently distinguishes evidence from projections. Its P30B geometry and data, synthetic lumped resistance example and different duty leads cannot validate this M50 calculation. No AMPERES code or device data imported. No molecular extrapolation.
- Retain the G06.05 negative result on 12 unequal voltage clamps. Its passive zero-current transport cannot supply these loads. Reuse the SI definitions and reference temperature decoder. Keep the isothermal ideal chemistry and dynamic battery constitutive laws separate. Fixed liquid concentration, closed lithium inventory, unit electron stoichiometry, uniform spherical particles, symmetric activated kinetics and zero entropy heat only. Ignore polarization in the electrolyte, contact loss, side reactions, aging and gradients within a particle in Rust. Account for integrated loss, storage and heat removal.

## Frozen tests and stop

- From the pinned initial concentrations at 298.15 K and fixed bath, discharge positive. Cases are rest (0 A through 600 s), service (2.16 W), reserve (2.16 W limited to 2.5 Ah), slow (0.5 A), fast (5 A), power (10 W). First loaded terminal 3.0 V or 5 Ah delivered unless reserve intervenes. Hard 40000 s horizon. Preserve actual initial and endpoint and every strictly intervening 300 s reading. Never use nominal capacity times nominal voltage for delivered energy.
- Binary64 RK4 at 60, 15 and 3 s, bisect the first bracketed crossing. Constant power uses the low-current root in [0,5] A, refuse loss of bracket or a state outside the concentration domain. Compare **each** resolution with separately installed PyBaMM 25.10.2 uniform profile, IDAKLU rtol and atol 1e-10. Compare regular samples at equal times and each run's own terminal point separately. Require equal stop type and grid, peak absolute differences at 3 s at most 2e-5 V, 2e-5 A, 2e-4 K, 1e-4 Wh, 1e-5 Ah and 0.1 s. Retain all coarser results even on failure. No demand for monotonic error contraction below solver noise.
- At every published Rust sample check total mobile Li in solids plus liquid, opposite electrode transfers and charge / F to 1e-12 mol, cumulative charge and capacity consistency to 1e-7 C, instantaneous load and loss balances to 1e-9 W (current drive to 1e-10 A), stored heat and electrical ledgers to 1e-6 J, service cutoff to 1e-8 V or 1e-8 Ah. Charge, delivered energy, kinetic loss and cooling nondecreasing to 1e-8 in SI. Rest unchanged. Check integrated VI with independent solver, constant-power integral with elapsed time, and reject tampered data, altered source, impossible load and malformed arguments.
- Second comparison, Fickian particles, same five loaded cases, 20, 40 and 80 radial cells per particle. Record refinement at 40 vs 80. Screen transfer at the finest mesh using peak common **regular** voltage difference <=0.010 V and absolute usable Wh difference / Fickian usable Wh <=0.01 and same event. Flag mesh sensitivity if the last refinement changes either observable by over one tenth its allowance. Preserve failures, which limit the approximation without invalidating a matched-equation implementation. These are nominated engineering thresholds. Empirical gate blocked without matched independent observations.
- Produce a versioned Rust crate/CLI, parameter attribution, numerical and negative tests, external trace with pinned script and environment, offline replay, results and independent review. Two Cargo jobs, CPU only, one numerical thread per backend, 120 s process-tree limit per check, 2400 cumulative measured writer check seconds, stop on observed 4 GiB sampled tree RSS, unresolved correctness discrepancy or independent disposition. Sampling is diagnostic. Preserve failures and rerun repairs against these criteria. External software installed separately in scratch only. No automatic download.

## Input pins

SHA-256 of LF UTF-8. AMPERES paths are relative to its own checkout. Solver file pins and environment are separate inventories.

```text
6ac09bcd38dcb5901e238edd3c5f453e32e9bb3254d937c1964c0b3c1da41bfc  docs/VISION.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
cc632724e53e57ec9282e057bcc832dfd5569df2f9bab1e543efa80202646be3  docs/MASTER_GRAPH_PLAN.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
d313235a3579afc22e19901963ec6bc7959198a73ccc090317cd0560b8b57fe3  research/reviews/G06.05.md
a5da56c8d481053cb8327058d96123bffb5429a7b45d76fc8f197c3f6146a6c5  research/reviews/G06.03.md
339330d3105a7a67cdb451dfdb8611a00af07ca200cec79eb5befe7f428f20c9  knowledge/packages/transport/package.json
798d9d0bf6ab299e03cfeab3ba711a8fa34296a79f54d087420cf2670d78da8f  knowledge/packages/transport/src/law.rs
c5e09e79156fe977110326c1c691109e08bc9c29b4048649cd6e0854646bd640  research/evidence/G06.05/confirmation.json
2aa22097b955a4b9a163bf468cf676c8ce4537e54f8350bb763873922a3642f7  research/ecosystem/EI-0002/protocol.md
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
09e7f36251d790e4a66f0e6d44013642f91466b0315f6d715866f4678dfe393a  knowledge/thermo/src/lib.rs
042a4bed1558b8eadeefbfa8320afd83038e824fe98de87877e53372eb4ab8e7  knowledge/decoders/reference/src/lib.rs
717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0  crates/harmony-knowledge/src/lib.rs
204f5ee4c9ba75642a85842e3c3aa4026dc7b3fb82ab8cc6366098ffaa1333f2  knowledge/thermo/Cargo.toml
753431a4e0906687aa32d32833ebd0381ef4e7aea720aa8f793a5e49ed1e51c3  knowledge/decoders/reference/Cargo.toml
0df59a360929306f454d8a23f9f329a09143f7da9a3522a617203104df54468b  crates/harmony-knowledge/Cargo.toml
ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec  registry/capabilities.json
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
153a65377cb16f98b7c1a700ba30bc5cbaf8c5a8fe1e0e2b28ad9f552fb3f13c  research/reviews/G02.04.md
63e793ba49969aeff9403ce02092dc752e6f3b97138dfc645e7931c7bef9f0dd  AMPERES/AGENTS.md
d038844e3e5c7921c9644d741d71c599047b4392ceea36e4ea38c6339046d589  AMPERES/docs/BENCHMARK.md
f0aef364cfe498157abd99597a7f0c703a3f212efc102bd538eb1a6574eb967f  AMPERES/docs/PHYSICS.md
de4dcf18d6071dc3b7c633a005f1191cb79d8f941154603f6d8125c8f772f704  AMPERES/docs/REFERENCE_MODEL_DRAFT.md
69e4ad400ffbe0a546c7dbfdc316caf6c707dd7395966efd8dad85eb3fcffbc5  AMPERES/docs/DYNAMIC_REFERENCE_MODEL_DRAFT.md
ebd247dc1a64cba278c9ea8865b7da59a2b51282a83b086a6f14cf6645998134  AMPERES/docs/REFERENCE_METHOD_LEADS.md
b95eb8bbdd873e34638231dbfb8ec5325fc380a9bbf1d56a7e94d8edc0a8c014  AMPERES/experiments/R03/I-0013/primary.py
0db89924d93cba1c2f05462155b49603445712f6fa4ef9d775d6d8ba08154a67  research/experiments/R-CELL/environment.txt
2ecfc54076dca6f5e1c873d21400eacfc31c2e45fedf9328f2615d17a71c8256  research/experiments/R-CELL/pybamm-files.json
6d212fc6e9e133c65feac7e777336d7e7ff65b5e58d0c0d3537aff668c318472  applications/amperes/reference/NOTICE.md
a49b26632d95b9e4cc5a59dbfd527c7a00685906b9d14f022cafc162ab7d903a  applications/amperes/reference/parameters.json
```
