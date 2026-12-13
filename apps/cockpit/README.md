# HARMONY research cockpit

Open [index.html](index.html) directly in a browser from the local checkout. The report needs no server, dependency installation or network connection. Its figures, tables and controls work offline. Evidence links use relative paths within the checkout.

The checked-in page is a **snapshot**. The ledger time identifies its most recent recorded event. Opening it does not inspect newer files. To check the current checkout from the repository root with Python 3.10 or later, run

```sh
python -I -B apps/cockpit/report.py
python -I -B apps/cockpit/report.py --json
python -I -B apps/cockpit/report.py --html
```

All three modes write UTF-8 to standard output only. Exit 0 means the sections were available at generation time. Exit 2 indicates a refusal or incomplete evidence. A damaged section is withheld and a diagnostic is shown. In the JSON view, inspect `issues` before using any figures. A static copy cannot detect later changes. To save a new export without shell encoding changes, use a fresh name inside this folder.

```sh
python -I -B -c "import pathlib,subprocess,sys; data=subprocess.check_output([sys.executable,'-I','-B','apps/cockpit/report.py','--html']); pathlib.Path('apps/cockpit/local-review.html').open('xb').write(data)"
```

## Read the evidence

- **Overview** compares two synthetic, closed pairs. Use the slider or arrow keys to select one-second samples. The original binary64 values and an 80-digit analytical calculation give the absolute errors. Both displayed series are rounded. The thermal pair uses excess energy above 300 K. There is no observed uncertainty estimate or elapsed cost for these G01.04 traces. The separate G03.05 panel uses all twelve matched benchmark trials. It reports the median full pipeline time, maximum stock error and peak persistent solver workspace in each group.
- **Studies** opens 16 archived interactive exhibits. Each has a separate scope. Read the corresponding review before applying a result.
- **Roadmap** shows all 84 tasks. Search for a task or topic and expand its acceptance criteria. Follow a prerequisite or a dependent task. The counts come from the event ledger and use the original 38 core, 28 extension and 18 conditional partner tasks. Acceptance for engineering work can include a negative scientific result. Ready tasks still need local scope and, where applicable, partner permission.
- **Library** preserves the G00.03 inventory as recorded. The local base commit plus individual LF SHA-256 values describe its working tree. Partner entries retain their original source paths and revisions. The inventory includes candidates. No partner code runs.
- **Questions** displays the two triaged research gaps from the frozen catalog. The tutorial is excluded. Historical observations remain visible after a correction.
- **Impact** displays eleven recorded hypothetical incidents from G04.05. Selecting one never withdraws a source, updates a pin or runs any task. Use [the Rust planner](../../crates/harmony-research/impact/) for a current check of that registry.

## Scope of verification

[Static inputs](sources.json) identify the reviewed 52 files. The [graph tool](../../tools/graph_plan.py) checks the original graph, current events, review digests and evidence existence. The original 35-event prefix, plus its header, must be present. Later consistent events can extend the snapshot. The [run audit](../../tools/compare_consumers.py) independently checks the archived traces and thermal mapping. This reader does not authenticate authors, ensure every unlisted dependency is intact, replay the original native binaries or verify a scientific hypothesis. The checkout and reader code must be trusted and stable. The [verification guide](../../tests/cockpit/) explains how to check the export.
