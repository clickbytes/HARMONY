# Which inputs did the decoder use?

**The pair of short formulas needs no measurement at evaluation time. Choosing it used both α and the proton magnetic moment ratio p.** The same bookkeeping catches an exact copy of α. All three are retrospective controls.

[Audit record](../evidence/G10.02/audit.json) · [Frozen tests](protocol.md) · [Versioned registry](../../registry/generator-candidates.json) · [24 source hashes](sources.json)

```mermaid
flowchart LR
  a["Adjusted α"] --> h["Hartree energy"]
  m["Adjusted electron mass"] --> h
  c["Exact c"] --> h
  h --> r["Rydberg constant"]
  hc["Exact h and c"] --> r
  a -. used in search .-> A["Expression A"]
  p["Adjusted p"] -. used in search .-> A
  p -. used in search .-> B["Expression B"]
  A --> f["Reconstructed α"]
  B --> f
  x["Supplied RMS length"] --> t["Diffusion time"]
  d["Supplied diffusivity"] --> t
```

Arrows summarize three calculations. The registry records all units and auxiliary equations. The dashed edges are easy to overlook when only timing the final arithmetic.

## Reproduce the inventory

Use Python 3.11+ from the root, standard library only.

```text
python -I -B research/seed-audit/account.py
python -I -B research/seed-audit/audit.py
```

The first command reconstructs eleven paths from pinned inputs and checks the exact LF registry bytes. Use `--print` to inspect the reconstruction. The second runs the decimal replay, checks effective dependencies independently and tests 43 omissions, two cycles and 745 registry mutations. No loading of foreign Python, evaluation of expression strings, source download or global registration occurs. The check assumes a trusted copy of the audit code. The byte comparison enforces this single version, including formatting.

Optional `python -I -B research/seed-audit/check_sources.py ..` uses installed Git and existing, trusted sibling checkouts named SEED, SEED-G, AVED and dessert. No checkout switching. It checks all 24 committed source hashes, two submodule links, seven decimal triples with units and trailing places, and both selected search entries. HARMONY's original SEED-G pin stands. On this host the SEED checkout warned of absent commit-graph files. Direct blob reads succeeded.

## Reference calculations

The [SEED ledger](https://github.com/clickbytes/SEED/blob/d52415943c928275dd2272ad2275470bfbcd32da/src/seed/ledger.py) lists the electron rest energy in MeV under m_e. HARMONY stores the mass in kg. To move between them multiply the MeV value by 10⁶, convert eV to J with the numerical SI charge e, then divide by c². Use the kg row directly for the following atomic calculations. The [CODATA 2022 adjustment](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf) gives Eₕ = α²mₑc² = 2R∞hc. The [NIST decimal table](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) provides comparison values.

| Quantity | Reconstructed, rounded for display | Published | Relative difference |
|---|---:|---:|---:|
| Mass from MeV, kg | 9.109383713869e−31 | 9.1093837139e−31 | 3.43e−12 |
| Hartree, J | 4.359744722159e−18 | 4.3597447222060e−18 | 1.08e−11 |
| Rydberg, m⁻¹ | 10973731.5680385 | 10973731.568157 | 1.08e−11 |
| Hartree, eV | 27.211386245687 | 27.211386245981 | 1.08e−11 |

Varying printed inputs by half their last displayed place yields overlap with the printed output interval for each quantity separately. This diagnoses the limits of decimal reproduction. It neither fits a joint set of hidden digits nor propagates measurement uncertainty. The rows share an adjustment. Treat the off-diagonal covariance as unavailable here. The quantities re-express one energy scale. They cannot count as three independent confirmations.

By contrast, the [SEED-G diffusion fixture](../../adapters/seed_g/upstream/data/graphs/diffusion.json) supplies zero numerical values. Continuity, Fick's law and the three conditions yield a conditional equation. Elapsed time needs a separate second-moment law plus a length and diffusivity from the [binding](../../adapters/seed_g/examples/diffusion.json). For 2 μm and 1000 μm²/s the time is 2 ms. Doubling length yields 8 ms. Doubling diffusivity yields 1 ms. Zero displacement yields zero time. The largest discrepancy from the archived Rust call is 1.569e−18 s or less. This synthetic calculation has no atomic input and supplies no independent measurement of α.

The first replay incorrectly treated the fourth archived control as another doubling because the label repeated. The [original audit patch](../evidence/G10.02/initial.diff) restores the failing version (LF SHA-256 0b7b5a63a5e067a7759b263aedc95a2e83608b54111aa9722049e79db7e6f8aa) with `git apply --unidiff-zero` in a disposable copy. The corrected audit checks the four labels, ports and values against the [original intervention sequence](../../tests/seed_g/audit.py).

## Two fitted expressions

[SEED iteration 107](https://github.com/clickbytes/SEED/tree/d52415943c928275dd2272ad2275470bfbcd32da/experiments/2026-12-07-iter107) used the iteration 10 targets, a grammar with integers 1 through 9, π, Euler's number and five binary operations, a target window, numerical deduplication and a CUDA search. For the six-leaf campaign the recorded cost includes 50 targets, 4,000 comparisons per target, 25,503,172 distinct values at level five and 51.1 reported GPU seconds. This excludes work such as decoding and earlier experiments. Full cost, reproduction of the enumeration and a physical explanation remain open. No original significance result was recomputed.

Let p = μₚ/μ_N. Using 70 significant digits, A = (6 + 6^(exp(1)/4⁵))² matches 1/(αp) with relative error 9.19e−11. B = 8 − 2^((2/9)⁷)/5 matches p² within 5.00e−11 relative. The original target construction combines relative uncertainties in quadrature for the ratio and doubles the relative uncertainty for the square. No covariance independence is inferred here. Of the 22 targets with relative uncertainty at most 1e−9, four fell within the search’s three-sigma screen and two of those were decoded. The archived search record gives size-corrected values of 0.06325 and 0.003. A simple additional factor of 50 capped at one gives 1 and 0.15, conditional on those archived values. The audit field `family_bound` is only a descriptive Bonferroni-style rescaling. It cannot establish a calibrated significance across experiments.

| Reconstruction | Measured input at evaluation | Adjusted quantities used for selection | Result |
|---|---|---|---:|
| 1/(A p) | p | α, p | 0.0072973525649704 |
| 1/(A √B) | None | α, p | 0.0072973525651526 |
| Stored target | None | α | 0.0072973525643 |

The square loses the sign of p. The positive branch is additional information. HARMONY constructed these inverse routes for auditing. Neither is attributed to SEED as a physical prediction. Count expression choice, grammar, precision, null generation, other screened targets and branch selection alongside the displayed roots. The registry enumerates the two selected targets’ direct dependencies. It records the wider search as campaign context without claiming complete search bit cost. The next comparison needs a fixed coding convention and separate tests of target leakage.

## Shared implementation

[AVED](https://github.com/clickbytes/AVED/blob/d17643a4955079bcaeb43b0497193840912726e8/analysis/closure.py) iterates a different high-energy boundary calculation. Its dessert link points to 4e3de7d7e1b0ae34121e2cc9ee18f341d4452ee8. The [separate dessert snapshot](https://github.com/clickbytes/dessert/blob/81789b50aebfd56a7cdd445c9676792376217fdf/src/dessert/sm.py) describes reused SEED beta functions and points its own SEED submodule to b99c7def539b2debf4b8f06317c2ac0a571b9d4a. Neither link equals the independently inspected checkout revision. No identical engine or independent low-energy validation is assumed. SEED, SEED-G and AVED have CC0 root licenses at the listed revisions. No root license was found for dessert. No partner implementation was copied or run.
