# Current, ion flux and electrical work

HARMONY owns `harmony-electrochemistry` 0.1.0, an analytical Rust reference for three ideal electroneutral conductors. All material parameters, geometry and operating conditions are assigned examples. The [protocol](../../../tests/ion_transport/protocol.md) specifies the units, references, equations and acceptance thresholds. [Open the saved cases locally](../../../research/evidence/G06.03/ions.html) to compare conditions.

```sh
cargo run --manifest-path knowledge/models/electrochemistry/Cargo.toml --release --offline --locked -- positive 250 1000 stop_positive 0
cargo run --manifest-path knowledge/models/electrochemistry/Cargo.toml --release --offline --locked -- binary 250 1000 stop_positive 0
cargo run --manifest-path knowledge/models/electrochemistry/Cargo.toml --release --offline --locked -- binary 250 1000 open 0
```

These three commands share the same concentration gradient. The first stops all mobile transport. The second stops the positive carrier while the negative carrier keeps moving. The third lets salt move at almost zero electrical current. Compare the [verification results](../../../tests/ion_transport/README.md).

## Inputs

Use the following positional arguments, or `suite` for the 448 complete requests. The Rust API is `Request::new(regime, left, right, drive, left_mv).run()?`. Invalid or incomplete requests are refused. The command exits 2 with no simulation output.

| Input | Meaning |
|---|---|
| Medium | `positive` or `negative` for one mobile sign with a prescribed immobile opposite background, `binary` for two mobile signs |
| Left and right | Concentrations inside the column, each 125, 250, 500 or 1000 mmol/m³. Divide by 1000 for mol/m³. |
| Drive | `down`, `zero` or `up` sets right minus left to −1, 0 or +1 thermal voltage. `stop_positive` and `stop_negative` require the named mobile sign. `open` requires binary transport. |
| Left reference | 0 or 125 mV. A common shift of electric potential changes individual electrical port terms but leaves total work invariant within tolerance. |

The assigned concentration c(x) varies linearly over 1 mm. At each position the positive and negative concentrations are both c(x), including a fixed countercharge where present. This is a graded background prescribed separately for each single-carrier case. Temperature is 298.15 K. The area is 1 cm². The imposed steady flux persists for 10 s between maintained boundaries. Positive flow goes from left to right. There is no bulk charge accumulation. The field maintains a constant current and is generally nonuniform. The near-neutral bulk approximation assumes a separation of length scales that has not been measured here.

## What the outputs mean

Each mobile carrier has independent diffusion, migration and net flux entries. These are in mol m⁻² s⁻¹. The net value is computed from its signed electrochemical driving force before multiplication by the mobility factor. The coefficient uses the logarithmic mean concentration, with the exact coincident-endpoint limit. Nernst cancellation requires no numerical zero threshold. Fixed charge has a declared zero flux and no applicable mobile chemical potential. Nine positions report the common concentration, potential, electric field and carrier potentials. Values use SI units throughout the output apart from the explicitly labeled input convention.

At each port `into_channel_mol` is positive for receipts. Chemical and electrical contributions are signed by the same convention. Multiplying signed charge by local electric potential gives the electrical term. Summing both electrical ports gives −Iτ(φR−φL). Add the chemical terms to obtain dissipated free energy in this steady, isothermal setting. `entropy_j_k` is that dissipation divided by T. The [SI table](../../constants/si.json) supplies e, k_B and N_A. [G06.01](../../thermo/README.md) supplies the chemical potential with the chosen standard-state zero.

There is no empirical calibration or measured uncertainty. No electrode, interfacial partition law, time-dependent reservoir, double layer, concentrated electrolyte, heat prediction or Poisson solution is included. This implementation addresses the specified stationary profiles only.
