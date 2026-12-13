from pathlib import Path
import json
import re
from .evidence import require


def extra_pages(root: Path) -> dict[str, str]:
    """Build docs-relative handbook pages from selected local sources."""
    graph = json.loads(
        (root / "adapters/seed_g/upstream/data/graphs/diffusion.json").read_text(
            encoding="utf-8"
        )
    )
    rust = (root / "knowledge/decoders/reference/src/lib.rs").read_text(
        encoding="utf-8"
    )
    declarations = re.findall(
        r"^pub fn (\w+)(\(.*?\) -> Result<f64, Error>) \{", rust, re.M
    )
    dev = """# Reference decoder developer guide

[Reviewed Rust source](../knowledge/decoders/reference/src/lib.rs) · [Python numerical audit](../knowledge/decoders/reference/audit.py) · [decoder tests](../knowledge/decoders/reference/src/lib.rs#L90) · [bridge tests](../tests/seed_g/README.md)

The Rust library exposes explicit scalar inputs and returns `Result<f64, Error>`. `Error` has `Domain`, `Magnitude`, and `Thermal(harmony_knowledge::Error)` variants.

| Function | Signature | Meaning and input checks |
|---|---|---|
| `reduced_mass_kg` | `@reduced_mass_kg@` | Positive, finite masses. A stable reduced-mass form avoids their product. |
| `hydrogen_j` | `@hydrogen_j@` | Isolated Z=1 nonrelativistic level, zero at ionization. Use positive finite scalars, `n > 0`, `alpha < 1`. No spin or fine structure. |
| `diffusion_s` | `@diffusion_s@` | Inverts one-dimensional `rms² = 2Dt`. Use positive finite D, nonnegative RMS. Zero RMS returns zero. |
| `ev_to_j` | `@ev_to_j@` | Positive finite conversion factor. Use finite normal nonzero energy, with zero preserved. |
| `j_to_ev` | `@j_to_ev@` | Same conversion-factor and scalar rules. |
| `temperature_k` | `@temperature_k@` | Delegates three explicitly unit-tagged, assumed inputs with unknown uncertainty to the typed temperature decoder. |

All nonzero results of the five scalar functions must be finite and normal. Underflow, overflow, NaN and infinity are errors. Negative conversion energies are allowed. The library chooses no constants or data sources.

## Examples and replay

Embedded Rust checks establish `reduced_mass_kg(3, 6) = 2`, `hydrogen_j(2, 4, .25, 2) = -.25`, `diffusion_s(2, 1) = 2`, `diffusion_s(0, 1) = 0`, `temperature_k(20, 2, 300) = 310`, and `j_to_ev(-6, 2) = -3`. They also reject zero, negative or nonfinite required inputs, zero quantum number, `alpha = 1`, negative RMS, underflow and overflow.

From the checkout root, the decoder README gives these commands. Omit .exe outside Windows.

```sh
cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --offline --locked
cargo build --manifest-path knowledge/decoders/reference/Cargo.toml --offline --locked --release
python knowledge/decoders/reference/audit.py knowledge/decoders/reference/target/release/harmony-reference.exe
```

The Python audit uses central SI/CODATA values plus explicit synthetic inputs, checks a pinned thermal source hash, compares with Decimal references and applies relative tolerance `1e-13`. It reports empirical validation as false and joint uncertainty as unknown. The SEED-G bridge separately documents premise-subset tests and its independent Decimal check in [tests/seed_g](../tests/seed_g/README.md).
"""
    require(
        len(declarations) == 6 and len(set(k for k, _ in declarations)) == 6,
        "decoder API changed",
    )
    for name, sig in declarations:
        require(f"@{name}@" in dev, f"unmapped function {name}")
        dev = dev.replace(f"@{name}@", sig)
    relation = next(
        r for r in graph["relations"] if r["id"] == "relation.derive_diffusion"
    )
    names = {node["id"]: node["label"] for node in graph["nodes"]}
    lines = [
        "# Diffusion lineage map",
        "",
        "[Pinned graph data](../adapters/seed_g/upstream/data/graphs/diffusion.json) · [G02.06 audit](../research/evidence/G02.06/audit.json) · [decoder](../knowledge/decoders/reference/src/lib.rs) · [task graph](../research/graph-plan.json) · [handoff rules](../research/handoffs/README.md)",
        "",
        "## Dependency path",
        "",
        "| Role | Recorded dependencies |",
        "|---|---|",
        *[
            f"| {role.title()} | " + ", ".join(names[n] for n in relation[role]) + " |"
            for role in ["inputs", "conditions", "outputs"]
        ],
        "",
        f"- {names['quantity.density']} + {names['quantity.flux']} → continuity balance (source-free condition).",
        f"- {names['quantity.density']} + {names['quantity.diffusivity']} → Fick flux law (constitutive input with independently supplied D).",
        "- Continuity + Fick law + constant positive D + smooth fields + no sources → conditional diffusion equation.",
        "- A particular field solution still needs initial and boundary data.",
        "- The scalar decoder maps supplied RMS displacement and D to elapsed time. The density field still requires a separate solve.",
        "",
        "## Evidence and limits",
        "",
        "The graph labels its derivation as manually checked against Feynman Lectures II, chapter 12, sections 12-4, equations 12.20–12.22. The archived audit accepts only the full five-premise set among 32 selections. This supports a conditional equation. Experimental accuracy remains unknown.",
        "",
        "For the synthetic scalar binding, RMS = 2000 nm converts to 2×10⁻⁶ m and D = 1000 µm²/s converts to 10⁻⁹ m²/s. The reference decoder returns 2 ms. The graph leaves D unspecified. The audit lists RMS as an unlinked observable, density and flux as unused states, and empirical uncertainty as unknown. Scope excludes density-field solution, first-passage time and radial three-dimensional displacement.",
        "",
        "Keep this SEED-G derivation graph distinct from the [physical interaction network](INTERACTIONS.md), [task DAG](../research/graph-plan.json) and [research handoff route](../research/handoffs/README.md). The [cockpit](../apps/cockpit/README.md) reports status. Routing conveys no write permission.",
        "",
        "## Different unresolved outcomes",
        "",
        "The [battery observation](../research/results/battery.md) leaves the 9 W policy unverified pending an appropriate volume-mean temperature observation and independent replay. The [withdrawal review](../research/ecosystem/EI-FUNDAMENTAL/README.md) reopens affected decisions when authenticated local pins change or a withdrawal is supplied. Alternatives require separate review. These are distinct dispositions.",
    ]
    return {"developer.md": dev, "lineage.md": "\n".join(lines) + "\n"}
