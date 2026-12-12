# HARMONY — project charter and long-term intent

**Direction:** maintainer-requested strategic clarification, 2026-12-12. This is the project's purpose and design policy, not an accepted new law, model capability, or amended scientific hypothesis. The [four hypotheses](../HYPOTHESIS.md) retain their exact statements and falsifiers. The [task graph](../research/graph-plan.json) retains its original identifiers and acceptance gates.

## 1. Why HARMONY exists

The lab has accumulated many heterogeneous research programmes. Some investigate the inputs and structure of physics; others investigate matter, scale, time, information, energy storage, astronomical reconstruction, or biological organization. Their original boundaries reflect questions and historical choices, not a proven decomposition of reality. HARMONY makes these investigations useful to one another by developing a shared executable scientific knowledge infrastructure and confronting it with concrete simulation problems.

The ambition is to progressively represent and predict physical interactions across accessible spatial, temporal, energetic and organizational regimes with the most general, economical and independently supported models available. It is not a commitment to simulate every degree of freedom, derive all chemistry from a scalar today, or discover life by running a sufficiently long animation. No fixed upper limit is placed on future coverage; every delivered capability has a finite, explicit validity boundary.

The application and its development process are research instruments. A failed, bounded simulation may reveal that a parameter, closure, law, numerical method, measurement or premise is missing. This makes the next investigation more precise than an unconstrained search for new physics. A demonstrated inability to infer a quantity is a useful result. The application is not the final authority on which scientific questions matter; exploratory and independently motivated research remains legitimate.

## 2. Three complementary directions

| Direction | Product | Success |
|---|---|---|
| Scientific knowledge engineering | Versioned executable library: definitions, measured data, decoders, models, interaction kernels, effective descriptions, observations, tests | Explicit information requirements, provenance, independent references and reusable artifacts |
| Simulation and design | HARMONY runtime, SDK, model composer, reproducible CLI and eventual workbench | Correct scoped execution, independently tested model composition, bounded error and cost |
| Research coordination | Gap diagnosis, reviewed task routing, evidence exchange and replay | Better decisions per unit of research effort, with fewer redundant investigations and false closures |

These directions must co-evolve. The library is not a static encyclopedia. A decoder alone is not a simulator, a simulator is not proof of its assumptions, and an orchestration layer is not scientific evidence.

## 3. Generality without imposing a universal theory

The reference profile begins with independently accepted, regime-appropriate physical laws, measured parameters and documented approximations. It does not depend on SEED or FOUNDATION succeeding. The experimental profile admits separately versioned alternatives, including candidates from SEED, AVED, DESSERT, Objectivity or time-matters, only with declared inputs, assumptions, tests and a clear comparison to reference physics.

A compact generator could be a parameter vector, a rule library, an operator or a set of several irreducible roots. SEED investigates such possibilities; FOUNDATION names specific proposed constraints, not a certified axiom of HARMONY; SEED-G exposes the genealogy of laws, parameters and decoder inputs. A one-root result is optional. Every imported equation, table, boundary condition, fitted parameter, decoder choice and numerical approximation contributes information or cost. Encoding a table in digits is not evidence of physical compression.

Where lower-level mechanisms are known, connect them to effective higher-level descriptions via tested scale bridges and closures. Do not equate spatial size with the regime of a law. Where microscopic detail is unavailable, irrecoverable, or unaffordable, expose the ambiguity, use admissible conditional ensembles, or decline the prediction. A common mathematical equation does not establish a common physical mechanism. A shared implementation does not prove a shared origin.

## 4. Applications as independent tests, not predetermined outcomes

- Materials and electrochemistry: predict a known reference cell first, then search for designs under fixed volume, energy, power, lifetime, safety, supply and manufacturing constraints. Report recoverable electrical work and uncertainty, not nominal capacity alone.
- Organization and biology: characterize physical and chemical organization, persistence, compartmentalization and transport. Treat FORMULA-OF-LIFE's proposed threshold as an independent diagnostic and competing hypothesis, not a rule that forces life to appear. Validated nonliving controls and effective models of established cell processes are useful even if no emergent transition is observed. No claim that life is inevitable or that a mathematical threshold is necessary or sufficient for cellular life.
- Nuclear and astrophysical matter: test conservation, reaction/decay populations, heat, fluid and gravitational coupling, then compare synthetic measurements and forecasts with independent observations. A population parcel is not an individual particle; distant present states reconstructed from light are conditional forecasts.
- Fundamental research: ask whether alternative generators reduce the independently required information or improve held-out predictions. A rejection of a candidate is progress; the ordinary simulator continues to work.

The same reference artifact can serve several applications only when its regime and semantics hold for each. An apparent analogy between an ion gradient in a battery and a biological membrane is a reason to compare models, not proof that their constitutive laws or boundary conditions are identical.

## 5. Design principles

1. A useful model starts with a question, observable, regime, available information, tolerance and resource budget, not the most detailed geometry.
2. Discover generality by testing transfer across independent families and held-out cases. Do not hardcode the desired outcome, silently retune, or hide independent domain simulators in adapters.
3. Reuse trusted external standards, public evidence, and existing independent solvers before developing custom ones. Verify licence and applicability. Imported local results are candidates, not privileged evidence.
4. Distinguish reference data, assumptions, derived quantities, empirical support, computation and open conjecture. Preserve provenance, negative results, uncertainty and counterexamples.
5. The research loop is versioned and reviewable. No physical law or input silently changes during a run; no upstream project changes merely because a router suggests it.
6. Keep software ownership distinct from research ownership. A repository may contribute to many packages, and a package may have many sources. Refactor names, merge/split projects, or retire duplicated work only after measured evidence and maintainer authorization.
7. Grow by small end-to-end capability slices, not by constructing every layer and every future library at once. CPU reference first; optimization and UI follow measurable requirements.

## 6. What success means

A first usable HARMONY release must reproduce scoped reference phenomena, expose all inputs and dependencies, reject unsupported compositions, reproduce an independent scale-loss example, exchange a local review packet and replay its outcome. Later capability releases can extend the physical ladder without requiring speculative research to succeed.

Scientific progress is measured per frozen study (independent prediction, falsification, identifiability or validated bound). Engineering progress is measured per fixed task/capability set with acceptance evidence. The overall universe is not a denominator and no percentage of universal physics will be reported. The intended endpoint is a research ecosystem that becomes more coherent and capable through accumulated evidence, even if a single fundamental generator is never found.

## Reading path

[Development path](DEVELOPMENT_PATH.md) · [Research strategy](RESEARCH_STRATEGY.md) · [Application requirements](APPLICATION.md) · [Ecosystem map](ECOSYSTEM_MAP.md) · [Knowledge contract](KNOWLEDGE_CONTRACT.md) · [Operating protocol](ECOSYSTEM_PROTOCOL.md) · [Master graph](MASTER_GRAPH_PLAN.md).
