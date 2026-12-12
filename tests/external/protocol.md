# G05.04 · Can a pinned local solver reproduce an independently soluble transport chain?

12 December 2026, 23:32 UTC. HARMONY main `36b48c64842a70af27c592027c3d95b8d7b6ebff`, tree `97e32621eae1b58b3b13cbd950b3509706f81a23`. Graph 0.2-proposed. Local lease for /root as sole writer on adapters/external, docs/EXTERNAL_SOLVERS.md, tests/external, the local map, review, status, handoff and evidence. /root/review_scope checks scope and prerequisites. /root/review_numeric and /root/review_baseline provide independent technical review. Stop at reviewed disposition, a blocker or 00:45 UTC on 13 December. No partner actions. No installations. CPU only, one BLAS thread, 120 seconds and 2 GiB sampled process tree per check, 15 seconds per worker after process creation. Failure or unavailable pins mean explicit refusal or an inconclusive reference.

## Reuse and choice

The [budgeted exchange](../../crates/harmony-runtime/budget/README.md) already distinguishes allowed inputs and refused runs. The [coupled clocks](../../crates/harmony-coupling/README.md) already reconcile opposing transfers. Neither launches a versioned external solver. [G03.02](../network/reference.py) and [G06.01](../chemistry/oracle.py) use installed SciPy DOP853 as an independent ODE reference. Reuse this method through a bounded process. The [isomer](../../knowledge/models/chemistry/README.md) uses the native pair and is a shared-ancestry comparator. The sealed chain below has an independent analytic reference. No new native solver or PDE accuracy conclusion is in this task.

The [audit](../../docs/AUDIT.md) lists Diffsol as a comparator. Its Rust integration would require new dependencies. [FRACTALS](https://github.com/clickbytes/FRACTALS/blob/f59bb59a7b71c535f92929d85f6b4ef9fb8d7293/docs/ENGINE.md) at local HEAD `f59bb59a7b71c535f92929d85f6b4ef9fb8d7293` describes boundaries, budgets and explicit fallback. The inspected validation tool handles graph structure. No root license was identified. [origins-of-organization](https://github.com/clickbytes/origins-of-organization/blob/d70736dcb35847bbc6f27a1c825be9a5d55b1ef1/simulations/fipy_backend.py) at pinned `d70736dcb35847bbc6f27a1c825be9a5d55b1ef1`, local HEAD `7eb73aed8ab06aa130589b0d7594865f4e7a761c`, has a CC0 file and a real 2D/3D FiPy transport backend in µm and µM. Its pulse-wash environment calls for FiPy 4.0.3, SciPy 1.15.3 and NumPy 2.2.4. The present interpreter lacks FiPy and has different versions. Its continuum reference concerns an open advective inlet. No partner code ran, no copying and no pin changes.

The [SciPy method description](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) documents DOP853 and its interpolation. The installed build is identified below. [Python isolation](https://docs.python.org/3.14/using/cmdline.html#cmdoption-I) and [subprocess timeouts](https://docs.python.org/3/library/subprocess.html#subprocess.run) define the local process contract. [SciPy licensing](https://github.com/scipy/scipy/blob/main/LICENSE.txt) and [NumPy licensing](https://numpy.org/doc/stable/license.html) accompany the installed distribution notices. Use the local installations only. No executable redistribution.

## Fixed external workload

A column of N equal, connected cells has total length 1 m and cross-section 1 m². Its ends are sealed. Use N = 4, 8, 16, 32, 64. All data are synthetic, exact by convention. In each cell, P and Q have concentrations in mol/m³. The initial P average is 1/2 + bᵢ with bᵢ = (1/4) sinc(π/(2N)) cos(π(i+1/2)/N), i from 0 to N−1, sinc(z) = sin(z)/z. Q starts at 1 − P. Suppress the mode for the uniform exchange case only. The flux from each cell to its right neighbor equals D times their concentration difference divided by the center distance. Each cell has volume 1/N m³. The shared diffusion rate constant is D N² in numerical SI units. The signed forward reaction rate is kf P − kr Q. Apply it negatively to P and positively to Q.

| Profile | D in m²/s | kf, kr in s⁻¹ | Initial mode |
|---|---:|---|---|
| static | 0 | 0, 0 | present |
| exchange | 0 | 0.15, 0.05 | absent |
| diffusion | 0.01 | 0, 0 | present |
| coupled | 0.01 | 0.15, 0.05 | present |

Independently evaluate the sealed cell-chain eigenmode at 80 or more decimal digits. The mean P is 1/2 without reaction, otherwise 1/4 + (1/4) exp(−0.2t). Add bᵢ times exp(−[kf+kr+4DN²sin²(π/(2N))]t). Q equals 1 − P. This uses the discrete reflecting chain, so it checks time integration separately from spatial approximation. Compare the uniform exchange mean also against the G06.01 isomer executable with 500000 ppm initial product. No temperature, energy or activity is inferred from this chain.

## Criteria fixed before solving

1. Evaluate exactly 20 cases at t = 0, 0.1, 0.25, 0.5, 1, 2 s. Integrate both species directly through SciPy solve_ivp with DOP853, rtol 1e−12 and atol 1e−14 mol/m³. Require absolute error ≤ 1e−10 mol/m³ for every component, including the native comparator where assigned. Require concentrations in [0,1] mol/m³, cell total error ≤ 1e−11 mol/m³ and integrated inventory error ≤ 1e−11 mol. No clipping, correction, missing samples or fallback. Count evaluations, output volume, full process and comparison time.
2. Use a single local process interface with JSON as data. No user-defined paths, programs, functions, grids outside the list, options, engine versions or units. Record the request, exact method settings, artifact hashes and explicit external identity. Pin the interpreter, versions, package source/native file digests and main notices on this host. Compare actual file hashes before importing the numerical packages in the worker. The installation and project code are trusted local prerequisites. This is a reproducibility check with no OS isolation guarantee.
3. Replay each successful result through a fresh worker. Require identical canonical output bytes on this pinned installation, excluding elapsed time from the artifact. Reject unsupported and malformed inputs, versions, source drift, altered outputs even with newly computed hashes, invalid returned arrays, failed processes and partial data. Exercise a real short timeout on the same worker and require no accepted artifact, then rerun the original valid case. Record refusals separately from physical or numerical failure. Preserve evidence and prior attempts. Acceptance covers external interoperability only.

## Host freeze

Raw SHA-256 for the executable, Python DLL and main license files. Package hashes use SHA-256 of sorted UTF-8 lines of POSIX relative path, one space, raw SHA-256 and LF for distribution-listed .py, .pyd and .dll files below each package and its adjacent .libs directory. This scope excludes OS libraries, the standard library, metadata and dynamically added files.

```json
{
  "python": "3.14.7",
  "machine": "AMD64",
  "executable": "4942b86a6597e5aee0128daa00050ed79bc21f6e709a78eb19cbfeb0c2f39ac9",
  "runtime": "0f9857ffdfe010fe6b99328d58c2e3c7472ce75f336bf9c2ad9bd5bca3bce700",
  "numpy": {
    "version": "2.5.4",
    "files": 428,
    "sources": "2d6c30ec00282446f1bcdd9772fd90b932dec9ccc2978c22e1b2c2c585c8ea36",
    "license": "a804dff0ead9fadc5293456410bcbfc32bf024be9c4513459663fb7b442d2341"
  },
  "scipy": {
    "version": "1.18.1",
    "files": 1095,
    "sources": "90d9f87e7ba4a5de9decb44c2fe9648c3917b203b11f9e9cf3820bc5f9576c88",
    "license": "f0f5c56b298ec9795df1199edc328a987242716d14a1bde6813112e22dc15f99"
  }
}
```

## Input SHA-256 with LF normalization

Pre-evaluation local state and scope, then the two read-only adviser revisions above.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
fd8e7d68ec1e2947aff77723a705c94e467743468b8fbc8949e9fa1e5f6d77ae  research/task-state.json
41342119c0238b09d452263c911277c83fa4ee71de0cb54f4112474f892521b9  research/authority.json
ae0a681330231506acb348896bde153e251b3db539fe1f93ce35b0c508d9a648  research/reviews/G03.05.md
80d23b1a02dd01b2065e51262ae857ec957208ef197622774e59e46b35b5af06  research/reviews/G05.02.md
38313d3a595d8f9102384dae29eaca075f0e8cf2acc7a4368dfef7299ab255c2  research/reviews/G06.01.md
b9bec2295d21c6d1377c5ff8c0b1627ab3e0df8474afa68a19a7754a9a02f192  docs/AUDIT.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
d674affca0abfd9d493bfbfac58442060b8a239e7a657d0d6586e5567278ab3b  docs/KNOWLEDGE_CONTRACT.md
0dfd1e630a584ef0b3db38a0d6814aa24945df6da669f2a5ad07ee371d4ca4d2  docs/RESEARCH_STRATEGY.md
fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f  registry/sources.lock.json
3d2c8703cb97e2ffbf39ee0e3b33fef5785e2836ba7f75a6994fa735b80b3acf  crates/harmony-runtime/budget/src/lib.rs
ef15b22da307610f16f2bcd624411708a02acefd86360bf97854c05d714c76f8  crates/harmony-runtime/budget/src/plan.rs
98c8cd651613142a5f7e011f3e043adcff29e1f2c588cfa3c496b8574c1a9fba  crates/harmony-coupling/src/lib.rs
7af71c20a811bf9732f773439991ec655d4dac73abbadcc77a883662de1d7f5c  crates/harmony-coupling/src/domains.rs
4ed9fb254ad452eddbaca29ae81f156261b54d2e665f77bdda270b5798defb84  knowledge/models/chemistry/src/lib.rs
b522e421ad5773f092c47e408839c49f0944d24da632a93617f18b574b96af76  knowledge/models/chemistry/src/main.rs
09e7f36251d790e4a66f0e6d44013642f91466b0315f6d715866f4678dfe393a  knowledge/thermo/src/lib.rs
70228121fa69488de10d50cf9befab5297580ca12d0a423f0df387b027e56ca5  src/exchange.rs
679febf7a399f18a22f60da3e0d5a7302c74cefb2b8bc2c08302346b94e2b4db  tests/chemistry/oracle.py
dc85721491f227542b6bbe9d96f706491498c4333b3e391fc31b41365fe76a1f  tests/network/reference.py
f9c8f07a61c5c0413fd985757306353f718e653faf5eb7dbc0aca15025eefac6  research/evidence/G06.01/audit.json
79abee04a715c4cefdc51872069a1f4a06b1f68198e0489fccc82f83d63d3c5f  FRACTALS/AGENTS.md
30a5e7585e0ec62eec9445fdf9d674d8b681a23b5ba8ec87feeda6f75e17bba0  FRACTALS/docs/ENGINE.md
dc683e0ab2e00da884fe0a48237f7efe510b68a502e2b6be01540b0d0c4aa3e5  FRACTALS/docs/BENCHMARKS.md
c4c8d5ff47688c5114a26ac3da7286e4387b615a1145dfbba5ce76394906d5f9  FRACTALS/docs/SCALE_BRIDGES.md
cada4c02d7b8f89bb76b6b75db6f6a2a31d19115b7f8f7761e6a46f32b917245  FRACTALS/tools/validate_graph.py
bf17928efdeef1b72d25b8a68d8de18895ea87ca33f3e3607d05bde6fae7f8f0  origins-of-organization/AGENTS.md
a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499  origins-of-organization/LICENSE
569b59a09fa7fd2ef5ccb5f391f0ba1aa2d8b9e062c562aa3206896dee26639e  origins-of-organization/docs/SIMULATION_FRAMEWORK.md
3074084f0a8a7979db89c2d6eb35e40f0330d31e62bf030f860163f5e78c9502  origins-of-organization/simulations/fipy_backend.py
72f689a52419b15d82daa4f2da3a901b64ac103585f0a8ebded01f60eaef7da8  origins-of-organization/simulations/pulse-wash/requirements.txt
fcd841ebc18d4a01ab298dac615a4bfc46306125f49cf61ad880a087068f70ab  origins-of-organization/simulations/pulse-wash/resolution-reference/continuum.py
```
