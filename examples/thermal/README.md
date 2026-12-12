# Two insulated bodies

[Open the offline comparison](../../research/runs/report.html) · [Run record](../../research/runs/thermal/run.json) · [Original scenario](../../docs/spec/thermal.json) · [Interpretation](context.json)

These two synthetic bodies exchange heat through a constant conductance of 0.30 W/K. They are individually uniform and insulated from their environment. Preserve the initial temperatures of 310 and 300 K, capacities of 2 and 6 J/K, and reference of 300 K. The CLI sees only excess energies, 20 and 0 J, and the rates obtained by dividing the conductance by each capacity. The consumer reconstructs each temperature by adding the corresponding energy divided by its capacity to the reference.

The capacity-weighted mean stays at 302.5 K. The temperature difference in K is 10 exp(−0.20 t) for t in seconds. Use these two facts to recover each temperature independently of the Rust trajectory. At equilibrium the energy split tends to 5 and 15 J despite the common temperature. Neither below-reference temperatures nor variable capacities are covered.

[Run the pair and audit the record](../exchange/README.md). Compare all 31 held samples against the same [frozen protocol](../../research/protocols/closed-pair-cli.md). The [index](../../research/runs/manifest-index.json) records maximum errors from the exact binary64 stocks against 80-digit calculations. The CLI balance instead adds the two stocks in binary64 before subtracting the total. These two rounding paths can yield different residuals. The independent audit also checks the input-to-rate mapping, time alignment, energy balance and the 20-fold relationship for these fixtures alone.
