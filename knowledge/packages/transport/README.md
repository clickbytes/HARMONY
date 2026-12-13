# Passive transport across a single interface

[Explore the 48 recorded cases](../../../research/evidence/G06.05/ports.html) · [Package and source digests](package.json) · [Protocol](../../../research/ecosystem/EI-0002/protocol.md)

The Rust library compiles each [slab](slab.json) or [compartment](compartment.json) request into two independent channels with constant conductance. The [common law](src/law.rs) knows the concentrations, volumes, conductances and ion charges. It uses the same root exchange solver for both profiles. It has no branch that selects a physical domain.

For each channel, a concentration difference drives a molar flow. The conductance equals area times effective diffusivity divided by resistance length. Dividing by each side’s volume gives its rate constant. The same transfer enters one reservoir and leaves the other. The signed charge is the transferred amount multiplied by the charge number and Faraday constant. The mixing free energy decreases. This model accounts for no cost of external mixing or temperature regulation.

From the repository root with the locked Rust dependencies available locally, run

```sh
cargo test --manifest-path knowledge/packages/transport/Cargo.toml --offline --locked
cargo build --manifest-path knowledge/packages/transport/Cargo.toml --offline --locked --release
knowledge/packages/transport/target/release/harmony-passive-interface slab 1000 125 absent
knowledge/packages/transport/target/release/harmony-passive-interface compartment 1000 0 left
knowledge/packages/transport/target/release/harmony-passive-interface suite
```

Append `.exe` on Windows where necessary. Standard output is JSON. Invalid requests exit 2. Integers must use canonical unsigned decimal notation.

| Case | Left and right initial values | Final argument | Times in seconds |
|---|---|---|---|
| slab | 125, 250, 500 or 1000 mmol/m³ per ion | absent | 0, 10, 3600, 14400, 43200, 86400 |
| compartment | 0, 250, 500 or 1000 nmol/L of mobile tracer | left or right for the blocked 1000 nmol/L marker | 0, 10, 15, 20, 30, 60 |

The material ledger uses mol, mol/m³ and mol/s. Positive transfer goes right. A positive receipt increases that side’s inventory. The electrolyte transports one salt unit per ion pair. Sum both energy terms, count the salt once. In the neutral case the assigned zero marker permeability prevents any marker transfer.

Construct requests through `Request::new`. For raw parameter documents use `Profile::checked_parameters`, which verifies the complete document after CRLF normalization before converting numbers. Parsing arbitrary decimal strings as floats in caller code can erase small differences. Only the two pinned records and finite input sets are supported. Any revised geometry, temperature, flow, partition, activity or electrical condition needs its own review. No material parameter has been measured here.
