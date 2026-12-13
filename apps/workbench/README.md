# Exchange workbench

Change one rate and see how much material moves from A to B in 30 seconds. The desktop runs the [Rust CLI](../../docs/CLI.md) locally. The [research cockpit](../cockpit/README.md) remains available for read-only inspection.

## Open a session

Use a checkout, Python 3.10 or later with Tk, a desktop display and the Rust toolchain. From the repository root, with the locked crates cached, run

```sh
cargo build --locked --offline --release --bin harmony
python -I -B apps/workbench/desktop.py
```

The editor opens its own session under `runs/`. For a different trusted build and a new local session directory, add `--binary PATH --workspace NEW_DIRECTORY`. The parent directory must exist. No service, browser or submodules are required. The baseline runs on opening. Every successful case has its own folder.

## Change a single rate

1. Read the initial A and B stocks and the two rate constants. The model is a closed, well-mixed pair with constant first-order rates. The input is synthetic.
2. Select **A → B** and replace `0.15` with `0.20`. Leave the other values unchanged. Editing clears the displayed results.
3. Select **Run and verify** or press **Ctrl + Enter**. Click the plot or move the slider to inspect any integer second. The curves connect samples. The displayed values are rounded.
4. Select the baseline in **Saved runs** to replay it. **Replay** discards the current draft and rechecks the selected case. **Reset inputs** reloads the template values without running. **Copy run path** copies the current verified case folder.

| Case | A at 30 s, mol | B at 30 s, mol |
| --- | ---: | ---: |
| Forward rate 0.15 s⁻¹ | 0.25185906 | 0.74814094 |
| Forward rate 0.20 s⁻¹ | 0.20044247 | 0.79955753 |

The editor exposes two stocks in mol and two rates in s⁻¹. Use nonnegative JSON numbers of at most 48 characters, with a decimal point when needed. The observation schedule, model, label and unit are fixed. The CLI enforces its [numerical limits](../../docs/MODEL.md). The editor never converts units or supplies missing numbers.

## What verification establishes

Each case keeps its requested `input.json` beside a fresh `result/` containing `scenario.json`, `trace.csv` and `run.json`. Both files containing the input must match byte for byte. The CLI verifies the record against that input. A second execution in temporary storage must have its own run ID and the same executable hash, input and trace bytes. A damaged case is withheld. Failed attempts can leave partial files for diagnosis.

The two rates produce **different** scenario hashes. A replay compares each scenario only to itself. For full precision inspect the CSV. Use the same executable and platform to check a case after closing the session. From the case folder, with that executable on PATH, run

```sh
harmony verify result --input input.json --json
```

The history selector covers this session only. A verdict describes the last check. Changes on disk require another check. Preserve the executable with any run you intend to retain. The manifest may include local paths. Checksums cannot authenticate a record replaced in its entirety.

## Reproduce the checks

```sh
python -I -B tests/workbench/check.py target/release/harmony
python -I -B tests/workbench/desktop.py target/release/harmony
```

On Windows use `target/release/harmony.exe`. The first test compares both cases with a 70-digit decimal calculation and exercises invalid inputs, competing outputs and modified copies. The second requires a desktop and drives real Tk controls in a hidden window. [Numerical results](../../research/evidence/G15.04/results.json) · [Desktop checks](../../research/evidence/G15.04/desktop.json) · [Iteration report](../../research/iterations/2026-12-13-G15.04.md).

The numerical comparison covers two synthetic inputs. Replay alone cannot establish predictive accuracy or calibration against measurements.
