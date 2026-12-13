# Additional per-cell extent check

12 December 2026, 23:57 UTC. Same G06.02 lease and budgets as the [original protocol](protocol.md). This additional regression follows the independent review of the original 20-file candidate, sorted LF manifest SHA-256 `0c2a1fec8d7b9e5b25dc73892b0710e4fa4980388c799a2f3b0db431b544860f`. Preserve the original audit, criteria and solver. The extra check addresses information lost when only local balances and net reaction extent are compared.

Reproduce the following reviewer observation on the coupled 16-cell, 100 steps/s case at 2 s. Add 10⁻⁵ mol to the first cell's extent, subtract it from the second cell's extent, and subtract and add that amount to P and Q respectively at their shared face. Field and balance checks alone should still pass. Require the complete verifier to reject this alteration. Also try the reverse sign.

Reconstruct the numerical scheme's per-cell conversion using 90-digit arithmetic on each assigned reacting run. Require absolute discrepancy ≤ 10⁻¹¹ mol, the existing balance limit. Inactive extents must already be zero. Retain the independent chemical solution for net extent and the original continuum and time checks. Reconstruct the numerical split only to check its recorded internal transfers. This does not establish a more accurate physical rate.

For n cells and f steps/s, define a = exp(−(kf+kr)/f). Let λ = 4Dn² sin²(π/(2n)), and s = 1 − λ/f + (λ/f)²/2. Define bᵢ as initial deviation of P from 0.5. After j steps the amount converted in cell i is

```text
[0.25 (1 − aʲ) + bᵢ s (1 − a) (1 − (as)ʲ)/(1 − as)] / n
```

The uniform excess above equilibrium begins at 0.25. The initial mode passes through one diffusion step before its first conversion. Subsequent terms contract by as. Together with the given cell balances, the left port and the concentrations, these extents determine all other face transfers.

## Original LF SHA-256

```text
570f466054dfcfd6d89558c96cf17450bda2843d1b732c5c41c9c2885d082b6f  tests/reaction_diffusion/audit.py
d5b7b7f34483730014762d69bedb81d3dac939e8fe00f7c0a745313aa6fa9d37  tests/reaction_diffusion/oracle.py
9c4d909d9017ceb49e9f902a16ccbcb85578a616ff963903c39ae661071d56f0  knowledge/models/transport/src/lib.rs
fbf1244ae913ed3f1651e2ae4588defdaa177763c8637c047127d948726bb2d8  research/evidence/G06.02/audit.json
386ccd5002c8b8da0aa2866ec10f9d01b52402bc4f346c3c9cb18e989c11dd15  research/evidence/G06.02/checks.jsonl
```
