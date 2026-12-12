# Worked investigation — when a conserved total hides the answer

[Gap workflow](GAPS.md) · [Two-cell model](INTERACTIONS.md#when-aggregation-changes-the-answer) · [Question record](spec/feedback/gap-0001.json)

**Synthetic documentation example.** This is a known analytical counterexample. It illustrates the reasoning and the handoff. No external project received a request, no independent reviewer accepted a conclusion and no CLI run is claimed. The linked report is a triaged example. Later steps below show what a response and a review would require.

## 1. State the decision

Can a model with only the initial totals A = 1 mol and B = 0 mol predict remaining A at 1 s to within 0.01 mol for every allowed preparation? It knows the two rate constants and cannot observe the initial spatial split. It must return one number for the common input.

Two isolated cells each convert A to B irreversibly. The first rate is 1 s⁻¹, the second is 3 s⁻¹. Let f be the initial fraction of A in the first cell, between zero and one. The independent single-cell decay laws give

```text
A(t) = [f exp(−t) + (1 − f) exp(−3t)] mol     with t in seconds
B(t) = 1 mol − A(t)
```

| Preparation | f | A at 1 s | A + B at 1 s |
|---|---:|---:|---:|
| All in the slower cell | 1 | 0.3678794412 mol | 1 mol |
| Equal split | 0.5 | 0.2088332548 mol | 1 mol |
| All in the faster cell | 0 | 0.0497870684 mol | 1 mol |

## 2. Establish the gap

The endpoint preparations supply the same total-only input. Any single prediction must be wrong by at least half the separation for one of them. The midpoint attains that bound. The best possible worst-case error is therefore about **0.1590461864 mol**, well above 0.01 mol. This is a lower bound over a stated model class, not an observed numerical integration error.

Check competing explanations before escalating.

- **Integration error.** Evaluate the exponentials analytically. There is no time step to refine.
- **Missing material.** The balance holds for each cell. Monitoring A + B alone will miss the discrepancy.
- **Discarded preparation.** Set both rates to 1 s⁻¹. All splits now yield the same remaining A. Restore unequal rates and expose f. The split-dependent expression then predicts each case.

## 3. Ask a focused question

Primary request to **FRACTALS**, prepared locally: *Can any reduction using only the two initial totals meet the uniform 0.01 mol bound at 1 s? Supply a construction or a counterexample covering the specified preparations.*

A related question for **PRISM** is whether an additional observation of f could meet the target. It changes what the estimator may see, so it belongs to a linked study. **SEED-G** could check whether an apparently total-only calculation was silently using a preparation label as an extra input.

## 4. Evaluate candidate responses

| Candidate | Expected check | Decision under the original question |
|---|---|---|
| Use the equal-split prediction for every case | Fits the middle row, misses both endpoints | Reject as a uniform forecast |
| Produce the endpoint separation argument | Independent derivation confirms identical admissible input and disjoint tolerance bands | Eligible for a bounded exclusion after review |
| Retain the initial split | Reconstruct A from both cell contributions | New information contract. Test separately. |
| Report the full interval instead of a point | Encloses every preparation by linearity in f | Useful alternative output. Does not meet the point prediction request. |

For the linked measurement study, suppose the only uncertainty is an absolute error δf in the initial fraction. The induced absolute error is at most δf × (exp(−1) − exp(−3)) mol. An error bound of 0.03 on f contributes about 0.00954 mol. An error bound of 0.04 permits about 0.01272 mol. Uncertain rates, timing or the initial total would consume additional allowance.

## 5. Recheck without a HARMONY executable

Run this PowerShell 7.6 check from the repository root. It tests the exact `two-cell-point-forecast` tutorial revision `tutorial-1`. Its reference values come from the stated decision and equations above. The generic schema allows many quantities and operators, so the example also verifies the comparison semantics. The 10⁻¹² arithmetic check is distinct from the 0.01 mol prediction requirement.

```powershell
$root = "docs/spec/feedback"
$raw = Get-Content -Raw "$root/gap-0001.json"
if (-not (Test-Json -Json $raw -SchemaFile "$root/gap-v1.schema.json")) {
    throw "Invalid triage snapshot"
}
$case = $raw | ConvertFrom-Json
$c = $case.comparison
$p = $case.fixture
if ($case.namespace -cne "example" -or $case.origin -cne "HARMONY" -or
    $case.id -cne "GAP-0001" -or $case.source.kind -cne "analytical" -or
    $case.protocol.id -cne "two-cell-point-forecast" -or
    $case.protocol.revision -cne "tutorial-1") { throw "Wrong protocol or record" }
if ($c.unit -cne "mol" -or $c.operator -cne "<=" -or $c.limit -ne 0.01 -or
    $c.metric -cne "Lower bound on worst-case absolute point prediction error") {
    throw "Comparison differs from the original question"
}
if ($null -eq $p -or $p.initial_a_mol -ne 1 -or $p.initial_b_mol -ne 0 -or
    $p.slow_per_s -ne 1 -or $p.fast_per_s -ne 3 -or $p.time_s -ne 1 -or
    $p.slow_fractions -isnot [array] -or $p.slow_fractions.Count -ne 3 -or
    $p.slow_fractions[0] -ne 0 -or $p.slow_fractions[1] -ne 0.5 -or
    $p.slow_fractions[2] -ne 1) { throw "Preparation or law changed" }

$slow = [Math]::Exp(-$p.slow_per_s * $p.time_s)
$fast = [Math]::Exp(-$p.fast_per_s * $p.time_s)
$values = foreach ($f in $p.slow_fractions) {
    $left = $p.initial_a_mol * $f
    $right = $p.initial_a_mol - $left
    $a = $left * $slow + $right * $fast
    $b = $left * (1 - $slow) + $right * (1 - $fast)
    if ([Math]::Abs($a + $b - 1) -gt 1e-12) { throw "Balance failed" }
    $equalRate = $left * $slow + $right * $slow
    if ([Math]::Abs($equalRate - $slow) -gt 1e-12) { throw "Equal-rate control failed" }
    $a
}
$spread = $values[2] - $values[0]
$bound = $spread / 2
if ([Math]::Abs($bound - $c.value) -gt 1e-12) { throw "Bound mismatch" }
if ($values[0] + $c.limit -ge $values[2] - $c.limit) { throw "Bands overlap or touch" }
"Bound (mol) = " + $bound.ToString("G12", [cultureinfo]::InvariantCulture)
"Maximum absolute fraction error = " + ($c.limit / $spread).ToString("G12", [cultureinfo]::InvariantCulture)
```

As negative controls, change `mol` to `J`, change `<=` to `>=` or replace the three test fractions with the midpoint alone in a temporary copy. Each must fail. The three computations check the fixture. The continuous interval claim follows separately from linearity in f.

The expected values are approximately 0.159046186402 mol and 0.0314374089258 respectively. The second number applies only to the linked question with extra information.

## 6. Review and retain the result

An independent reviewer could check disjoint intervals directly. No single number lies within both [0.357879, 0.377879] and [0.039787, 0.059787] mol, rounded for display. They should also confirm the input restriction, equal-rate control and unchanged criterion.

The proposed disposition is **bounded exclusion** for this total-only forecast. Retain the pooled model for conservation. Flag forecasts that require the hidden split, and attach the separate measurement question. A new measurement does not invalidate the original exclusion. Evidence that the two preparations were never both admissible would require reviewing its scope.

This tutorial supplies no independent sign-off. The JSON snapshot remains `triaged`.
