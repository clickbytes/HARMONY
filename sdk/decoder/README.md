# Thermal decoder SDK · Rust 0.1.0

This local Rust API has two pure built-ins. It uses no files, network, mutable global state, dynamic plugins, implicit constants from a registry or third-party crates. The [crate](../../crates/harmony-knowledge/src/lib.rs) builds separately so the [original CLI and run identity](../../research/runs/manifest-index.json) stay reproducible. This is a Rust source interface. There is no stable cross-language binary layout.

```sh
cargo test --manifest-path crates/harmony-knowledge/Cargo.toml --locked --offline -- --nocapture
cargo test --manifest-path crates/harmony-knowledge/Cargo.toml --release --locked --offline
cargo clippy --manifest-path crates/harmony-knowledge/Cargo.toml --locked --offline --all-targets -- -D warnings
```

See the [consumer and controls](../../tests/decoders/pair.rs) for construction, scalar and batch calls. Import the package locally using a Cargo path dependency. Only call trusted enum variants. A signature provides the qualified versioned identifier, ordered input names, canonical units, output unit and arithmetic rule. The current [candidate knowledge checker](../../docs/KNOWLEDGE_CONTRACT.md) admits two evolution records only. The decoder IDs are reserved by this library and await registry integration.

| Decoder | Caller supplies in order | Returns | Arithmetic before conversions |
|---|---|---|---|
| ExchangeRate | Conductance in W/K, capacity in J/K | Conductance divided by capacity, s⁻¹ | 1 division |
| Temperature | Excess energy in J, capacity in J/K, reference in K | Reference plus excess divided by capacity, K | 1 division and 1 addition |

The first input also accepts mW/K or mJ respectively. Each conversion divides by 1000 once. Cost reports include that division, plus a separate count of conversions. The only other dependencies are binary64 arithmetic and the caller's quantities. This accounting excludes guards, storage, allocation and iteration. Whole test command measurements are in the [attempt log](../../research/evidence/G02.03/checks.jsonl). No speedup claim.

Use finite nonnegative physical inputs and strictly positive capacity. Positive inputs and intermediate ratios must be normal binary64. A temperature sum that overflows or entirely absorbs a positive addend fails explicitly. This narrow domain excludes below-reference energy and temperature-dependent material properties. The [two-body interpretation](../../examples/thermal/README.md) fixes the physical assumptions. Callers must supply the reference explicitly. Changing it changes the physical interpretation.

Results borrow the entire supplied row with units, origin and uncertainty. Exact refers only to the declared physical input uncertainty. It never removes numerical roundoff. Mark an input with positive finite standard uncertainty in its own unit, unknown, or exact. Any non-exact input makes the output uncertainty unknown. This hook preserves information without assuming independent errors or implementing propagation. The caller retains the original source citations and scenario identity. Batch returns one ordered result per row, retaining individual failures.
