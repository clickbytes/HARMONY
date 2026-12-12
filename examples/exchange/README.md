# Reversible amount exchange

[Open the offline comparison](../../research/runs/report.html) · [Run record](../../research/runs/exchange/run.json) · [Original scenario](../../docs/spec/exchange.json) · [Interpretation](context.json)

Use one synthetic mole in A, none in B and fixed rates 0.15 and 0.05 per second. The pair is closed. No substances, reaction identity, temperature dependence or measured rates are implied. At t seconds the analytical amount of A in mol is 0.25 + 0.75 exp(−0.20 t). Compute B by subtracting A from one mole.

From the repository root, build the CLI and run both consumers in two temporary directories with spaces. Python 3.10+ and the standard library suffice for the comparison. Omit the .exe suffix outside Windows.

```sh
cargo build --release --locked --offline --bin harmony
python tools/compare_consumers.py --binary target/release/harmony.exe --out runs/new-pair
python tools/compare_consumers.py --archive runs/new-pair
python tools/compare_consumers.py
```

Choose a fresh output directory each time. The final command audits the retained pair against its hashes, the frozen original nine-decimal CSV, both interpretations and high-precision analytical references. The comparator converts the original source texts to LF and then preserves the exact bytes used. The offline audit does not require the original executable, verify its origin or reproduce its serialization. Only the original build can perform [exact CLI replay](../../docs/CLI.md). The executable is never chosen by a record.

The two fixtures share a single linear equation. The factor of 20 between their numerical columns follows from the chosen initial stocks. It supplies no conversion from moles to joules or independent physical validation. See [the thermal consumer](../thermal/README.md) and [the acceptance criteria](../../research/protocols/closed-pair-cli.md).
