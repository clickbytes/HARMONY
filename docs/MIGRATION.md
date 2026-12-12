# Roadmap migration — initial crosswalk, pending G00.01 review

The prior roadmap and technical specifications remain in place. This map is a first reconciliation aid, not evidence that G00.01 or a scientific gate is accepted. Original baseline: `d787d48d7c0f656a07cf613f056a0eb1e09d1561`. Check exact task packets and preserve all previous controls before implementation; record any conflict as a decision.

| Original roadmap milestone | Proposed graph location |
|---|---|
| Numerical range and overflow/underflow | G01.01 |
| Scenario, run/status/error formats and strict reader | G01.02–G01.03 |
| Offline CLI, provenance and two interpretations | G01.03–G01.04 |
| Scheduled events, shared-state networks, open transport | G03 (runtime and model families) |
| Mechanical oscillation, electrical algebraic network, discrete queue | G03 (independent families) |
| Cost and resolution limits | G03/G05/G11 |
| Scale comparison and counterexample | G04/G05 |
| Observation, identifiability and inference | G04/G06/G12, scoped domain extensions |
| Domain consumers, search and control | G06/G07/G08/G09; measured optional optimization G11 |
| Manual gap study, local records, routing/export, replay/review | G04 (local), G14 (authorized external responses) |
| Cross-project feedback comparison H4 | G12.04; conditional G14 for actual external participation |

G00.01 must confirm exact individual task IDs, acceptance tests, supported numeric domain, scope of old schemas and outstanding license/toolchain issues. Keep existing H1–H4 in HYPOTHESIS.md and the mathematical/model/validation/research specs authoritative until explicitly reconciled. The installed plan is a development roadmap, not a replacement physical theory. No mass rename, recursive submodule import or upstream modifications. No new implementation tasks accepted by roadmap installation.
