# G05.04 · Second numerical attempt

12 December 2026, 23:36 UTC. Same scoped task, lease, budget, systems, input pins and all acceptance limits as the [original protocol](protocol.md). This separate decision precedes the second evaluation. Keep the failed first results.

The first run and replay audit exited 1 when a worker refused the diffusion case at 16 cells. The [unrestricted diagnostic](../../research/evidence/G05.04/initial.json) examines all raw states before the guard. Five cases violate the 10⁻¹¹ mol/m³ local total criterion. Two also violate the 10⁻¹⁰ mol/m³ component criterion. For the 32-cell coupled case the component error exceeds 1.96·10⁻⁷ mol/m³ despite an integrated inventory discrepancy below 2·10⁻¹⁷ mol. Local conservation matters even when exchanges cancel over the column.

## Testable change

The reflecting difference operator has nonpositive eigenvalues bounded in magnitude by 4DN² for this 1 m column. Each interior row has a diagonal of −2DN² and two neighbors of DN². The endpoints have one neighbor. The local reaction operator adds either zero or −(kf+kr) to each spatial eigenvalue because diffusion is identical for P and Q. The highest modes can be excited by floating-point perturbations even with a smooth initial condition.

Keep the same DOP853 method, t_eval, rtol and atol. Impose max_step = 1/max(0.5, 4DN²+kf+kr) seconds, using the numerical SI coefficients. This caps the fastest mode's step times decay rate at one and caps an otherwise unconstrained step at the 2 s horizon. This is a conservative test of numerical sensitivity. It does not isolate a unique cause or establish general stability. Expose the cap in each output. Do not repair concentrations or filter high modes.

Repeat all twenty cases at the original limits and compare successful results against fresh replays and the independent analytic solution. Run the pre-guard diagnostic again and compare the work counts. If a violation remains, preserve it and report this attempt as insufficient.

## LF SHA-256 before this change

```text
9638b938bb21f4f13fa7b2cc188c61b93e862e991a67e0e18d0f6a80404fcbaf  tests/external/protocol.md
c56551982e1a2d09aa7d63a3cc9d1ece9bc31eb2b3a7cc1e0f881713d7aacb51  tests/external/audit.py
49001382ab3affd4816cda60357216af30a3184681345b4835838a8d5497076e  tests/external/stability.py
8e777a214c0a2bc9d1b35592c1281d078187bb96e5554d7e59244e91ea123297  adapters/external/adapter.py
73ab5530313c85969fe6e3c4c82e9e4470b79e2daa8705fe57f1ff166bcd7298  adapters/external/coupled.json
ab9ad5abb4d3df91c6a9da6132d9eeb0491e31888c8deac9b1793725d8fa4657  research/evidence/G05.04/initial.json
```
