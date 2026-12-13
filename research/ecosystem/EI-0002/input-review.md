# EI-0002 · Precision controls before disposition

13 December 2026 at 00:57 UTC, after the first numerical audit and the Boolean type fix. No prior candidate was released or accepted. The initial local package candidate LF SHA-256 is `e1dfe7b786dc679e769637ac056ea04126cd909850bf6936d9875e842e9516b3`. The [initial numerical run](../../evidence/G06.05/audit.json) and [Boolean correction run](../../evidence/G06.05/verified.json) remain evidence of that candidate.

## Decision and additional gates

The first Python checker confused Boolean and numeric fields. The [first controls](../../evidence/G06.05/checks.jsonl) admitted 192 substitutions and rejected 480 other alterations. Explicit type checks then rejected all 672. During independent review, /root/review_numeric showed a second issue. A caller could use the Rust Parameters deserialization trait directly on unpinned decimals and silently round a nonzero flow of 1e−360 to zero, or round 298.15000000000000000000000000001 to 298.15 K. The integer CLI and original pinned file checks were unaffected. The typed binary64 interface rejected every altered representable value in the reviewer's probe.

Before disposition remove unpinned parameter deserialization, preserve the typed API and check raw document digests before any decimal conversion. Require compile-time refusal of the direct JSON shortcut and runtime refusal of both altered tokens in each profile. Add equivalent checks at the audit output boundary, including underflow, before JSON rounding can obscure a change. Preserve both older states by reverse patches. Record the revised package candidate, with the same interaction identity and a separate digest, before rerunning the original comparison.

The scientific question, approved input data, common law, root exchange, units, numerical tolerances, counterexamples and solver budgets remain exactly as [frozen](protocol.md). Require identical suite bytes across the old and new builds and all original controls. No extra physics or retuning. Stop if the correction alters predictions, if a new boundary fails or if review is withheld.

## Before the Rust correction

LF SHA-256 at this decision. The ledger digest covers its first 24 lines.

```text
b13a3d9363c5e502d324df102c14cc567ef17118aed211990f093e112f94f365  research/evidence/G06.05/audit.json
64325476ae79f049d1b2116dc01a5ac503e33c4cca9b3d23473a6b68a9f51cae  research/evidence/G06.05/verified.json
f06833714935ec03f63fd509a2230644a45ffa6e4cd2c6c68480661d7433c167  research/evidence/G06.05/checks.jsonl
cc840b3e541d5dbd54ed4dcde6ee4aa5cd21061ec5b31739d606aa2c1b8fe964  research/ecosystem/EI-0002/audit.py
7ecde9e856ba3b10df3fd5eff2e59ba6ff21b7a368fc51c46aeb26ee815f4735  research/ecosystem/EI-0002/controls.py
d5f7ceb95e6aa594842edd6346a8e5352520faea61dfe0c3e17a8c56d60e9357  knowledge/packages/transport/src/lib.rs
```
