# Ion-transport checks

The [protocol](protocol.md) fixes the cases, references and tolerances. The [audit](../../research/evidence/G06.03/audit.json) contains all maxima, input-derived constants and 56 example records. From the repository root with cached Rust dependencies and Python with mpmath 1.3.0, run the following. Omit .exe on Unix.

```sh
cargo test --manifest-path knowledge/models/electrochemistry/Cargo.toml --offline --locked
cargo test --manifest-path knowledge/models/electrochemistry/Cargo.toml --offline --locked --release
cargo build --manifest-path knowledge/models/electrochemistry/Cargo.toml --offline --locked --release
python -B tests/ion_transport/audit.py knowledge/models/electrochemistry/target/release/harmony-electrochemistry.exe
python -B tests/ion_transport/controls.py knowledge/models/electrochemistry/target/release/harmony-electrochemistry.exe
```

The [oracle](oracle.py) computes reference values at 90 decimal digits. It obtains the voltage by balancing electrochemical potentials or using the ambipolar diffusion coefficient. It differentiates the local potential and concentration functions to evaluate the flux at nine positions. For zero reference voltage at the left, it also integrates RT J²/(Dc) along the channel for every mobile species. With area and duration, this gives an independent test of the dissipated free energy. The [audit script](audit.py) compares both ports individually and checks the sums, endpoint reversal, reference shifts, fixed backgrounds and the definition of equilibrium.

## Three cases with cL = 0.25 and cR = 1 mol/m³

| Medium and condition | φR − φL in mV | Positive flux | Negative flux | Current in µA | Dissipation in µJ |
|---|---:|---:|---:|---:|---:|
| Positive only, stop positive | −35.6175 | 0 | fixed | 0 | 0 |
| Binary, stop positive | −35.6175 | 0 | −3 | 28.9456 | 20.6194 |
| Binary, open circuit | +11.8725 | −1 | −1 | ≈0 | 6.87313 |

Flux values are in µmol m⁻² s⁻¹. The last row has a numerical current residual of about 1.69e−21 A. Both ions move down the concentration gradient and generate entropy. A current measurement alone cannot determine whether both fluxes have stopped.

## Accuracy

All 448 assigned cases, 4,032 positions, 320 independent integrals and 56 single queries passed. All 112 equilibrium records have exactly zero net flux for each species. At unequal endpoints there are 48 binary single-ion stops with the other carrier moving and 24 binary open circuits with salt flow. Counts include both reference potentials. The suite produced identical bytes on replay.

| Observable | Upper bound on measured maximum | Limit |
|---|---:|---:|
| Voltage or field error multiplied by channel length, V | 4.532e−17 | 1e−13 |
| Chemical or electrochemical potential, J/mol | 1.184e−11 | 1e−8 |
| Flux, mol m⁻² s⁻¹ | 9.196e−22 | 1e−18 |
| Amount, mol | 7.939e−25 | 1e−21 |
| Charge, C | 6.300e−20 | 1e−15 |
| Current, A | 7.366e−21 | 1e−16 |
| Work and dissipation, J | 1.339e−20 | 1e−14 |
| Integrated dissipation, J | 5.721e−21 | 1e−14 |
| Entropy, J/K | 1.202e−23 | 1e−16 |

The CLI refused 43 invalid requests. [Rust tests](contract.rs) check missing ports, invalid coefficients and unsupported physical assumptions. [Output mutations](controls.py) exercise 194 alterations, including coordinated changes to compensating port terms and to diffusion and migration. With Chrome, a local compatible driver and Selenium, `python -B tests/ion_transport/browser.py PATH_TO_CHROMEDRIVER` verifies the [offline replay](../../research/evidence/G06.03/ions.html) at two widths.

This test exercises ideal steady electrochemical transport. The examples cannot determine real ion mobilities or the screening length in a specific conductor.
