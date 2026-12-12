# Static physical mappings

[Protocol, sources and limitations](../../../research/protocols/decoder-reference.md) · [Numerical audit](../../../research/evidence/G02.04/central-values.json) · [Rust functions](src/lib.rs)

From the repository root, with the local G02.03 crate present, run the following. Omit .exe outside Windows.

```sh
cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --offline --locked
cargo build --manifest-path knowledge/decoders/reference/Cargo.toml --offline --locked --release
python knowledge/decoders/reference/audit.py knowledge/decoders/reference/target/release/harmony-reference.exe
```

The Python driver supplies central values from the local SI and CODATA registry, an additional proton mass and fixed synthetic inputs. The ordered arguments are electron mass, proton mass, speed of light, fine-structure constant, J per eV, RMS distance, diffusion coefficient, excess energy, heat capacity and reference temperature. The executable never chooses a source. The pure Rust functions use explicit units in their signatures. Only the thermal mapping delegates to the current typed SDK. Others are statically linked functions awaiting a common registry adapter.

The numerical domain accepts normal binary64 magnitudes and specified exact zeros only. Intermediate overflow, zero from underflow and unsupported ratios can reject even a representable final answer. The reduced-mass expression uses the smaller mass divided by one plus the smaller-to-larger ratio. A ratio too small to affect that sum is negligible at the tested precision. A positive integer quantum number and 0 < α < 1 are input guards. The physical comparison covers ordinary isolated hydrogen at n = 1 only. Values at n = 2 and 3 check formula evaluation. No electronic structure solver or time evolution is implied.

The positive ground-state ionization magnitude was 13.5982872641 eV. It falls about 0.000147336 eV below the [NIST reference](https://physics.nist.gov/cgi-bin/Elements/elInfo.pl?element=1). The numerical check on all twelve quantities gave a maximum relative difference below 2.47e−16. The model discrepancy is much larger. Do not tune a constant to close it. Retain the discrepancy as a comparison target for a more complete model. Shared adjustment and unknown covariance prevent a claim of independent prediction. The full decimal expansions in the output describe stored binary values and convey no additional measured precision.
