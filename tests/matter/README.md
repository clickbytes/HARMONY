# Verify the MATTER adapter

From the repository root, run the following checks offline.

```powershell
python -B tests/matter/audit.py
python -B -m unittest discover -s tests/matter -v
cargo test --manifest-path tests/matter/Cargo.toml --offline --locked
cargo test --manifest-path tests/matter/Cargo.toml --offline --locked --release
```

Compare parsed audit output with [the reviewed JSON](../../research/evidence/G02.07/audit.json). The Python audit reads original manifests and archived execution outputs separately. It checks the canonical particle classifications by exact enumeration, all subset counts and ordered observation prefixes, quantity calls and lineage via Warshall closure. The Rust control exercises the existing thermal decoder on an independent SI example. It never feeds abstract U values into the decoder.

To verify the optional offline [replay](../../research/evidence/G02.07/context.html) with Selenium and an installed compatible Chrome and ChromeDriver, supply the driver executable as the only argument to `python -B tests/matter/browser.py`. Use a normal interpreter with assertions enabled. Both screen sizes must display all 16 observation choices and all 64 pairs with the archived values. The test also checks the reset action, the lack of horizontal overflow for the observation cases and severe console errors.
