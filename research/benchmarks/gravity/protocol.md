# G09.03 · When does a conserved orbit arrive on time?

Local lease /root 2026-12-13 from 03:25 UTC to review or stop, main bfc206115f19088925c1baee003801ed3e4ef091, tree e36ba2ca1a70ec2a014e5190c37639645b5b98f0, graph 0.2-proposed. Scope /root/review_scope, numerics /root/review_numeric and baseline /root/review_baseline. Limit to knowledge/models/gravity, tests/orbits and research/benchmarks/gravity plus map, evidence, review, progress, event and cockpit. No partner actions. G03.04 supplies the separation of energy and phase tests. G03.05 supplies a fixed-work precedent. Neither the scalar spring nor the closed exchange runner handles inverse-square pairs.

## Fixed design

In a planar inertial barycentric frame use assigned total gravitational parameter μ=4×10¹⁴ m³/s² and scale a=10⁸ m. Use μ fractions as mass fractions. This avoids inferring kg from an unmeasured G. Divide positions by a, speeds by √(μ/a)=2000 m/s, time by √(a³/μ)=50000 s, specific energy by μ/a and specific angular momentum by √(aμ). The analytical period is 2π time units. Exact c=299792458 m/s. Synthetic point masses only. No expansion, drag, finite sizes, tidal models, collisions, softening, radiation or relativity.

* Binaries start at pericenter with separation along +x and positive transverse motion. Relative state (1−e,0) and (0,√((1+e)/(1−e))). Fractions (1/2,1/2) and (7/8,1/8), eccentricities 0, 1/2, 3/4. Center positions and velocities.
* Equilateral triples of side one with weights (1/3,1/3,1/3) and (1/2,1/3,1/6), baseline along +x and apex above. Center the vertices. Give each the velocity of uniform counterclockwise rotation at angular speed one. Pairwise acceleration reduces to −position by the center condition. No stability inference.
* Integrate twice around the analytical orbit at N=512, 2048, 8192, 32768 and 131072 steps per period. Use [velocity Verlet](https://manual.gromacs.org/2020.3/reference-manual/algorithms/molecular-dynamics.html#the-velocity-verlet-integrator) with a reused acceleration and symmetric unordered Newtonian pair contributions. Retain 257 equally spaced frames including both ends. Measure first return by linearly interpolating the upward y=0 crossing of body 1 relative to 0 with x positive, after half a period. Compare the measured period with 2π.
* Refuse unknown profiles and unsupported resolutions. Internally reject invalid weight, nonfinite states, separation ≤0.10, speed ≥10⁻⁴ c and μ/(r c²) ≥10⁻⁸. Check the closest point of each relative straight drift segment as well as endpoints. This guards the discrete drift only. No adaptive repair or collision outcome. Include explicit zero, close, crossing, nonfinite and fast controls. Bound native output to the fixed 40 trajectories, ≤2×131072 steps and 257 frames per row. Reject additional CLI inputs.

## Independent tests

Compare sampled positions and velocities to eccentric anomaly inversion via [JPL equations](https://ssd.jpl.nasa.gov/planets/approx_pos.html) converted to radians and differentiated, and [Newtonian Lagrange triangles, §II](https://arxiv.org/pdf/1011.3886). Independently solve the equations with SciPy DOP853 at rtol 2e−13, atol 2e−15 and max step 0.04. Require its peak absolute component discrepancy against geometry below 2e−8 over these two periods. Reuse [BABE gravity_newton](https://github.com/clickbytes/BABE/blob/fe30eb20a5b51e5de2923928cfb40b16d6d9b906/engine/plugins/gravity_newton.py#L65-L136) CC0 contribute function as a separate force and potential comparison, all active with zero support and softening. Use all Rust frames and require 2e−12 absolute scaled agreement. [FRACTALS B01](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/BENCHMARKS.md) motivates binary refinement. Select factor four rather than two for this wider resolution sweep. No tree, external runtime or novel solver claim.

Check maximum absolute component errors in scaled position and velocity, period relative error and peak relative specific energy error. For a qualified row require respectively ≤2e−5, ≤1e−4, ≤1e−5 and ≤1e−6. Require relative angular momentum drift, absolute scaled center and momentum component residuals ≤2e−9 throughout all runs. Check all balances at every native step and independently compare sampled diagnostics. Require all finest rows qualified for complete grid support, report every coarser miss. Require peak sampled position convergence order log(error ratio)/log(4) in [1.8,2.2] for the last refinement of each family. Record failed controls or narrower scope without changing thresholds. No empirical validation.

CPU binary64, two build jobs, ≤120 s per logged command, target ≤600 cumulative writer command seconds and <2 GiB peak sampled process tree. Produce Rust model, pinned comparison, Python independent tests and mutation probes, offline visualization, benchmark and review. Reject altered frames and costs. Preserve failures, stop on unresolved contradiction or disposition.

## Inputs

LF SHA-256. The source copy of BABE lines 65–136 including final LF must match c2455eb0cd895da21b1ed72ed1d679b860dc11eba70565b601619e1444e5af40. The FRACTALS list preserves the G05.01 inventory. AGENTS, README, benchmarks and scale bridges were consulted again. The scope map reflects the new local entry.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
7f1c8d32be6a1c30e11d969ff94a31876cdf6fda4050de852a218e3c11325a8e  research/authority.json
dccf71c009bd3850a6b77cf0c1ed37a9215dfc330124f36626e3740861ab6bc2  research/reviews/G03.04.md
ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648  research/reviews/G03.05.md
3e122f4b471f0331211a0ba3ec62ae26fa585b46b473804ef878b1416adb2043  research/protocols/families.md
bc3e313b1cab28e41119396547ecb9de33248ac503c10533ee09a37f22eba490  knowledge/models/mechanics/src/lib.rs
3d2c8703cb97e2ffbf39ee0e3b33fef5785e2836ba7f75a6994fa735b80b3acf  crates/harmony-runtime/budget/src/lib.rs
86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19  knowledge/constants/si.json
643d7b54921800eeeae6d107825b44f51e306769705428fc4eb120b3fbe6f243  tests/scale/protocol.md
41a61a5b3b1b36586e8d53812b80c6287113a460e74d598966441a04df122510  BABE/engine/plugins/gravity_newton.py
e62cca8df0abc7cd0847f0bb67e95398f6130a93d32274d20ddbadbb7e77d25a  BABE/engine/contract.py
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  BABE/LICENSE
1b0d7a988e4e3fb8ca5928f5cd038c5e18037a50928075b2ffc7ee0aea4fd389  BABE/REUSE.toml
433c7185c721386e410d12cc18640f4fe33ee546017cb7603d508b460827f56f  BABE/AGENTS.md
8e9f5c649c694a44afd0f7f175ba2bd239356a41462d0d225848cd557d80c204  BABE/README.md
f128ecb747ab6570c899b78e7776d2c0ebedf7806f5491c56e5879641fbab974  BABE/build/BRIEF.md
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
fc6837ce3a46a35b262f4e77bf77ed8eae6b92185c5a3ab149c5cae6baec8831  FRACTALS/HYPOTHESIS.md
be87ac2a782f339913a8dcba0a793b02d3c1158d0bf59141134352cfcb393e5e  FRACTALS/README.md
4d0f49c4dcbb2f0e766e139b38add4dab617a58abeeb19de754c92d40241a6c3  FRACTALS/docs/RESEARCH_PROTOCOL.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
a40598d9dd6e5aee49f62a37af49c8b9bba94edb10e4094510b83d599abd3bd4  FRACTALS/STATUS.md
fe9f5fce9444b6d0f22e04c80200eb9f2941732d59ee4d9b4845159710ac8bc8  FRACTALS/experiments/R00/PLAN.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
```
