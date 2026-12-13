# Which experiments need replay?

Run from the HARMONY root with a stable checkout and a local cache of locked Rust dependencies. The Rust library takes a snapshot of [82 versioned inputs](../../../registry/consumers.json). It reports the calculations, figures and conclusions that depend on withdrawn, changed or unavailable files. It never writes a pin, runs a task or changes a review.

```sh
cargo build --manifest-path crates/harmony-research/impact/Cargo.toml --offline --locked --release
crates/harmony-research/impact/target/release/harmony-impact check
```

Preview the hypothetical loss of the exchange implementation from PowerShell.

```powershell
Get-Content -Raw tests/invalidation/withdraw-exchange.json | crates/harmony-research/impact/target/release/harmony-impact.exe preview
```

On a POSIX shell use the same binary without `.exe` and redirect input with `preview < tests/invalidation/withdraw-exchange.json`. Read the JSON on standard output even when the process exits 3.

| Exit | Meaning |
|---|---|
| 0 | All registered file digests match and there are no withdrawals. |
| 3 | At least one input needs attention. Check pending work and retained support. |
| 2 | Refused request, registry or root. The tool issued no plan. |

## Read a plan

- `changes` lists the original LF SHA-256, observed digest when available, role and condition for each source. A notice remains visible even if the file changed or went missing. Calibration and context identify the role of the file. Any byte difference after line-ending normalization triggers review, including a formatting change.
- `stale` lists unsupported records. Follow `blocking_parents` through the report to the exact paths in `changes`. `causes` lists those source paths directly. Each alternative in the registry is sufficient only when every member holds.
- `retained` lists records with at least one lost group and at least one surviving group. The group numbers start at zero. A retained record remains available to its consumers. This rule says nothing about statistical independence.
- `pending` lists replay, display rebuild and conclusion review tasks in dependency order. Each task carries an ID bound to the registry, complete incident and target, with prerequisite task IDs in `after`. The ID is stable across permutations of one notice. A corrected reason or an additional change creates a different incident. Save the JSON for later review. The planner provides no persistent job queue or approval mechanism.

The [example notice](../../../tests/invalidation/withdraw-exchange.json) is a local simulation. Supply one exact path and digest per withdrawal and a printable ASCII reason of 1–160 characters without surrounding spaces. At most 82 different paths, 32 KiB of input. The table digest is compiled into the binary. A changed version requires a fresh review and build. The library snapshots UTF-8 regular files up to 2 MiB. Missing, unreadable, oversized and indirect members are unavailable. Use a fresh snapshot after changes. As in the original resolver, concurrent modification during the scan is outside scope.

[Checks and interpretation](../../../tests/invalidation/) · [Prior resolver](../../harmony-registry/) · [Original two-cell study](../../../research/ecosystem/EI-0001/) · [Shared transport](../../../research/ecosystem/EI-0002/)
