# Physical property inheritance and emergence

External exploratory study · 2026-12-15 · Companion to [Middle Ground](../R-MIDDLE-GROUND/README.md) and [Pressure](../R-PRESSURE/README.md). Local label R-PROPERTY-INHERITANCE identifies this directory only.

[English technical note](OBJECTIVITY_inheritance_EN.pdf) · [Complete reproducibility archive](OBJECTIVITY_inheritance.zip) · [Offline PL/EN lab](OBJECTIVITY_lab.html)

## What the archive tests

For each retained record, compare states with identical recorded data. If a target differs, report its admissible set or a justified error bound. Check present recovery, future additions and autonomous evolution separately.

| Control | Result | Source inside the archive |
|---|---|---|
| [Acceleration](OBJECTIVITY_acceleration_EN.png) | Two equal proper-time intervals with unsigned rapidity change ln 2 each. Keeping or reversing direction gives final lab kinetic energies 9/8 or 0 in units of mc². Fixed-frame work adds. | acceleration/segments.md and segments.py |
| [Relative motion](OBJECTIVITY_motion_EN.png) | Two coasting equal masses at 0.6c have zero proper acceleration. Their kinetic energy in the zero-momentum frame is 0 or 0.5 mc² for parallel or opposite velocities. | relativity/kinematics.py |
| [Four particles](OBJECTIVITY_inheritance_EN.png) | Four free massive spinless bodies. All 14 proper-subset mass and internal orbital angular momentum magnitudes agree. With c = 1 the full squared mass is 306 and the squared Pauli–Lubański vector is 0 or 576. | relativity/four.csv and README.md |
| [Radio](OBJECTIVITY_radio_EN.png) | At the centre, phase 0 versus π gives a 294.2 ratio of integrated energy fractions. Phases ±π/2 instead tie at the centre but separate at +10 cm. | radio/spectral.md, window/proof.md, wave3d/README.md |
| Scale and time | 240 merge trees agree when signed charges and disjoint ownership are preserved. For two selected 4 × 4 lattice states the separate measurement laws agree but the joint law differs by 21/32 in total variation after one Metropolis attempt at q = 1/2. | core/, thermal_spins/, memory/ |
| Additional controls | Unknown steering, limited probes, ill-conditioning, finite time gates and low-speed chain dynamics. | acceleration/, relativity/, window/, chain/ |

## Reproduce outside the runtime

Download the ZIP and verify SHA-256 `dee7a0d74c3e2f6615d575ec3014f1f4351516b04590b9c028bf75c0222f1aa5`. Extract and enter OBJECTIVITY_inheritance. See the enclosed README for dependency versions, timings and limitations.

~~~sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 reproduce.py
python3 reproduce.py --full --stress
node tests/lab.cjs
~~~

The quick suite checks stored large results. Full mode uses C++17 and GMP on Linux. Two independent algorithms on the same restricted grid agreed on 805,428,360 labelled inputs, 393,195,978 signatures and 73,353 ambiguous signatures. Stress mode tests a richer three-line scalar reconstruction on 65,536 seeded rational configurations across momentum ranks 1–4 with 23,719,948 contractions. These counts do not measure prevalence in nature.

The reported full replay, exact stress run and clean extraction checks were performed externally. Browser layout remains unverified. The ZIP preserves the original reports, assumptions, negative results, logs, 120 payload files and checksum manifest. It also contains the mathematical arguments, literature links and pinned project mapping in appendix/. Historic plans retain their original scope. No retrospective preregistration, experimental discovery or native capability is claimed.

MCL evidence — none — archival import only. No native MCL run, task acceptance, solver registration or graph changes. A future native evaluation should freeze its own test family and tolerances and independently verify the outputs before assigning project evidence status.
