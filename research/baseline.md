# G00.01 · Baseline and repository reconciliation

**12 December 2026 · Independent review pending · Graph `0.2-proposed`**

The fixed Rust example reproduces the closed-pair solution at all 31 sample times. Four finite inputs outside the example scale return incorrect results. **Keep arbitrary scenario input blocked until G01.01 establishes a supported numerical domain.** This iteration records the baseline and [maps the original milestones](../docs/MIGRATION.md). It changes no runtime, task state or scientific claim.

## Scope and source

| Item | Observed before documentation edits |
|---|---|
| Repository | Local `clickbytes/HARMONY` on `main` at `b4123c6abd8fa2eb746b839aa903013ecef026f1`, tree `a92013a9d17e5f354c3d278ac42ed28d411ea665`. Local `origin/main` matched. No network refresh. |
| Working state | Clean, 53 tracked files, no stash or Git submodules. All tracked input hashes matched the earlier local inspection. No partner source inspected or modified. GERG remains immutable and excluded from routing. |
| Task and authority | G00.01, core, HARMONY, no dependencies. Codex held the sole local writing lease from 18:07:52 UTC for up to 20 minutes. Allowed outputs were this report and `docs/MIGRATION.md`. Stop at independent review. |
| Question | Does the current checkout reproduce the documented example and limitations, and where does each previous milestone belong? |
| Tools | Windows build 19044, x86_64-pc-windows-msvc, rustc 1.99.0 (b940084d7), Cargo 1.99.0 (5f94df478), Python 3.14.7, jsonschema 4.26.0, PowerShell 7.6.6. |
| Resources | Offline CPU, two Cargo jobs, fresh target directory outside the checkout, 120 s per command. Deterministic fixtures. No GPU, peak-memory measurement or performance comparison. |

The [pre-adoption snapshot](../STATUS.md) at `d787d48d7c0f656a07cf613f056a0eb1e09d1561` predates the graph. The present checkout has the same Cargo files, Rust sources, example, [H1–H4](../HYPOTHESIS.md), mathematical foundation, model contract and validation specification. The [audited](../docs/AUDIT.md) exchange blob is still `37f1d576b5ce6595bc01281ad35cfac5127f9432`. Cargo was available on this workstation. The earlier preparation environment lacked it.

Cargo reports one Rust 2024 library, `harmony-core` 0.1.0, and one example, `exchange`, with no third-party Cargo dependencies. The [public function](../src/exchange.rs) takes initial A and B in mol, two constant rates in s⁻¹ and elapsed seconds. Only the fixed [caller](../examples/exchange.rs) produces a trajectory. The CLI, scenario reader, network solver, SDK, knowledge registry and research router remain proposals.

**Distribution.** No tracked license file, manifest `license` or `license-file` was found. Cargo also warned about missing description, documentation, homepage and repository metadata. The clean package contained 55 files, excluded runs and build output, and compiled offline. No package was published. The registry name conflict recorded in the historical audit was not rechecked online. Owner-approved terms, package identity, file selection and release CI remain open under G13.01.

## Reproduction on the clean commit

Run from the root at the pinned commit. RTK 0.42.4 proxied the commands. The harness set `CARGO_NET_OFFLINE=true`, `CARGO_BUILD_JOBS=2`, `CARGO_TARGET_DIR` to an empty scratch location and `PYTHONDONTWRITEBYTECODE=1`. Times include process startup. A zero exit describes the command, independently of any numerical assessment.

| Command | Exit | Wall (s) | Result |
|---|---:|---:|---|
| `git rev-parse HEAD`, `git status --short --branch`, `git stash list`, `git submodule status` | 0 each | 0.042 / 0.044 / 0.041 / 0.372 | Baseline above |
| `git diff --exit-code d787d48d7c0f656a07cf613f056a0eb1e09d1561 HEAD -- Cargo.lock Cargo.toml src examples HYPOTHESIS.md docs/MODEL.md docs/MATHEMATICAL_FOUNDATION.md docs/MODEL_CONTRACT.md docs/VALIDATION.md` | 0 | 0.042 | No change |
| `python tools/graph_plan.py --validate` | 0 | 0.072 | 84 tasks, 166 edges |
| `python -m unittest discover -s tools -p 'test_graph_plan.py' -v` | 0 | 0.090 | 10/10 passed |
| `python tools/graph_plan.py --state research/task-state.json --ready` | 0 | 0.075 | G00.01 only |
| `python tools/graph_plan.py --state research/task-state.json --packet G00.01` | 0 | 0.073 | Planned, ready for preflight |
| `python tools/graph_plan.py --packet G00.01` | 0 | 0.075 | Same task and prerequisites |
| `python tools/graph_plan.py --state research/task-state.json --summary` | 0 | 0.071 | 0/38 core, 0/28 extension, 0/18 partner accepted |
| `python tools/graph_plan.py --state research/task-state.json --ancestors G13.02` | 0 | 0.077 | 36 prerequisites, all core |
| `python tools/graph_plan.py --mermaid` | 0 | 0.072 | Exact working copy match, exact Git blob match after CRLF to LF conversion |
| `cargo fmt --check` | 0 | 0.082 | Clean |
| `cargo test --locked --offline` | 0 | 0.355 | 3/3 tests passed |
| `cargo test --locked --offline --release` | 0 | 0.225 | Same 3/3 passed |
| `cargo clippy --locked --offline --all-targets -- -D warnings` | 0 | 0.189 | Clean |
| `cargo run --locked --offline --example exchange` | 0 | 0.056 | Header and 31 data rows |
| `cargo metadata --locked --offline --no-deps --format-version 1` | 0 | 0.044 | Library and example only |
| `cargo package --locked --offline --list` | 0 | 0.084 | 55 files |
| `cargo package --locked --offline` | 0 | 0.165 | Local build verified, metadata warning |
| `cargo build --locked --offline --lib` | 0 | 0.066 | Library for the separate numerical probe |

## Numerical findings

For the [closed 1:1 pair](../docs/MODEL.md), the initial state is (1, 0) mol and the forward and reverse rates are 0.15 and 0.05 s⁻¹. Conservation reduces the independent reference to relaxation about equilibrium. For each integer second from 0 to 30, Python Decimal at 80 digits evaluated `A = 0.25 + 0.75 exp(−t/5)` and `B = 1 − A`. The unrounded comparison recovered each binary64 value using `Decimal.from_float`. The balance residual is `abs(A + B − 1)` in mol. All values were finite and nonnegative. At 30 s the CSV reported **0.251859064 mol A and 0.748140936 mol B**.

| Output | Frozen component limit (mol) | Max error A (mol) | Max error B (mol) | Balance limit (mol) | Max residual (mol) |
|---|---:|---:|---:|---:|---:|
| Nine-place CSV | 5.0001e−10 | 4.95992e−10 | 4.95992e−10 | 1.00002e−9 | 0 |
| Unrounded API | 1e−14 | 6.02030e−17 | 1.72718e−16 | 1e−14 | 1.66534e−16 |

The printed limit includes half a unit in the last decimal place plus the arithmetic allowance. The ordinary controls passed for zero duration, both rates zero, equilibrium, swapped labels and two half-steps. The latter three checks used 0, 1e−10, 0.1, 1 and 1e6 s with component tolerance 1e−13 mol. Each negative, NaN and infinite input position and overflowing sums were rejected.

### Four local arithmetic failures

The first three calls reproduce the [audit](../docs/AUDIT.md#counterexamples). The fourth isolates a late-time decay. The frozen diagnostic criterion required exact finite stationarity or relative error at most 1e−12 for the designated small stock. Explicit rejection was allowed outside the supported range. All calls returned `Some`.

| Call to `exchange` | Observed (mol) | Analytical target (mol) | Failure in [source](../src/exchange.rs) |
|---|---|---|---|
| `(f64::MAX, 0., 0., 1., 0.086)` | A = ∞ | A = f64::MAX | Line 18 adds two rounded terms and overflows despite zero forward transfer. |
| `(1e250, 0., 1e-200, 1e200, 1.)` | B = 0 | B ≈ 1e−150 | Line 19 loses the rate fraction before multiplying by the total. |
| `(1e300, 0., 1e-200, 0., 1e-200)` | B = 0 | B ≈ 1e−100 | Line 15 loses the rate-time product before evaluating the moved fraction. |
| `(1e300, 0., 1., 0., 800.)` | A = 0 | A = 1e300 exp(−800) ≈ 3.66787e−48 | Lines 14 and 18 round the exponential to zero before scaling by the initial stock. |

All three lost components have 100% relative error. A finite-output guard or a total-only comparison misses them. The diagnostic tolerances above apply only to these fixtures. No general numerical envelope has been established.

<details>
<summary>Reproduce the separate Rust probe</summary>

Save this caller as `probe.rs` in a fresh scratch directory. From the repository root, build the library with `CARGO_TARGET_DIR` pointing to the `target` subdirectory of that scratch directory. From the scratch directory, compile with `rustc --edition=2024 probe.rs --extern harmony_core=target/debug/libharmony_core.rlib -o probe.exe` and run `.\probe.exe` on Windows. The recorded compile and run exited 0 in 0.124 s and 0.020 s. The four stress tests print observations for comparison with the table. The ordinary controls use assertions.

```rust
use harmony_core::exchange as ex;

fn main() {
    for s in 0..=30 {
        let [a, b] = ex(1., 0., 0.15, 0.05, s as f64).unwrap();
        println!("{s},{a:.17e},{b:.17e}");
    }
    for (name, value) in [
        ("max", ex(f64::MAX, 0., 0., 1., 0.086)),
        ("fraction", ex(1e250, 0., 1e-200, 1e200, 1.)),
        ("product", ex(1e300, 0., 1e-200, 0., 1e-200)),
        ("tail", ex(1e300, 0., 1., 0., 800.)),
    ] {
        println!("{name} = {value:?}");
    }
    assert_eq!(ex(4., 1., 3., 1., 0.), Some([4., 1.]));
    assert_eq!(ex(4., 1., 0., 0., 5.), Some([4., 1.]));
    for t in [0., 1e-10, 0.1, 1., 1e6] {
        let [a, b] = ex(1., 3., 3., 1., t).unwrap();
        assert!((a - 1.).abs() <= 1e-13 && (b - 3.).abs() <= 1e-13);
        let [a, b] = ex(4., 1., 3., 1., t).unwrap();
        let [l, r] = ex(1., 4., 1., 3., t).unwrap();
        assert!((l - b).abs() <= 1e-13 && (r - a).abs() <= 1e-13);
        let [p, q] = ex(4., 1., 3., 1., t / 2.).unwrap();
        let [p, q] = ex(p, q, 3., 1., t / 2.).unwrap();
        assert!((a - p).abs() <= 1e-13 && (b - q).abs() <= 1e-13);
    }
    for x in [-1., f64::NAN, f64::INFINITY] {
        for i in 0..5 {
            let mut args = [1.; 5];
            args[i] = x;
            let [a, b, k, r, t] = args;
            assert!(ex(a, b, k, r, t).is_none());
        }
    }
    let m = f64::MAX;
    assert!(ex(m, m, 1., 1., 1.).is_none());
    assert!(ex(1., 1., m, m, 1.).is_none());
    println!("ordinary controls passed");
}
```

</details>

## Structural checks and limits

Both Python Draft 2020-12 validation and PowerShell `Test-Json` accepted the exchange, thermal, capability and gap fixtures in [docs/spec](../docs/spec/). The 34 project IDs were unique and the tutorial matched its listed route. The analytical half-separation `(exp(−1) − exp(−3))/2` was 0.159046186401789 mol, consistent with the [tutorial](../docs/GAP_EXAMPLE.md) within 1e−12 mol and above its 0.01 mol limit. This checks an example calculation only. The original scan found no missing local files among 312 relative Markdown links. Remote targets and anchors were outside that scan.

The [graph helper](../tools/graph_plan.py) checks structure. Temporary copies with a single mutation each gave the following results. For graph mutations use `python tools/graph_plan.py --graph COPY --validate`. For state mutations use `python tools/graph_plan.py --state COPY --ready`.

| Change in a scratch copy | Exit | Assessment |
|---|---:|---|
| G14.01 authorization requirement set to boolean false | 2 | Correct rejection |
| Same flag set to the string `"false"` | 0 | Wrong type accepted by the truth test on line 50 |
| G14.01 advisers replaced by `["GERG"]` | 0 | Lines 48–51 check ownership but omit advisers |
| G00.01 state set to null | 1 | Unhandled AttributeError on line 91 |
| G00.01 marked accepted with only an engineering outcome | 2 | Correctly rejected the missing review reference |

The canonical graph contains neither the malformed flags nor a GERG adviser. Retain the failures for G00.04. A route grants no external authority. [Release scope](../docs/MIGRATION.md#decisions-to-preserve-or-review) also needs a decision on G04.05.

## Evidence identifiers

SHA-256 of exact local input and output bytes, except the mapping explicitly normalized to LF. The commit and tree above identify every tracked input. Windows line endings and local build paths can affect byte identity. Use the numerical bounds for comparisons across hosts.

```text
407b7cbf3607962ea14becea1f9db87e1693de24d5feadd1c6d523d92841c11c  Cargo.toml
7bcc0a8dd8cb6953218c43cd55d5ebee8c578c744b084665e56caf862bf6cd47  Cargo.lock
beba7b01675bf85f3cdf1f2d97f5cdcca9290f91c20c9155cbd1650b0c46cca1  src/lib.rs
2816b48dedf73733a4984a9b069988725bff72d94f732095c64c9f2a86257a7d  src/exchange.rs
fd3ff9bdf3a3fcc0705c72e8c0f01c78524f6f0aeb8a16c073e9fe6446ecde89  examples/exchange.rs
846c976a887221c36abb12da8499cfc3b025a6361c898bceea2bce226b2bebe1  tools/graph_plan.py
4dc4c2ab2ab5a500730b9fa015265897e26d9f8f9348386614a77d6f600ccb02  tools/test_graph_plan.py
f821a5693b0f28023ae429dd3aba8bc202c28e6d34841a03d0036cb85e156748  research/graph-plan.json
5ed8c0c588be79643f5cf08f305d12ccb851ea85ae1efa8b84312059842998fe  research/task-state.json
4884e3200f2444a70692cf582aa11fe597a9a5af90fdee6e8dbd47d3009d8560  lease.json (local)
80da7583a31fd6a7a50695f0424309c9e067856102e0fee34a77e152b06114fe  example CSV (stdout)
80c74b01382fd7de6ba864a1714521afe29417bfdf3b4b651ace2b935468edda  probe stdout
8b0838487bd3ce47bcf039f156058c4b7d86cacfb36efdbadf18fc439fb66210  generated Mermaid (CRLF)
7645ea8f16f7675641bf23350b0f3d324327f20019bdfcfe8081a6f736e23652  target/package/harmony-core-0.1.0.crate
49453fff84e5a0299c643bb6bbea1817eb4fe74ceb56849e80cf35698dae2794  docs/MIGRATION.md (LF)
```

## Handoff

Independent reviewer unassigned. G00.01 remains planned in the [reviewed state](task-state.json). Review the pinned source, replay the controls and inspect the [milestone mapping](../docs/MIGRATION.md) before recording any disposition. Only G00.01 is currently ready. Acceptance would unlock G01.01 (numerical repair), G00.02 (operating agreement) and G00.03 (source inventory). Keep G01.01 local and test the four cases component by component before G01.02 accepts user inputs.

This is engineering and analytical evidence for a synthetic fixture. H1–H4, empirical accuracy, physical transfer across scales and candidate generators remain open. No new scientific gap or partner request follows from the numerical defects. Later inventory can assess SEED-G and MATTER for input lineage, and AMPERES and origins-of-organization for independent transport cases. No interoperability is assumed.
