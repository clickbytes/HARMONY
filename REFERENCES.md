# Research reference map

[Home](README.md) · [Architecture](docs/ARCHITECTURE.md) · [Worked project cases](docs/PROJECTS.md) · [Research questions](docs/GAPS.md)

The original reference snapshot below is retained. The [local routing directory](docs/spec/feedback/capabilities.json) now contains an expanded set of candidate projects, and the [ecosystem map](docs/ECOSYSTEM_MAP.md) explains their provisional roles and first audits. Directory entries are local suggestions, not verified interoperability, assignments or permission. GERG remains a historical reference only and is excluded from active routing.

The first nine commit links reproduce the selections in the [AMPERES lock file](https://github.com/clickbytes/AMPERES/blob/78b7808fa4ce51a1ab20202ca1d0c396dec7da1d/submodules.lock.json). AMPERES revision `3c70de4` retains the same nine Git entries. HARMONY has no installed Git submodules. No dependency has been imported, executed or certified for interoperability by HARMONY.

| Project and revision | Proposed role | First integration check |
|---|---|---|
| [research-boilerplate `6a4b5c47813b`](https://github.com/clickbytes/research-boilerplate/tree/6a4b5c47813bae2562486289996d2f348b4a77fe) | Experiment records and review history | Replay a recorded run and verify the input hashes. |
| [PRISM `0e1f9429df63`](https://github.com/clickbytes/PRISM/tree/0e1f9429df6359a77e59238c7598cd3512f067af) | Parameter identifiability and uncertainty | Find two models that agree on calibration and diverge on a held-out load. |
| [SEED-G `c0584e7f0e12`](https://github.com/clickbytes/SEED-G/tree/c0584e7f0e127f667127c2bdbb1712d8582d86e6) | Typed dependency graphs and input provenance | Reject duplicate keys and broken references. Allow cycles only in the physical graph. |
| [FRACTALS `f59bb59a7b71`](https://github.com/clickbytes/FRACTALS/tree/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293) | Transfers across spatial resolutions | Check conserved totals before and after refining a partition. |
| [MATTER `4c7fbd0b5ddc`](https://github.com/clickbytes/MATTER/tree/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7) | Property context and source lineage | Keep values from different phases or temperatures distinct. |
| [origins-of-organization `d70736dcb358`](https://github.com/clickbytes/origins-of-organization/tree/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1) | Transport and path dependence | Compare two preparation histories under identical final forcing. |
| [TRUTH `fd136de73c56`](https://github.com/clickbytes/TRUTH/tree/fd136de73c56f5c652c0d8c9f3189bf4a91003b5) | Independent validation | Recompute a balance from exported samples without calling the production solver. |
| [ASAP `6d6c13436f10`](https://github.com/clickbytes/ASAP/tree/6d6c13436f10b9c886d2e9b2012d045adb5c9be1) | Measurement selection and observation bias | Compare adaptive and fixed measurement schedules at the same cost. |
| [MOSAIC `f60a9ca472b1`](https://github.com/clickbytes/MOSAIC/tree/f60a9ca472b1fc8933517e81327eaaad5b92ad79) | Partitioning and integration costs | Compare coupled and single-model execution including synchronization and data movement. |

## Evidence behind the mapping

The following links identify source files inspected at the listed revisions. The proposed checks are HARMONY design choices. No result or calibration transfers automatically between projects.

| Source inspected | Transferable practice | What stays in the source project |
|---|---|---|
| [SEED-G graph loader](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/src/seed_g/graph.py) | Reject duplicate keys, identifiers and unresolved references before interpretation. | Its graph schema and interpretation of physical relations |
| [PRISM analytic calculation](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R01-qcd/analytic.py) and [covariance study](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R02/compute_split_covariance.py) | Ask which combinations a measurement constrains and retain uncertainty about correlations. | Its parameters, priors and physical conclusions |
| [ASAP holdout evaluation](https://github.com/clickbytes/ASAP/blob/6d6c13436f10b9c886d2e9b2012d045adb5c9be1/analysis/nebulae/holdout.py) and [acquisition policies](https://github.com/clickbytes/ASAP/blob/6d6c13436f10b9c886d2e9b2012d045adb5c9be1/analysis/bandit-tensor.py) | Evaluate a frozen acquisition policy on independent groups with a fixed budget. | Its astronomical data, selection rules and learned policies |
| [TRUTH independent checker](https://github.com/clickbytes/TRUTH/blob/fd136de73c56f5c652c0d8c9f3189bf4a91003b5/analysis/P-0029-independent-check.py) | Test exported results using a separate analytical calculation. | Its instrument model and numerical thresholds |
| [Origins simulation framework](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/docs/SIMULATION_FRAMEWORK.md) | Carry units, exposure history, uncertainties and observation times across representations. | Its domain experiments and solver-specific inputs |
| [FRACTALS scale bridges](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) and [engine design](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/ENGINE.md) | Test restriction and reconstruction, track discarded information and separate physical scale from mesh refinement. | Its proposed C++ and CUDA engine, geometry and research hypotheses |
| [MATTER overview](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/README.md) | Preserve context. Distinguish an unknown value from an absent, contradictory or inapplicable value. | The relational ledger and its vocabulary |
| [MOSAIC graph protocol](https://github.com/clickbytes/MOSAIC/blob/f60a9ca472b1fc8933517e81327eaaad5b92ad79/framework/README.md) | Separate hard prerequisites from typed evidence links. | Its architecture search and hardware cost model |
| [Research boilerplate example](https://github.com/clickbytes/research-boilerplate/blob/6a4b5c47813bae2562486289996d2f348b4a77fe/iterations/I-0001.md) | Record prediction, method, result and decision independently. | Its record engine and release tooling |

These are source excerpts and design notes. No external solver was run. The nine references do not establish electrochemical performance.

## From a dependency graph to a model

The [SEED-G schema](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/schemas/graph.schema.json) distinguishes relations such as derivation, approximation, coupling and hypothesis. Preserve those distinctions when reviewing a proposed interaction. Only a declared, tested model law may evolve a state.

[SEED `69425004d1ba`](https://github.com/clickbytes/SEED/blob/69425004d1baec92c87928e0598b3451e6bcff36/README.md) is a separate conceptual reference identified from SEED-G's pinned tree. Its introductory material motivates asking which inputs are independently required. A proposed simplification must show what predicts the removed input, where that prediction applies and which independent observation could disprove it. HARMONY adopts no particular SEED physics hypothesis.

## Additional candidates for a general simulator

These four README excerpts were checked at the linked commits. They are separate from the AMPERES lock file. The proposed tests below describe possible uses in HARMONY. No source dependency is required to carry out the tests.

| Reference | Area | Potential use |
|---|---|---|
| [NOVA `bbbd83653542`](https://github.com/clickbytes/NOVA/blob/bbbd836535425d0eae35e9b9288137d500b7ef91/README.md) | Cross-domain controls | Hold the core vocabulary fixed and check whether each adapter smuggles in model-specific decisions. |
| [NOVA-X `f2c50b3fffe6`](https://github.com/clickbytes/NOVA-X/blob/f2c50b3fffe6aeeb2ae7e6bfbdfccd20eefacfac/README.md) | Cost of a requested observable | Compare reduced work against a full reference at the same accuracy. Budgeted representation selection overlaps directly with its research question. |
| [GERG `a1ffccdb0d92`](https://github.com/clickbytes/GERG/blob/a1ffccdb0d928304a10c1696c8800fb41cbd7fdd/README.md) | Information recovery | Test whether a signature survives the observation process before using it for inference. |
| [DFID `27f9379a8cca`](https://github.com/clickbytes/DFID/blob/27f9379a8ccafbd7b481a7ab76dc7b83931df870/README.md) | Time-indexed estimates | Tag measurement epoch and forecast epoch separately. A reconstructed state is model-dependent. |

## Engineering checks independent of a research repository

- Run a recorded trajectory at different playback rates. Check that the timestamps and values remain identical.
- Compare a numerical field to its rendered view and measure solver error independently of rendering cost.
- Test round trips between local and global coordinates before adding spatial views.
- Replay a self-contained offline recording without a live connection to the solver.

## What to reuse first

Start with the Origins scenario conventions, FRACTALS scale checks and NOVA-X cost question. Use MATTER and SEED-G to decide which assumptions and source contexts must travel with a run. Consult PRISM, ASAP and TRUTH when testing observation and inference. Revisit hardware or presentation projects only after the core contract works.

There are three levels of reuse. A pinned document supports a design decision. A test fixture needs a local copy or independent reconstruction, provenance, permission and an expected output. A source integration additionally needs a maintained interface and build tests. Only the first level is claimed here.

Two AMPERES cases also motivate the design. [I-0013](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/experiments/R03/I-0013/RESULT.md) gives two model histories that agree under one current and diverge under constant power. [I-0057](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/experiments/R02/I-0057/RESULT.md) shows how treating coupled losses as independent can change a synthetic feasibility decision. Preserve the observation protocol and the joint parameter set with a study.

## Adoption process

1. Name the missing capability and a small independent fixture. Start with a link when only a method is needed.
2. Check the exact revision, license, attribution, data rights, build requirements and transitive dependencies. Treat code and datasets separately.
3. Prefer a versioned package for a released library. Use a Git submodule only when source access is needed. Record its path, URL, full commit, purpose, update owner and replay command.
4. Initialize only the required path. Preserve offline core tests. Compare output and failure behavior with a local reference before upgrading.
5. Keep AMPERES downstream. Do not introduce a circular checkout by embedding AMPERES inside HARMONY.
