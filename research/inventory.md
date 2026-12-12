# G00.03 · First-slice source inventory

Snapshot on 12 December 2026 against graph `0.2-proposed`, after baseline review. [Exact source and license observations](../registry/sources.lock.json) · [Requirements, candidate interfaces and gaps](../registry/capabilities.json) · [Experiment log](iterations/2026-12-12.md).

The chosen scope is the first offline exchange/thermal pair and its immediate knowledge inputs. The local base commit plus LF-normalized SHA-256 identifies the working artifacts. A Git commit alone would miss uncommitted changes. Preserve this inventory as a snapshot. Later review or a corrected source needs a new linked record. Read commands as evidence labels only.

## Local decision

Use the [reviewed scalar calculation](reviews/G01.01.md) and [input reader](reviews/G01.02.md). The former's 4,186-case optimized diagnostic took 0.538 s including probe compilation and the reference calculation on this host. The latter's four-test replay took 0.441 s with a warm cache. [CLI checks](evidence/G01.03/checks.jsonl) cover local execution and checksum-independent numerical replay. That work was pending independent disposition at inventory time. These costs are observations from separate workloads.

Preserve the two native fixtures. The thermal input lacks the heat capacities and reference needed to reconstruct temperature. Its companion [worked derivation](../docs/PROJECTS.md) supplies a synthetic reference. It is not measured data. G01.04 must keep these assumptions and the independent comparison with the consumer. HARMONY has no selected license at this revision. Distribution is outside scope.

## Public candidate inspections

Use the exact pins in [REFERENCES](../REFERENCES.md). The GitHub connector read public metadata, selected source files or documents, native operating rules and root `LICENSE` at each pin. A 404 for that path leaves license status unknown. A license label here describes the file seen. No third-party implementation, grant or data was imported. All candidates were visible as unarchived during inspection. No program was executed in another repository. External execution costs, compatibility and independent empirical support are unknown.

| Pinned artifact | Reading | Root license probe | Remaining limit |
|---|---|---|---|
| [SEED-G](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/src/seed_g/graph.py) | Source | CC0-1.0 | No compatible executable model or cross-repository replay demonstrated |
| [MATTER](https://github.com/clickbytes/MATTER/blob/4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7/docs/SEMANTICS.md) | Document | CC0-1.0 | No executable adapter verified |
| [FRACTALS](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/SCALE_BRIDGES.md) | Document | Unknown (404) | No approved numerical bridge, license unknown |
| [PRISM](https://github.com/clickbytes/PRISM/blob/0e1f9429df6359a77e59238c7598cd3512f067af/research/R01-qcd/analytic.py) | Source | Unknown (404) | The parameterization differs from the pair and license is unknown |
| [origins-of-organization](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/docs/SIMULATION_FRAMEWORK.md) | Document | CC0-1.0 | No shared transfer test executed |
| [AMPERES](https://github.com/clickbytes/AMPERES/blob/3c70de41f113b75216e6a784890a46d7c20329a7/experiments/R03/I-0013/RESULT.md) | Document | Unknown (404) | No local replay, device law or right to import inferred |

SEED-G supplies an inspectable graph reader. Its expressions remain inert, and its limited schema machinery cannot replace a general scenario reader. MATTER contributes a distinction between the context of a property and its value. FRACTALS and PRISM motivate separate tests of discarded information and parameter sensitivity. The Origins and AMPERES documents motivate different independent workloads. No shared implementation or common mechanism follows from these readings.

No recursive dependencies, candidate routes or private sources were added. GERG is excluded from work and remains historical only. Computational backends and coordination infrastructure are outside this first scientific inventory.
