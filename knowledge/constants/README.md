# Offline reference constants · G02.02

Look up one specific edition and symbol from the repository root with Python 3.10+.

```sh
python tools/constants.py SI-2019 k_B
python tools/constants.py CODATA-2022 m_e
python -m unittest discover -s tools -p test_constants.py
```

[Source index](../../registry/source-index.json) · [Local reference triples](../../tests/constants/reference.json)

The local SI-2019 key refers to the [revised SI adopted in 2018](https://doi.org/10.59161/CGPM2018RES1E), effective in 2019. Five [BIPM defining constants](https://www.bipm.org/en/measurement-units/si-defining-constants) are included. Their exact values in the stated SI units have no standard uncertainty. Measurement and unit realization still have uncertainty. Local names k_B and N_A identify Boltzmann's and Avogadro's constants.

The two [NIST CODATA 2022 table](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) rows are electron mass in kg and the dimensionless fine-structure constant. They are measurement-based results of a [joint adjustment](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf), not independent raw measurements. Preserve the decimal strings and the absolute standard uncertainties in the same units. The table URL can change editions. The records, article, local checksums and explicit edition prevent a silent switch.

Variance is the square of the supplied standard uncertainty. The off-diagonal covariance of the two adjusted quantities is unknown to this subset. The [lookup tool](../../tools/constants.py) can retrieve each separately. Use independent_inputs for a joint calculation. It rejects duplicates and shared calibration groups instead of assuming independence. Reading constants individually cannot establish independence. No derived quantities are admitted, so the registry cannot form a derivation cycle. An edition update requires new source evidence, a new pin and dependent replay. The subset has no network fallback, auto-update, redistribution grant, or automatic insertion into model inputs.
