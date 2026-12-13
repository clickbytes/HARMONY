# How HARMONY uses independent research

[Home](../README.md) · [Source catalog](../registry/research-submodules.json) · [Git paths](../.gitmodules) · [Review record](../research/iterations/2026-12-13-research-sources.md)

HARMONY is the integration project. A research team develops its model in its own repository. HARMONY selects a particular revision, identifies which part it needs, then checks the result in a specific experiment. The same project can supply an equation to one study and a counterexample to another. Its other claims keep their original status.

**A source can be known exactly while the physics remains uncertain.** A Git commit tells us which files we read. A study tells us what we did with them. Independent evidence tells us how far we can rely on a prediction.

## Follow one result

In the [hydrogen experiment](../research/experiments/R-GENERATOR/README.md), four energy levels constrain the same product of two parameters. We can reproduce the energies without learning the parameters separately.

1. [SEED](../research/seed-audit/README.md) records how candidate formulas were selected. We charge the search history and any information already supplied by the target.
2. [SEED-G](../research/interop/seed-g.md) illustrates how to record dependencies. The hydrogen calculation uses HARMONY's [own Rust decoder](../knowledge/decoders/reference/README.md). The imported graph examples cover diffusion and oscillators.
3. [PRISM](../research/ecosystem/EI-FUNDAMENTAL/protocol.md) informs the question of which combinations can be identified. Requiring a second observable, the radius, exposes 32 failures in 65 synthetic evaluations of the compensated route.
4. [HARMONY's decision](../research/results/generator.md) keeps the reference calculation. The challenge leaves open whether a smaller set of independent inputs can predict unseen measurements.

## Sources used at specific revisions

The first link in each row opens the selected upstream tree. The next opens one exact source file. The last opens HARMONY's account of its use. Each row has an optional checkout at `related/<repository>` using the original GitHub name. Objectivity's repository is `SPECIAL-THEORY-OF-OBJECTIVITY`.

| Project | Source at the pin | Use and limits |
|---|---|---|
| [SEED](https://github.com/clickbytes/SEED/tree/d52415943c928275dd2272ad2275470bfbcd32da) | [High-energy conversion](https://github.com/clickbytes/SEED/blob/d52415943c928275dd2272ad2275470bfbcd32da/experiments/2026-12-07-iter164/short_distance.py) | [Comparison](../research/experiments/R-RG/protocol.md) · Check part of the archived mass conversion against Rust. The simplification of physical inputs remains open. |
| [SEED-G](https://github.com/clickbytes/SEED-G/tree/c0584e7f0e127f667127c2bdbb1712d8582d86e6) | [Diffusion graph](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/data/graphs/diffusion.json) | [Adapter](../research/interop/seed-g.md) · Preserve the joint premises. The graph supplies neither the numerical diffusivity nor the target spread. |
| [AVED](https://github.com/clickbytes/AVED/tree/d17643a4955079bcaeb43b0497193840912726e8) | [Closure calculation](https://github.com/clickbytes/AVED/blob/d17643a4955079bcaeb43b0497193840912726e8/analysis/closure.py) | [Provenance](../research/seed-audit/README.md) · Trace the assumptions of a candidate constraint. It supplies no independent atomic prediction here. |
| [dessert](https://github.com/clickbytes/dessert/tree/81789b50aebfd56a7cdd445c9676792376217fdf) | [Running parameters](https://github.com/clickbytes/dessert/blob/81789b50aebfd56a7cdd445c9676792376217fdf/src/dessert/sm.py) | [Provenance](../research/seed-audit/README.md) · Trace the origin of reused equations and their SEED dependency. A second implementation may share the same inputs. |
| [MATTER](https://github.com/clickbytes/MATTER/tree/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7) | [Temperature record](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/analysis/q0006/manifest.json) | [Adapter](../research/interop/matter.md) · Distinguish a temperature from an interval. A number alone cannot establish the reference frame. |
| [BABE](https://github.com/clickbytes/BABE/tree/fe30eb20a5b51e5de2923928cfb40b16d6d9b906) | [Newtonian force](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/engine/plugins/gravity_newton.py) | [Comparison](../research/benchmarks/gravity/protocol.md) · Cross-check forces on synthetic point masses. The comparison covers neither the whole engine nor its cosmology. |
| [time-matters](https://github.com/clickbytes/time-matters/tree/d5a13735bbb0a6959e480645c4eba931214e0908) | [Clock readings](https://github.com/clickbytes/time-matters/blob/d5a13735bbb0a6959e480645c4eba931214e0908/directions/d5-subsystems/clock-agreement/quantum.csv) | [Comparison](../research/experiments/R-TIME/protocol.md) · Replay 180 archived cases. At finite precision two explanations can still overlap. |
| [Objectivity](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/tree/c9946cb371c8ea8a7d79e251bcbbe72737149b00) | [Duration proof](https://github.com/clickbytes/SPECIAL-THEORY-OF-OBJECTIVITY/blob/c9946cb371c8ea8a7d79e251bcbbe72737149b00/proofs/duration.py) | [Method](../research/experiments/R-TIME/protocol.md) · Identify the classical domain of the argument. Its extension to the quantum test is unproved. |
| [PRISM](https://github.com/clickbytes/PRISM/tree/0e1f9429df6359a77e59238c7598cd3512f067af) | [Sensitivity analysis](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R01-qcd/analytic.py) | [Method](../research/protocols/observation.md) · Ask which parameter combinations a reading can distinguish. Correlations still matter. |
| [FRACTALS](https://github.com/clickbytes/FRACTALS/tree/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293) | [Scale bridges](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) | [Method](../docs/EXCHANGE.md) · Account for information lost when aggregating a state. Reconstructing the original split requires more information. |
| [TRUTH](https://github.com/clickbytes/TRUTH/tree/fd136de73c56f5c652c0d8c9f3189bf4a91003b5) | [Independent calculation](https://github.com/clickbytes/TRUTH/blob/fd136de73c56f5c652c0d8c9f3189bf4a91003b5/analysis/P-0029-independent-check.py) | [Method](../research/protocols/observation.md) · Check exported readings independently. The instrument assumptions in the source stay local to TRUTH. |
| [ASAP](https://github.com/clickbytes/ASAP/tree/6d6c13436f10b9c886d2e9b2012d045adb5c9be1) | [Held-out observations](https://github.com/clickbytes/ASAP/blob/6d6c13436f10b9c886d2e9b2012d045adb5c9be1/analysis/nebulae/holdout.py) | [Method](../research/protocols/observation.md) · Freeze the observation schedule before comparing preparations. No astronomical data enters the test. |
| [origins-of-organization](https://github.com/clickbytes/origins-of-organization/tree/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1) | [Transport scenario](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/pulse-wash/scenario.json) | [Case](../research/ecosystem/EI-0002/protocol.md) · Borrow geometry and timing for a synthetic comparison. The source supplies no calibrated membrane measurement. |
| [Model Context Language](https://github.com/clickbytes/model-context-language/tree/ae08369681fa5c73a3a38e933371fa1dd8eba28e) | [H7 handoffs](https://github.com/clickbytes/model-context-language/blob/ae08369681fa5c73a3a38e933371fa1dd8eba28e/results/h7-first-attempts.jsonl) | [Method](../research/interop/mcl.md) · Test whether a handoff preserves separate decisions. This engineering study supplies no physical input. |

An **adapter** reads selected records. A **comparison** reuses a bounded calculation or archived observations. **Provenance** traces the ancestry of a rule. A **method** informs a local test or limits its interpretation. A **case** provides a starting scenario. The last three roles require no partner code at runtime. Even the adapters and comparisons use separately retained fixtures or local implementations for their offline checks.

## Where the information stops

| What we know | What we still need | Current response |
|---|---|---|
| The diffusion graph identifies the required laws. | A value for diffusivity, a target and the relevant boundary conditions. | Use explicit synthetic inputs for the [worked example](../research/interop/seed-g.md). Withhold unsupported predictions. |
| A conserved total is known. | The original distribution between compartments. | [Return a range](../research/ecosystem/EI-0001/README.md) and ask for an additional reading. |
| Several clocks are compatible within measurement error. | Sufficient precision and probe calibration. | [Retain the alternatives](../research/experiments/R-TIME/README.md) where the error intervals overlap. |
| Three measured cells have constant-current data. | Matched constant-power evidence and a temperature mapping. | [Keep the 9 W decision unresolved](../research/results/battery.md). The request remains local. |

Keep missing values, incompatible measurements and inapplicable quantities distinct. Preserve a failed test and its original threshold. When new evidence arrives, [identify affected studies](../crates/harmony-research/impact/), replay their controls, and record whether a conclusion survives, narrows or must be withdrawn.

## Other programmes and boundaries

The [earlier reference inventory](../REFERENCES.md) and [ecosystem map](ECOSYSTEM_MAP.md) are historical inputs to existing experiments. Their zero-submodule snapshot predates this decision. The table above and the [Git index check](../tools/check_submodules.py) describe the current direct pins. The wider map includes possible contributors, supporting tools and alternative hypotheses.

- **Downstream application.** [AMPERES](https://github.com/clickbytes/AMPERES/tree/3c70de41f113b75216e6a784890a46d7c20329a7) owns its device decisions. HARMONY references [the original cases](AMPERES.md) and keeps its [battery evidence](../research/results/battery.md) separate. AMPERES stays outside the checkout under the [adoption rule](../REFERENCES.md#adoption-process).
- **Alternative explanations.** [mass-confusion](https://github.com/clickbytes/mass-confusion), [time-will-tell](https://github.com/clickbytes/time-will-tell) and [paradox studies](https://github.com/clickbytes/time-matters-paradox-studies) remain reading paths. The [clock protocol](../research/experiments/R-TIME/protocol.md) records why the first two supply no matching comparator.
- **Matter and observation.** [NICEIL](https://github.com/clickbytes/NICEIL), [fate-of-carbon](https://github.com/clickbytes/fate-of-carbon) and [half-life-3](https://github.com/clickbytes/half-life-3) are candidates for future reference and tracer studies. [DFID](https://github.com/clickbytes/DFID) informed [display conventions](../tests/cockpit/protocol.md). Its scientific models and [quasars](https://github.com/clickbytes/quasars) need separate observational tests.
- **Organization.** [FORMULA-OF-LIFE](https://github.com/clickbytes/FORMULA-OF-LIFE), [lifeform-wannabies](https://github.com/clickbytes/lifeform-wannabies), [recurrent-abiogenesis](https://github.com/clickbytes/recurrent-abiogenesis) and its [supplement](https://github.com/clickbytes/recurrent-abiogenesis-supplement) motivate open questions. A transport model alone cannot decide them.
- **Infrastructure.** The [wider map](ECOSYSTEM_MAP.md#core-information-and-computation) covers NOVA, NOVA-X, MOSAIC, LINKZ, research-boilerplate, omnithreads and LAMB. They stay outside this set of scientific checkouts. GERG remains immutable and historical only.

Established external sources retain their own attribution. For example, the [SI and CODATA records](../registry/source-index.json) and the [cell measurements](../research/ecosystem/EI-AMPERES/SOURCES.md) have separate provenance. Cite the original data, the upstream transformation and the HARMONY experiment whenever all three contribute.

## Inspect an optional submodule

A normal clone needs no partner checkout. Use a Git checkout of HARMONY and Python 3.10 or later for the following checks. From the root, the first command verifies the declared paths, the Git index, the source catalog and any initialized checkouts. The second downloads one selected revision. The last requires that exact source locally.

```sh
python -B tools/check_submodules.py
git -c submodule.recurse=false submodule update --init --checkout --depth 1 -- related/SEED-G
python -B tools/check_submodules.py --require SEED-G
```

For any row, substitute the exact repository name in the path and the final check. An absent checkout permits metadata checks only. For each initialized checkout the checker compares the commit, the cited blob and the local file with normalized line endings. It does not execute external programs from the checkouts or validate edits to unrelated files. Local changes to a cited file or a different checkout revision cause a refusal. Keep ongoing source development in the owning project's working copy.

For a deeper audit of four sources, initialize only the listed paths. The second command rechecks the [original audit](../research/seed-audit/sources.json) against the Git objects.

```sh
git -c submodule.recurse=false submodule update --init --checkout --depth 1 -- related/SEED related/SEED-G related/AVED related/dessert
python -I -B research/seed-audit/check_sources.py related
```

**Why avoid recursive checkout?** The 13 scientific sources contain 59 immediate nested Git links, counting repeats. MCL adds one more for prompt-syntax-operators. The pilot needs only MCL itself. SEED-G selects SEED `69425004d1ba`, while the direct SEED study used `d52415943c92`. AVED selects dessert `4e3de7d7e1b0`, while the direct source audit used `81789b50aebf`. Preserve these differences. A nested link can refer to a different experiment or a historical project outside the scope of this review. [Git's submodule model](https://git-scm.com/docs/gitsubmodules) and [path selection](https://git-scm.com/docs/git-submodule) describe how these revisions are stored and retrieved.

## Update ownership

Each upstream team owns its development, evidence and releases. HARMONY maintainers own the selected revisions, local adapters and replay decisions. This follows the [project direction](../research/decisions/DIR-0001.md) and [exchange protocol](ECOSYSTEM_PROTOCOL.md).

1. Identify the specific change needed, the existing result at risk and a test that could fail. Record the upstream project, commit, file, applicable terms and exact scientific assumptions.
2. Compare the candidate with the old version in isolation. Preserve old records. Document conflicts, missing evidence and any change to nested links. Keep the existing selection until review.
3. After approval, update the Git link, catalog and source citations together. Run the offline check with the named source required and replay affected experiments with their original criteria. An upgrade of a source checkout never silently replaces a stored fixture.
4. Record the independent disposition. A new task or claim requires its own evidence. Optional source access confers no upstream write permission.

At the selected commits the root LICENSE files of SEED, SEED-G, AVED, MATTER, BABE, time-matters, Objectivity and origins-of-organization identify CC0 1.0. No root LICENSE was found for dessert, PRISM, FRACTALS, ASAP, TRUTH or model-context-language. Treat reuse terms as unknown there. Check file-level notices and data terms independently before copying or distributing anything.
