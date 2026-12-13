# Isolated input routes for hydrogenic physics

HARMONY owns harmony-generator 0.1.0, a local CPU engineering fixture. The [experiment](../../research/experiments/R-GENERATOR/protocol.md) specifies units, admissible inputs, uncertainties, model limits and known calibration leakage. [Forecast and source lock](../../research/experiments/R-GENERATOR/forecast.json).

Build from the root using a populated Cargo cache.

```text
cargo build --manifest-path sdk/generator/Cargo.toml --offline --locked --release
python -I -B research/experiments/R-GENERATOR/controls.py sdk/generator/target/release/harmony-generator.exe
```

Omit .exe on Unix. Supply one UTF-8 JSON array on standard input, 1 to 65 records, at most 16,384 bytes. A CLI input or selection error exits 2 with no readings. The default executable accepts only this shape.

```json
[{"direct":{"mass_kg":9.1093837139e-31,"alpha":0.0072973525643}}]
```

Use the switch `--experiment pair` only with the corresponding case shape, for example

```json
[{"pair":{"mass_kg":9.1093837139e-31}}]
```

| Explicit experiment | Required fields under matching key |
|---|---|
| spectral | mass_kg, rydberg_per_m |
| moment | mass_kg, proton_ratio |
| pair | mass_kg |
| lookup | mass_kg |
| compensated | rydberg_per_m |

The Rust API requires both a Profile and a matching Request. Every reply echoes supplied inputs, reconstructed mass in kg, dimensionless α, energies in J and the Bohr radius in m. The energy_encoded flag identifies routes using R∞. The selection_inputs list names calibration rows used in choosing the stored number or expressions. Even a calculation that passes the energy test can fail on the radius. The fitted routes are retrospective controls. Nothing is installed in the production resolver or globally assigned.
