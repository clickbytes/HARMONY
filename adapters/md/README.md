# A local OpenMM Reference adapter

This adapter runs one assigned gas of ideal spring pairs. OpenMM generates all molecular motion. HARMONY specifies the initial conditions, measures thermodynamic moments and displacements, checks forces and records results. [Read the protocol](../../research/experiments/R-MD/protocol.md) for units, physical restrictions and inputs.

## Reproduce a cohort

The archived summaries and [closure](../../knowledge/closures/) can be inspected without OpenMM. A live run requires the pinned Windows AMD64 CPython 3.14.7 and NumPy 2.5.4 installation checked by the [external adapter](../external/adapter.py), plus the exact [OpenMM 8.6.1 wheel on PyPI](https://pypi.org/project/OpenMM/8.6.1/). Set the operator environment variable to its existing absolute path. No pip installation is used. From the repository root in PowerShell, with the path adapted to your machine, run these commands.

```powershell
$env:HARMONY_OPENMM_WHEEL = 'C:\local\openmm-8.6.1-cp314-cp314-win_amd64.whl'
python -I -B adapters/md/dimer.py train
python -I -B adapters/md/dimer.py small
python -I -B adapters/md/dimer.py fine
python -I -B adapters/md/dimer.py holdout
```

Each command returns one canonical JSON document to stdout. The [training fit](../../research/experiments/R-MD/fit.py) uses the disjoint calibration cohorts. Keep the assigned holdout separate from fitting. The [full replay](../../research/experiments/R-MD/README.md) compares new runs with the four archived cohorts. A different host or version requires separate checks.

## Local execution and trust

The four names above exhaust the public requests. The parent verifies the interpreter, reads at most 13,166,130 bytes and checks the whole wheel against SHA-256 `291e40e9977e4c02c116d91d6dae586a8668135f3dece50a682c47b129b2cc8c`. It starts the same interpreter in isolated mode with static arguments and a private temporary directory. The worker verifies its input bytes again, the installed NumPy files and the loaded module paths. It extracts 25 core files from the pinned wheel. The plugin directory is empty. The only platform is Reference. No input supplies arbitrary code, a command, a network location or an alternative engine. No network access is needed for replay.

The public CLI parent applies a 60 s worker timeout. The Python execute(timeout=...) function and the internal _worker selector are trusted test and worker hooks. Direct callers can bypass the CLI timeout and are outside the supported interface. It checks status, diagnostics, canonical serialization, a 128 KiB result limit, cohort settings and per-seed invariants. The result limit applies after capture. The cost measurements include the interpreter and worker. Both the script and the verified local software are trusted. These checks do not isolate untrusted native code, authenticate a publisher or constrain host libraries. The [OpenMM license guide](https://docs.openmm.org/latest/userguide/library/01_introduction.html) identifies the core and Reference platform as MIT and documents other component terms. Wheel metadata includes a separate wrapper license label. No OpenMM binary, source or partner package is distributed here.

## Data layout

Each seed has ten pairs of kinetic temperature in K and mean spring energy in kJ/mol per dimer, ordered by the settings clock. The three peak absolute errors are time in ps, potential in kJ/mol per dimer and force in kJ/(mol nm). The sample digest concatenates raw little-endian binary64 positions then velocities, atom-major xyz in nm and nm/ps, for each of the ten snapshots. It supports live replay without storing full trajectories. Calibration rows contain two windows with mean squared displacements at 2 and 8 ps in nm². Test rows instead contain four dimensionless attenuation measurements at the three assigned times followed by the short-wave control.

The worker checks structure and selected physical invariants. The archive comparison additionally checks each complete canonical document against its expected digest. A structurally plausible change can preserve an estimate and still fail the archive comparison.
