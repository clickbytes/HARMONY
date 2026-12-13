# Gravity · Conservation and arrival time

[Open the orbit viewer locally](orbits.html) · [Frozen cases](protocol.md) · [Rust units](../../../knowledge/models/gravity/README.md) · [Replay](../../../tests/orbits/README.md) · [Scores](../../evidence/G09.03/audit.json)

**Seven runs passed the energy limit and missed another accuracy requirement.** In the circular 7 to 1 case at 512 steps per period, the energy drift was 5.67×10⁻⁹. The largest sampled position error exceeded 55 km against a 2 km limit. Run the viewer at two periods to compare the computed position with the exact return.

| Steps per period | Passing / 8 | Max position, m | Max velocity, m/s | Max period error, s | Max relative energy drift |
|---:|---:|---:|---:|---:|---:|
| 512 | 0 | 29,673,764 | 2,530.90 | 3,843.28 | 8.49×10⁻³ |
| 2,048 | 1 | 2,195,330 | 265.68 | 237.28 | 5.29×10⁻⁴ |
| 8,192 | 4 | 137,222 | 16.65 | 14.82 | 3.31×10⁻⁵ |
| 32,768 | 6 | 8,576 | 1.04 | 0.926 | 2.07×10⁻⁶ |
| 131,072 | 8 | 536 | 0.0650 | 0.0579 | 1.29×10⁻⁷ |

Position and velocity are maximum absolute coordinate errors at 257 samples. The period is the interpolated return of the first pair to the positive horizontal ray. Energy drift uses all integration steps. Across all rows the maximum relative angular momentum drift was 5.18×10⁻¹⁴. Scaled residuals of the center and total momentum per unit mass stayed below 1.91×10⁻¹³ and 3.20×10⁻¹⁴. Position convergence orders for the last refinement ranged from 1.99934 to 2.00098. Both e=0.75 cases required the finest tested resolution.

## Where the independent checks enter

The elliptic calculation inverts E − e sin E = t and differentiates the coordinates using dE/dt = 1/(1−e cos E). A rigid rotation gives the analytical triangle. SciPy DOP853 using BABE forces took 38,668 right-hand-side calls and agreed with the analytical solutions to 1.07×10⁻¹⁰ in scaled components. BABE forces and potential on the Rust frames agreed to 2.67×10⁻¹⁵. The [supplementary replay](../../evidence/G09.03/reduced.json) exploits a separate fact. In these configurations every position can be written as a fixed complex coefficient times the moving baseline. The same relation holds after each kick and drift in exact arithmetic. This gives another way to check the discrete trajectory. It cannot establish the integrator's physical accuracy by itself.

One complete Rust grid used 2,793,472 steps and 4,190,268 pair force evaluations. The 10,280 frames and diagnostics occupy 4,315,983 UTF-8 bytes. [Measured command costs](../../evidence/G09.03/checks.jsonl) include environment and interpreter overhead. Two periods of these symmetric systems provide no guarantee for perturbed triples, prolonged evolution or unresolved close passages. The next useful numerical question is whether shorter steps near pericenter can meet the same timing and conservation gates at lower total cost.
