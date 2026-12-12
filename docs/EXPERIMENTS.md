# Reproducible experiments

[Home](../README.md) · [Protocol template](PROTOCOL.md) · [Local CLI](CLI.md)

The [two-consumer experiment](../examples/exchange/README.md) uses the current CLI and automatic run manifests. Open the [interactive comparison](../research/runs/report.html) locally or run `python tools/compare_consumers.py` from the root to audit the retained data. See the [protocol](../research/protocols/closed-pair-cli.md) and [review](../research/reviews/G01.04.md).

The original procedure below remains a separate control using the fixed Cargo example. Its manually captured files predate the CLI record format.

## Replay the example on Windows

From the repository root in PowerShell, capture a fresh demonstration without overwriting an earlier run.

```powershell
$run = Join-Path "runs" ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $run | Out-Null
rustc -Vv | Set-Content "$run/rustc.txt"
cargo -V | Set-Content "$run/cargo.txt"
git status --short | Set-Content "$run/status.txt"
function Get-HarmonyDigest($file) {
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.IO.File]::ReadAllBytes($file.FullName)
        [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace("-", "")
    } finally { $sha.Dispose() }
}
Get-ChildItem Cargo.toml,Cargo.lock,src/*.rs,examples/*.rs |
    Select-Object FullName,@{Name="SHA256";Expression={Get-HarmonyDigest $_}} |
    Export-Csv "$run/inputs.csv" -NoTypeInformation
cargo run --locked --offline --example exchange 2> "$run/stderr.txt" | Set-Content -Encoding ascii "$run/trace.csv"
$code = $LASTEXITCODE
$code | Set-Content "$run/exit.txt"
if ($code -ne 0) { throw "Run failed. Inspect $run/stderr.txt" }
Get-HarmonyDigest (Get-Item "$run/trace.csv") | Set-Content "$run/trace.sha256"
```

The example is deterministic and uses no seed. The CSV contains a header and 31 samples. Diagnostics go to stderr. A hash identifies captured bytes on that machine. Across platforms compare numeric values with declared tolerances because line endings and floating-point libraries may differ.

The local runs directory is ignored by Git. Archive evidence and the exact source snapshot separately before relying on a run. A working tree status alone cannot reconstruct uncommitted changes. Inspect any exported package independently. The [package preview](AUDIT.md#packaging-and-replay) included local captures.

## Scientific workflow

1. Reserve an ID. Copy the protocol template and state competing predictions, scope, units, data rights, hashes, comparator, failure modes and thresholds.
2. Freeze the protocol and source revision before accessing evaluation results. Keep changes in a new iteration.
3. Run the fixed command. Preserve inputs, environment, exit status, output, convergence diagnostics and all failures.
4. Compare to an independent calculation. Separate implementation correctness from agreement with observations.
5. Record the decision, limitations, reviewer and next question. Append corrections with links to earlier records.

## When a comparison exposes a gap

Use the [question section of the protocol](PROTOCOL.md#if-a-question-remains). Attach the original evidence, minimize the example and classify the failure before asking another project. Keep the protocol and its result separate from the proposed explanation. For a supported resolution, rerun the original case and its controls in a fresh directory, record the independent review and list affected consumers.

The [worked investigation](GAP_EXAMPLE.md) includes an executable PowerShell arithmetic check. To check the **shape** of the documentation fixtures, run the following from the repository root in PowerShell 7.6. These checks are optional for readers of the documentation. The Rust library has no PowerShell dependency.

```powershell
$dir = "docs/spec/feedback"
if (-not (Test-Json -LiteralPath "$dir/gap-0001.json" -SchemaFile "$dir/gap-v1.schema.json")) {
    throw "Invalid question snapshot"
}
if (-not (Test-Json -LiteralPath "$dir/capabilities.json" -SchemaFile "$dir/capabilities-v1.schema.json")) {
    throw "Invalid capability directory"
}
$gap = Get-Content -Raw "$dir/gap-0001.json" | ConvertFrom-Json
$directory = Get-Content -Raw "$dir/capabilities.json" | ConvertFrom-Json
$ids = @($directory.projects.id)
if (($ids | Sort-Object -CaseSensitive -Unique).Count -ne $ids.Count) {
    throw "Duplicate project ID"
}
if ($ids -cnotcontains $gap.origin) { throw "Unknown origin" }
$route = $gap.routing
if ($null -eq $route.primary) {
    if ($route.advisers.Count -or $gap.disclosure.mode -cne "local_only") {
        throw "Unmatched question must remain local"
    }
} else {
    $primary = @($directory.projects | Where-Object { $_.id -ceq $route.primary })
    if ($primary.Count -ne 1 -or $primary[0].categories -cnotcontains $gap.category) {
        throw "No unique primary match"
    }
    foreach ($id in $route.advisers) {
        if ($ids -cnotcontains $id -or $id -ceq $route.primary) {
            throw "Unknown adviser or repeated primary"
        }
    }
}
```

This example checks schema conformance, project identity and routing. Apply the remaining [semantic checks](VALIDATION.md#research-record-checks) separately. It sends nothing, does not verify the scientific outcome and leaves the example in triage.

## Development checks

```sh
cargo fmt --check
cargo test --locked --offline
cargo clippy --locked --offline --all-targets -- -D warnings
```

Formatting and lint checks need rustfmt and Clippy. Treat these checks as engineering controls only.
