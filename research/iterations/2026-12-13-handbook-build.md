# Reproducible research handbook · A through H

Maintainer request, 13 December 2026. HARMONY main `06f8f8ad10655afb9e9dcda7ec7246579ba1541d`, graph 0.2-proposed. Writer /root holds the local documentation lease from 06:59 UTC through disposition or 07:27 UTC. Scope covers the [eight steps](../../docs/HANDBOOK_BUILD.md), their Python compiler, tests, rendered diagrams, templates, instructions, checks, review record and handbook-only publication workflow. The owner explicitly authorized publishing the independently reviewed handbook on GitHub Pages with HARMONY-authored material marked All rights reserved, retaining notices and linking restricted sources. The repository license and software release remain undecided. No research state or upstream changes.

## Checks fixed before implementation

Use the [previously recorded baseline hashes](2026-12-13-handbook.md) for graph, ledger, source pins and archived cases. Freeze chapter paths and expected LF digests before rendering. Inspect pinned inputs as data only. Require every G10.03 compensated flag and score at the original 10⁻⁸ relative threshold, all 65 cases including the repeat, 65 energy and 33 joint matches. Require all 32 G02.06 masks, one successful derivation and the 2, 8 and 1 ms references. Reject missing rows, bad flags, stale pins, bad providers, bad conversions, missing pages, diagrams, sections and changed bundles. Keep unknowns and negative results visible.

Check the local graph and event history, optional source catalog, tools, archived comparison and cockpit, both chapters, searchable library, developer and lineage pages, offline phone and desktop reading, printed pages, reproducibility from separate paths, relocation, publication refusal and rollback. Independent technical review before publishing. Report wall time, memory, output size and checksums. Allow up to two minutes per local command and the remaining lease for hosted checks. On any unresolved integrity or rights failure withhold that edition. No new empirical observations or hypothesis dispositions.

## Handbook publication

[Open the handbook](https://clickbytes.github.io/HARMONY/) · [Permanent edition](https://clickbytes.github.io/HARMONY/editions/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311/) · [Print guide](https://clickbytes.github.io/HARMONY/editions/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311/guide.pdf) · [ZIP](https://clickbytes.github.io/HARMONY/downloads/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311.zip) · [Checksums](https://clickbytes.github.io/HARMONY/editions/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311/checksums.sha256) · [Notices](https://clickbytes.github.io/HARMONY/editions/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311/NOTICE.txt)

The published source is [`f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311`](https://github.com/clickbytes/HARMONY/commit/f8dd7fee44badc864bd256c2fc0d4aa1a7a6b311). The separate [publication tree](https://github.com/clickbytes/HARMONY/commit/0f5b60278955e6d9f6905565768594e6321949d6) is the first edition. This report, the review receipt and the links to the deployment follow that source snapshot. The public reader contains the initial protocol as it stood at compilation.

| Step | Result | Boundary |
|---|---|---|
| A · Hydrogen | The keyboard selector, case table and chart follow all 65 recorded rows. Requiring the radius rejects 32 matches at 10⁻⁸. | The Rydberg scale was supplied. The 64 distinct input triples do not establish independent prediction. |
| B · Diffusion | Only the full set of five premises qualifies. Unit conversion preserves the three reference times of 2, 8 and 1 ms. | The diffusivity, target spread and second-moment law remain independent inputs. |
| C · Reader | 269 tracked Markdown files and two generated pages, seven rendered diagrams, 25 bundled exhibits, 13 source entries and 84 tasks. | Remote source links need connectivity. Dates in the library come from Git history. |
| D · Print | Six A4 pages with revision, hyperlinks, selectable text, both hydrogen outcomes and the units of the three diffusion examples. | The short guide leaves the API, full history and interactive controls to the browser. |
| E · API | Six scalar Rust signatures mapped to their error cases, source, tests and Python replay. | The guide covers the selected reference crate. No partner build runs. |
| F · Knowledge and status | The conditional SEED-G derivation, evidence limits, task reviews, 9 W data gap and withdrawal example are linked. | Empirical uncertainty remains unknown. Derivation, physical interaction, task and handoff edges have distinct meanings. |
| G · Rehearsal | Independent full Git checkouts produced byte-identical bundles. The public ZIP was retrieved, extracted and verified offline. | Same-machine comparison with pinned dependencies. Linux reproducibility was checked separately within CI. |
| H · Publication | The [deployment](https://github.com/clickbytes/HARMONY/actions/runs/49080995560) served the independently approved edition over HTTPS. All 35 public files matched local bytes. | Only an approved version is pushed to the Pages branch. The first live edition has no prior public version. |

### Review and corrections

- `/root/score_audit` verified 15 source pins including shared references against `06f8f8a`, the archived flags, conversion and all premise masks. On reviewing publication, the agent identified that checksum verification could miss an added file. Added exact recursive inventory checks and a negative test. The reviewer rechecked the fix and the final digest.
- `/root/developer_views` drafted an initial guide in scratch space. The writer integrated the selected declarations from Rust, read the conditional relation from the pinned graph and checked the links. That agent reviewed the separate renderer and bundle code. An earlier diagnostic printed Unicode through the Windows code page. UTF-8 output resolved the display.
- `/root/edition_review` checked the print edition and notice boundaries. An initial glyph objection was withdrawn after an explicit Unicode check of all six pages. The reviewer independently verified the final inventory, 30 checksum entries, PDF, credits and exclusion of restricted sources, and approved the [specific bundle](../reviews/handbook-f8dd7fe.json) for the authorized handbook scope.
- The prototype used Windows fonts. Standard PDF fonts now avoid distributing system fonts. The first exhibit filter rejected an inert form in the model-choice exhibit. Verified the absence of an action, retained the local control and prohibited submissions. Fixed an undefined fallback name found by static analysis. A local YAML parse flagged a colon in the dependency installation line. Quoting that step resolved it before the workflow ran. The PDF rasterizer reported unavailable display fonts during local setup. All pages rendered and the diagrams, characters, margins and links were checked.

### Reproduction and costs

Run from the root with the [pinned environment](../../docs/HANDBOOK_BUILD.md#compile-a-local-edition). The [compiler](https://github.com/clickbytes/HARMONY/commit/fe1110030489c75e8beef1b6413e42fef9787a8a) and [publication helper](https://github.com/clickbytes/HARMONY/commit/631a2242681b39e63f29126bd39feee044e83304) landed separately. The [Linux check of the released source](https://github.com/clickbytes/HARMONY/actions/runs/49080839770) also passed. All commands below exited 0. Timing includes local cache reuse. RSS is aggregate process-tree sampling at approximately 25 ms intervals and may miss peaks.

| Command or control | Observation |
|---|---|
| `python -B tools/handbook.py check` | Graph and event replay, source metadata, cockpit, archived comparison, link, evidence and print checks passed. |
| `python -B tools/handbook.py build --chapter hydrogen-identifiability` and `--chapter diffusion` | Both landing modes built at `fe11100` in 2.402 and 2.426 s. |
| `python -B tools/handbook.py build --edition all` | `f8dd7fe` in 2.881 s, peak 110,198,784 bytes. Bundle size 6,306,397 bytes. |
| Same command in an independent clone with `--output "target/another path"` | 2.726 s, peak 109,850,624 bytes. Every relative path and byte matched. No initialized submodule. |
| `python -B tools/handbook.py verify --bundle PATH --expected DIGEST` | Relocated copy in 0.298 s, peak 74,854,400 bytes. The separately downloaded ZIP passed the same verification. |
| `python -B -m unittest discover -s tools` | 64 passed, including ten handbook tests. Also passed four root test groups totalling 19 tests with `cargo test --locked --offline` and two reference tests with `cargo test --manifest-path knowledge/decoders/reference/Cargo.toml --locked --offline`. |
| `python -I -B tests/cockpit/audit.py --published` | Checked-in export matched the ledger. |
| `python -B tests/handbook/browser.py PATH DRIVER` | Both relocated copy and extracted public ZIP passed. Each used 48 local requests with no browser errors. At 1,390, 390 and 320 px tested controls, search, review navigation and zoom. At 320 px checked page overflow and headings. |
| `python -B tools/handbook_site.py --site SITE --bundle PATH --review REVIEW.json` | Staged the approved digest. The Git index matched all 37 files. The isolated two-edition test mocked approval locally and restored each pointer in turn. No trial edition was published. |
| HTTPS readback | 35 of 35 public files, 7,768,789 bytes in 2.108 s. Confirmed root and version links, archive integrity and offline use. Live desktop and mobile layouts both opened the exact revision. |

SHA-256 identities

```text
3109f3ac3d80b508afae1bdcfc090f6b88d9fc411dc75175e61bc45b56a962e7  checksums.sha256
b98181f4c45c0b4ebb9717c1f15fe47b828d9c7873ad726e660e62dec9f95359  index.html
3d53f33f1ac1f4e78d90be609fdddad0b1ba23722bdb917474c69fbe0e61b8cc  guide.pdf
66770d143b2a0441bf5d204fe29d529971efa7317691d6b71020baf7b06cd6ec  download.zip
38d585e8e9eff28886297534921b723e219e8fa6aa2d852f96a2d662dc8b2d16  NOTICE.txt
```

**Disposition.** This is a handbook publication. The archived studies, raw data ownership and research claims retain their original scope. No upstream writes or pin updates. No H1–H4 decision. The reviewed graph remains 36/38 core, 11/28 extension and 0/18 partner. G13.01 remains the next eligible core task. The [Windows software release](../../docs/RELEASE.md) still requires its own license decision and evidence. A useful next documentation study would test whether unfamiliar readers can distinguish a supplied input from a prediction without prompting.
