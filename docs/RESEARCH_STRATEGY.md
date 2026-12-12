# Research strategy — how simulation guides science

Status: strategic guidance for the adopted plan. No new empirical result or frozen hypothesis is created here. [HYPOTHESIS](../HYPOTHESIS.md) remains authoritative for H1–H4.

## Two complementary loops

The engineering loop builds a capability with validated mathematics, numerical checks and repeatable artifacts. The scientific loop asks whether a model predicts an observable in a stated domain, and which observation or intervention would distinguish alternatives. Both loops meet at a bounded simulation, but software correctness does not establish physical truth.

Start with recognized physical descriptions and measurements. Separate discretization, model discrepancy, parameter uncertainty, observation distortion, omitted variables and lack of identifiability. A residual may suggest a missing process only after checking implementation, units, regimes, boundary conditions and prior literature. It does not by itself establish unknown physics.

## Questions that support the long-term direction

| Question | Existing study / task | Evidence required |
|---|---|---|
| Can the same core express several independent interaction families? | H1 / G03.06 | Frozen semantics, independent cases, explicit adapter work, failed families retained |
| Which details may be discarded without changing a stated answer? | H2 / G04.04, G05 | Positive and negative reductions, projected fine and coarse trajectories, memory/uncertainty |
| Does adaptivity save total computation? | H3 / G05.03, G11 | Matched accuracy, fixed baselines, full cost including selection, transfer and verification |
| Does structured gap exchange actually improve research? | H4 / G12.04 | Matched workloads, independent dispositions, false-closure rate and total review cost |
| Can a candidate generator supply more independent predictions with less total imported information? | SEED/SEED-G / G10 | Explicit decoder/rule/data cost, several-root baseline, independent held-out evidence |
| Can shared physicochemical mechanisms transfer across applications? | G06.05, G07, G08 | Fixed artifact identity/semantics, independently sourced domain parameters, independent cases, no hidden retuning |

The last two rows are research directions and proposed comparisons, not additional accepted HARMONY hypotheses. Any new scientific claim requires its own frozen protocol and falsifier. A model trained or selected on a case cannot treat that same case as unseen evidence.

## Generality and emergence

Model a process at the most appropriate level of description. The reference library may contain effective laws for transport, chemical networks, phase behavior, mechanics and other mechanisms. Test whether a higher-level observable can be predicted from independently specified lower-level interactions or closures. Distinguish (1) reproducing a known model, (2) predicting a held-out condition, (3) transferring a shared mechanism, and (4) deriving an effective law. None is automatically proof of a universal generator.

For organization research, compare observed persistence and self-maintenance with passive carryover, aggregation, externally maintained structures and other null explanations. FORMULA-OF-LIFE provides an explicit model-dependent candidate threshold R = r q tau; treat it as an external hypothesis with specified domain and uncertainty. Supercritical expected growth does not imply survival of every realization, and persistence or copying alone is not a sufficient definition of life. Do not implement the threshold as a hidden creation event. Begin with nonliving systems and scoped established cell-process models; broad whole-cell simulation is an optional later capability. Do not optimize organisms for hazardous traits or treat this as an experimental biological intervention platform.

For AMPERES, use the same validated relevant transport and accounting artifacts where admissible, but preserve distinct chemistry, constitutive laws and device boundaries. Define the objective in useful energy/power per volume at a declared load and conditions, with safety, availability, cost, lifecycle and manufacturing constraints. Optimize only against validated or explicitly uncertain surrogate models. Ranking simulations is not physical validation or a guarantee of feasible construction.

## Knowledge gaps as a research portfolio

Classify each gap by affected decision and scope, not project name:

| Class | First action | Potential direction |
|---|---|---|
| Local defect / numerical | Reproduce and test a simpler independent solution | HARMONY / solver maintainer |
| Missing executable knowledge | Search existing law, data, solver or decoder | Knowledge library / SEED-G / domain owner |
| Representation or scale | Construct indistinguishable states or test conserved transfer | MATTER / FRACTALS |
| Missing parameter / identifiability | Determine if the observable can constrain it | PRISM / measurements |
| Observation/model mismatch | Apply instrument, selection and uncertainty models | TRUTH / ASAP / DFID / domain owner |
| Computational limit | Compare same-observable reduced alternatives | FRACTALS / NOVA-X / MOSAIC |
| Conflicting or potentially incomplete physics | Audit assumptions and known theories; freeze discriminating alternatives | SEED / AVED / other appropriate project |

Prioritize a precise measurable blocker over a broad speculative gap. Ask whether a missing value would change a decision at all. Record failed, duplicated, unsupported, declined and unresolved tasks. Allocate bounded resources to independent fundamental exploration so that the application does not artificially constrain all science to its current implementation.

## Evidence and comparisons

Keep reference and experimental model profiles separate, version all inputs, calibrate independently where possible, and use numerical convergence and independent measurements for distinct purposes. Account for covariance and shared source lineage to avoid treating the same observation as replication. Use prospective validation where possible. Clearly report non-identifiability, out-of-domain failures and resource-limited outcomes. Independent review can narrow an accepted result; no negative result may be overwritten simply to maintain an attractive theory.

[Development path](DEVELOPMENT_PATH.md) · [Research interface](RESEARCH_INTERFACE.md) · [Protocol](PROTOCOL.md) · [Validation](VALIDATION.md).
