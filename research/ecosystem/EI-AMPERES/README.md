# Evidence for the 9 W decision

[Result](../../results/battery.md) · [Interactive comparison](../../evidence/G07.03/evidence.html) · [Frozen scope](protocol.md) · [Source attribution](SOURCES.md) · [Local request](request.json) · [Audit output](../../evidence/G07.03/assessment.json)

HARMONY's 9 W selection is quarantined for physical use. The problem is missing matched evidence. There is no partner response, no accepted measurement update and no transmission. The local events remain open and triaged. A new review is required for any further event.

## Offline replay

From the repository root with an offline Cargo cache and Python with jsonschema, run the following. Omit the .exe suffix where appropriate.

```text
cargo build --manifest-path research/ecosystem/EI-AMPERES/Cargo.toml --offline --locked --release
cargo test --manifest-path research/ecosystem/EI-AMPERES/Cargo.toml --offline --locked
research/ecosystem/EI-AMPERES/target/release/harmony-cell-evidence.exe
python -I -B research/ecosystem/EI-AMPERES/audit.py research/ecosystem/EI-AMPERES/target/release/harmony-cell-evidence.exe
```

The Rust host uses G04.01's `Evidence::register` and `Registry::replay` with two [separately reviewed grants](grants.json) and the [exact event sequence](events.jsonl). It verifies the complete signed-off sequence, event count, terminal digest, grants, protocol, evidence and request. The compiled host describes a fixed snapshot. Run the Python check to verify current checkout inputs, and rebuild after any reviewed change. Imported records cannot name executables or external evidence paths. The original CLI's global grant catalog does not authorize these events. A negative test confirms it rejects this history.

The local audit checks the interval sensitivity, 24 signed voltage differences, six crossing times, route and current pinned sources. Its 15 withdrawal examples identify immediate local checks and a subsequent review. These examples supplement G04.05's 82 prior inputs. They do not add coverage to the global registry or queue external work. The exact [policy replay](../../../applications/amperes/design/README.md) independently checks the full previous computation. Run `python -B research/ecosystem/EI-AMPERES/browser.py PATH_TO_CHROMEDRIVER` with Selenium for a display check.

## Reconstruct the reduced observation table

For a separate raw-source check, use the three unchanged [Zenodo files](SOURCES.md) in one directory and set `HARMONY_CHEN_ARCHIVE` to that directory's absolute path. Run `python -I -B research/ecosystem/EI-AMPERES/extract.py`. Compare its parsed JSON to [observations.json](../../evidence/G07.03/observations.json). The script checks exact raw hashes, three truncation controls, labels, discharge groups, increasing times and current support. It reads no remote sources. The public data record describes surface and chamber temperatures. The raw `Temperature Cell [degC]` label by itself does not establish sensor placement. The field `surface_c` follows the [published dataset description](https://zenodo.org/records/4032561), with no inferred conversion to volume mean.

The archive contains extrema and bracketing points needed for offline comparisons. Rechecking extraction of extrema, group completeness or first crossings requires the original CSVs. The full raw data are not bundled. The transformed observation table and measured-data comparisons retain the [CC BY 4.0 attribution and license](SOURCES.md).

## Control boundary

`interval` takes an optional *already justified* interval in mK enclosing the maximum over the same sampled observable. A missing map stays unknown. Reversed endpoints fail. An upper endpoint at or below 303150 mK supports the temperature screen, a lower endpoint above it excludes it, and overlap is unresolved. The function has no power to qualify a device. Never pass a surface value directly as that interval.

The hypothetical allowance sweep applies a common upward offset to the 12 policies' reported maxima. A nonnegative addition cannot restore an original exclusion. The Python check independently recomputes all original density and temperature filters. This sensitivity calculation does not estimate an offset, assign probability, solve a new heat-transfer model or relax the original threshold.
