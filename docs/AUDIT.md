# HARMONY readiness audit

12 December 2026 · [Home](../README.md) · [Scope](SCOPE.md) · [Reference map](../REFERENCES.md)

The original findings below describe the checkout before the first commit and remote setup. See the [consistency review](#consistency-review) for subsequent documentation changes. The later [research feedback design](GAPS.md) adds a conceptual SEED reference, hypotheses and documentation fixtures. Its draft files do not change the implementation verdict below.

**Verdict.** HARMONY is a documented design and an analytical Rust prototype. It is ready to specify a small CLI implementation. It cannot yet execute user scenarios, enforce a computation budget, select a resolution, or demonstrate reuse across model families.

This is a local engineering review. There was no HARMONY commit at the time of this review. The exchange implementation inspected has Git blob ID `37f1d576b5ce6595bc01281ad35cfac5127f9432`. The audit changed documentation and a draft JSON Schema only. No scientific validation or external software benchmark was performed.

## Findings in priority order

| Priority | Finding | Action before relying on it |
|---|---|---|
| Before exposing model inputs | Valid finite arguments can produce infinity or silently lose a nonzero component. | Define a supported numeric domain, reject unsupported scales and add edge tests. Check outputs as well as inputs. |
| Before calling it a CLI | Cargo metadata lists a library and an example. There is no application binary, scenario parser, status writer or result verifier. | Implement the first two commands in the [CLI proposal](CLI.md) and test them from a separate directory. |
| Before exchanging files | The scenario schema exists. Status, run manifest and failure records are described in prose. The trace alone omits physical interpretation. | Freeze machine-readable success and error examples, precision, file versioning, hashing and a compatibility policy. Include the adapter inputs needed to recover an observable. |
| Before generality claims | Both sample scenarios use the same normalized trajectory with a factor of 20. Both depend on one closed linear law. | Add a shared-state network, an observable-dependent reduction and an independent discrete model. Demonstrate two independent consumers. |
| Before making performance claims | The interval cap only bounds output size. No execution budget or workload measurements exist. | Report state count, connectivity, events, evaluations, peak memory, wall time and error for the same observable. |
| Before sharing a package | At inspection the checkout lacked an initial commit, remote and license file. The registry name collides with an unrelated package and the local package preview included run artifacts. | Select distribution terms before a registry release. Resolve the package name, restrict packaged files and inspect the actual package list. |

## Analytical checks

With Rust 1.99.0 on Windows, the three existing tests passed in debug and release profiles. Formatting and Clippy passed. All 31 example samples agreed with the analytical B curve to within 5 × 10⁻¹⁰ mol, consistent with printing nine decimal places. A separate local Rust probe passed the numerical values of the thermal scenario directly to the scalar function. The largest absolute deviation in the temperature offsets from the independent mean-and-difference equations was below 10⁻¹⁴ K. This checks arithmetic only. The Rust API documents mol and has no type for J.

### Counterexamples

The following calls can be reproduced with `use harmony_core::exchange;` in a local Rust test. These are synthetic stress cases far outside the example scale.

| Call | Observed on this build | Analytical expectation |
|---|---|---|
| `exchange(f64::MAX, 0., 0., 1., 0.086)` | `Some([inf, 0.0])` | A must remain exactly stationary with zero forward rate and no B. The weighted terms round upward on addition. |
| `exchange(1e250, 0., 1e-200, 1e200, 1.)` | B = 0 | B ≈ 10⁻¹⁵⁰. The rate fraction underflows before multiplication by the stock. |
| `exchange(1e300, 0., 1e-200, 0., 1e-200)` | B = 0 | B ≈ 10⁻¹⁰⁰. The product of rate and elapsed time underflows first. |

A test of total amount alone can miss both small-component failures. Add component-wise comparisons against a scaled or higher-precision reference. A finite-output guard catches infinity but cannot recover a lost small component. No Rust fix is claimed in this audit.

### Draft schema

PowerShell 7.6.6 accepted an ID ending in a newline under the original end anchor. The [draft schema](spec/scenario-v1.schema.json) now excludes every character outside the explicit alphabet. In the follow-up check both examples, zero forward rate and a 64-character ID passed. Eleven adverse inputs were rejected, including newline, uppercase and overlong IDs, missing or unsupported units, extra and duplicate keys, a null, a negative rate, an unsupported model and excessive intervals. Duplicate-key handling depends on the parser. Retain the explicit reader check.

### Packaging and replay

`cargo package --locked --offline --allow-dirty --list` included files under `runs/` in this uncommitted checkout, despite the Git ignore entry. Those files can include local paths and captures. Recheck after a clean commit and before any distribution. The command listed files only. Nothing was published.

The local package name and version match the unrelated [harmony-core 0.1.0 entry](https://docs.rs/crate/harmony-core/latest/features), confirmed by Cargo registry search. A consumer should use an explicit local path or verified source revision. Keep HARMONY as the project name and choose a distinct registry identity if publication becomes a goal.

## Internal overlap

The nine links inherited from AMPERES match the lock and gitlinks. Pinned README excerpts were retrieved for all nine. The original review considered eight additional projects. The [public reference map](../REFERENCES.md) retains the four public entries and the subsequent SEED reference. HARMONY has **zero Git submodules and zero external Cargo dependencies**. Links provide provenance. There is no evidence of automatic interoperability.

- **Origins of Organization** is the closest internal example of carrying a scenario between resolutions. Compare its scenario and recording conventions before designing a new network format.
- **FRACTALS** already specifies a scale hierarchy, conservation checks and loss of information on reconstruction. Its reviewed revision is a design document. A useful contribution here would be small executable counterexamples.
- **NOVA and NOVA-X** cover reuse of a shared representation and minimizing computation for a chosen result. Share the comparison question and controls. Avoid promising a universal optimizer.
- **PRISM, ASAP and TRUTH** give concrete tests for ambiguous states, observation bias and independent reconstruction. Preserve the separation between simulator state and observer access.

## Comparable external solutions

These comparisons use documentation excerpts. No comparative runtime, compatibility or novelty claim follows.

| Existing work | Overlap | Decision for HARMONY |
|---|---|---|
| [Diffsol](https://docs.rs/diffsol/latest/diffsol/) | Rust differential equation solvers, including stiff and non-stiff methods | Compare on the first ODE network before implementing another integrator. |
| [NeXosim](https://docs.rs/nexosim/latest/nexosim/) | Rust discrete-event models, message ports and scheduling | Use the queue example to compare ordering and replay behavior. |
| [Vivarium Core](https://vivarium-core.readthedocs.io/en/latest/tutorials/write_process.html) | Processes interact through shared state and declared ports. | Compare the ownership of a shared transfer before defining a new component API. |
| [MOOSE MultiApps](https://mooseframework.inl.gov/syntax/MultiApps/index.html) | Couples separate physics solves across spatial and temporal scales. | Use its coupling patterns as a reference when a real multi-solver case appears. |
| [OMSimulator](https://openmodelica.org/doc/OpenModelicaUsersGuide/latest/omsimulator.html) | FMI-based co-simulation with connected components from multiple sources | Prefer an adapter for an existing external model over requiring a rewrite. |
| [COPASI](https://copasi.org/Support/User_Manual/Model_Creation/Commandline_Version_and_Commandline_Options/) | Existing command-line simulation of reaction models | Consider an independent small reaction-network comparison. |
| [SED-ML](https://sed-ml.org/) | A standard separating simulation experiments from the model implementation | Compare its model, task and output concepts before freezing a larger format. |

## Decision

Build a small, auditable experiment runner around explicit models. Test whether a cheaper representation preserves the requested answer within the declared tolerance and budget. Keep model validity, numerical accuracy and resource use as separate results. If an existing tool already solves the target problem, compare it against the same fixtures before writing a replacement.

## Consistency review

12 December 2026 · Follow-up documentation review. The table separates changes to the draft contracts from unresolved engineering work. Publishing the source repository does not release a Cargo package, select a license or validate a scientific hypothesis.

| Review finding | Documentation change | Evidence and remaining work |
|---|---|---|
| F and S had conflicting mathematical meanings. | The [notation authority](MATHEMATICAL_FOUNDATION.md) reserves J for signed flow and N for the transfer matrix. | The thermal mapping and interaction guide use the same convention. |
| The planned CLI lacked a single result contract. | The [model contract](MODEL_CONTRACT.md) specifies execution order, units, artifact fields and incomplete runs. | Machine-readable output schemas and the executable remain pending. |
| The gap walkthrough accepted a change of unit, reversed comparison or omitted endpoints. | The [tutorial](GAP_EXAMPLE.md#5-recheck-without-a-harmony-executable) checks protocol identity, preparations and criterion before interpreting the bound. | The unchanged fixture passed. The three altered copies failed, as did changes to the threshold, revision, rates, time, stored value and removal of the fixture. These checks cover one example only. |
| A triaged question could not remain unmatched or record prior work and disclosure. | The [revised snapshot](spec/feedback/gap-v1.schema.json) permits a local unmatched route and requires review context. | Checks accepted a null primary with no advisers and local disclosure. They rejected unmatched export, omitted prior work and a duplicate lacking a link. |
| A bare gap number could collide across projects. | The [research interface](RESEARCH_INTERFACE.md) defines namespace, origin and local ID. | CLI examples include qualified identities. A real resolver and event store still need tests. |
| H1 named an oscillator and electrical network without their own roadmap tests. | The [coverage matrix](VALIDATION.md#coverage-of-the-four-research-hypotheses) and [roadmap](ROADMAP.md) now include both. | Neither family has a working solver in this checkout. |
| Extreme inputs, package contents and a registry collision remain concerns. | The [validation guide](VALIDATION.md) defines regression and distribution checks. | Rust behavior is unchanged. Check package contents again after a clean commit. No registry release is implied. |

### Clean checkout follow-up

After the first commit (`f1423a5`), `cargo package --locked --offline --list` omitted the ignored run captures and build directory. This resolves the earlier listing discrepancy for that clean checkout. Recheck the archive on each release candidate. Cargo still reported missing package metadata. No registry identity or license was selected by this review.

The public source tree contains the analytical Rust example and draft specifications. Its research directory lists HARMONY, AMPERES and 14 public references. The example is a local triage exercise. No external referral or independent scientific acceptance is recorded.
