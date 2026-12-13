# Compiling the HARMONY research handbook

[Read the handbook](HANDBOOK.md) · [Research cockpit](../apps/cockpit/README.md) · [Source guide](RESEARCH_SOURCES.md) · [Release boundary](RELEASE.md)

**Implementation guide · 13 December 2026.** Pick a number in the [hydrogen chapter](HANDBOOK.md#can-four-correct-energies-hide-a-wrong-mass), identify its inputs, inspect a failed case and follow the decision. [Build a local copy](#compile-a-local-edition) or [inspect the compiler](../tools/handbook.py).

The Markdown guide works today. A local prototype at [`10faa9a`](https://github.com/clickbytes/HARMONY/commit/10faa9aae3381eaa8184056e60b69571204f7122) explored 265 Markdown documents, 25 HTML views, six Mermaid diagrams and a six-page print introduction. Those counts describe that snapshot. The permanent compiler embeds the reading material, adds two interactive chapters and packages the exhibits separately. Links marked ↗ open online resources. The publication process leaves the [task graph](../research/graph-plan.json), acceptance gates and release permissions unchanged.

## What readers receive

| Edition | Reader action | Boundary |
|---|---|---|
| Searchable handbook | Start with one of [24 questions](HANDBOOK.md#eight-volumes), search by quantity or project, change the observable and follow an evidence link. | Text, search, charts and diagrams work offline. Mark every link that needs a checkout or network access. |
| Print guide | Read the same chapter in a short PDF. Compare both chart states on paper and follow numbered references to the exact files. | Include the revision, assumptions, units, uncertainty and failures on the page. A short selection needs a contents list identifying omissions. |
| Developer reference | Go from the decoder to its Rust signature, allowed inputs, error cases and Python replay instructions. | Link reviewed source first. Generate API pages for selected packages only after checking their build requirements. |
| Knowledge map | Trace one output back to a measurement, supplied constant, fit, law, assumption or missing input. Inspect alternative derivations separately. | Label every edge by meaning. A dependency can show where information entered a calculation without explaining why the law holds. |
| Research status | Open the existing cockpit, inspect the task and review, then follow any gap or replay. | Preserve the date of each snapshot. Separate core, extension and partner counts. Report the scope of accepted work. |

Keep the [README](../README.md) as the short introduction. Use the [handbook](HANDBOOK.md) for the narrative and the [cockpit](../apps/cockpit/README.md) for evidence inspection. Each research project retains its native claims, review process and release decisions.

## One revision, several views

```mermaid
flowchart TD
    A["One HARMONY commit"] --> B["Chapters and figures"]
    A --> C["Protocols, observations and reviews"]
    A --> D["Task ledger and source pins"]
    B --> E["Check links, evidence and rights"]
    C --> E
    D --> E
    E -->|Mismatch| F["Report file and reason"]
    E -->|Consistent| G["Shared chapter data"]
    G --> H["Offline HTML"]
    G --> I["Print PDF"]
    G --> J["Source, API and status links"]
    H --> K["Compare editions and record hashes"]
    I --> K
    J --> K
    K --> L["Independent review"]
    L -->|Owner approval| M["Versioned publication"]
```

The build reads one revision, checks its records, creates the editions from shared data and compares the results. A failed check stops that candidate and preserves the previous edition. A reviewer can return a change for correction. Only a separate owner decision permits publication.

### Which source answers which question?

| Question | Authority | Build rule |
|---|---|---|
| What should I read next? | [Volume and chapter order](HANDBOOK.md#eight-volumes) | Keep a single editorial order. Give chapters stable identifiers, for example `hydrogen-identifiability`. Preserve aliases across title changes. |
| What did the experiment test? | [Frozen protocol](../research/experiments/R-GENERATOR/protocol.md), [checkpoint](../research/experiments/R-GENERATOR/checkpoint.md) and [observations](../research/evidence/G10.03/evaluation/observations.json) | Read the named study, provider and cases. Keep order, repeated inputs, original thresholds and units. |
| What can we claim? | [Review](../research/reviews/G10.03.md), [decision](../research/results/generator.md) and [hypotheses](../HYPOTHESIS.md) | Show engineering, numerical, empirical and hypothesis status separately. Missing review stays visible. Never infer approval from a chart. |
| What is the current queue? | [Graph](../research/graph-plan.json), [event history](../research/task-events.jsonl) and [reviewed state](../research/task-state.json) | Replay the existing graph checker. Preserve dated plans and their original wording. Show their date beside current status in search results. |
| Which project contributed? | [Pin catalog](../registry/research-submodules.json), Git links and [source guide](RESEARCH_SOURCES.md) | Link repository, exact commit, file, recorded use and owner. Distinguish an inspected Git link from a locally verified source file. |
| How can I reproduce it? | [Study replay](../research/experiments/R-GENERATOR/README.md#replay), [SDK](../sdk/generator/README.md) and [model limits](MODEL_CONTRACT.md) | Render commands as text. Keep study-specific assumptions separate from the main CLI contract. |

**Keep four graphs distinct.** The SEED-G derivation explains prerequisites for a conclusion. A physical interaction network describes exchanges and may contain cycles. The task DAG orders work. The research handoff records who can answer a question. Moving between views requires an explicit source link. None of these edges grants write access.

## Worked verification contract

The [chapter input list](../tools/handbook_lib/chapters.json) holds expected LF SHA-256 values separately from the generated manifest. The [evidence checker](../tools/handbook_lib/evidence.py) validates observed values and refuses drift. Only a separate reviewed change can update these pins. The reader offers keyboard controls and a table alongside the chart.

### The data behind a single figure

1. Read `modes.compensated.scores` in the G10.03 observation file. Each row represents one evaluation. Preserve the repeated input and zero-based case order. Record the provider, protocol, checkpoint, observation and review paths with their digests.
2. Check that the four-level maximum relative error and radius relative error are finite and nonnegative. At the [original threshold](../research/experiments/R-GENERATOR/audit.py), require `levels_ok` to equal `energy <= 1e-8` and `joint_ok` to equal `levels_ok and radius <= 1e-8`. Compare each flag and the stored totals. Treat an ambiguous rounded boundary as a reason to consult the original audit.
3. Render two views of the same rows. The energy view must retain 65 matches. The joint view must retain 33 matches and 32 failures. For this frozen record, show 65 evaluations and 64 distinct input triples. Identify the source of the [repeat count](../research/experiments/R-GENERATOR/README.md#results). These counts are regression targets for this fixture only.
4. Give each mark a case number and a text equivalent. Use a pattern as well as color for failures. A keyboard user must be able to switch observables, inspect case 1 and reach the original review. In print, place both counts and a static alternative to the controls beside the explanation.
5. Explain the decision on the same page. This route imports the Rydberg scale. Energy agreement therefore supplies no independent prediction of that scale. Retain the unresolved question of predictive compression.

**Acceptance test.** A second reader using a clean checkout with no initialized submodules can reproduce the totals independently, find the 32 failures, identify the supplied scale and follow the decision offline. A removed row, altered pass flag, stale review digest or unsupported provider must stop a candidate with a diagnostic. Report the affected path and case where available. Do all mutations on temporary copies. Stop after this chapter and independent review.

## Dependency order

These are documentation milestones. The labels below are local to this plan. No new roadmap identifiers or prerequisite edges have been assigned.

| Step | Needs | Deliverable | Review before advancing |
|---|---|---|---|
| A · One chapter | Existing G10.03 records | Validated chapter data, local HTML, table, provenance and tests | Run the positive and negative checks above without network access. Record wall time, peak memory and bytes. |
| B · A second decoder | A | Diffusion chapter with a premise checklist and unit conversion | Replay [G02.06 records](../research/evidence/G02.06/audit.json). One of 32 premise sets qualifies. The other 31 withhold the derivation. The three reference times are 2, 8 and 1 ms. Show which inputs came from outside SEED-G. |
| C · Search and navigation | A, B | Eight-volume contents, searchable Markdown library, source pages, diagram rendering and cockpit links | Resolve every local path, named anchor and section. Preserve the iteration tree and historical headings. Test a renamed section, a missing diagram and unavailable optional checkouts. |
| D · Print edition | A, B | Short PDF from the same chapter data with citations and a text alternative for each graphic | Extract numbers, units and status labels and compare with HTML. Render all pages to check clipping, fonts, links and page breaks. |
| E · Developer reference | C | Selected package documentation, versioned signatures, failure examples and replay links | Check links and signatures against the pinned source. Run only explicitly selected, trusted build steps in an isolated job. |
| F · Knowledge and status views | C | Derivation links, source lineage, limits and a route to reviewed task status | Follow a missing assumption, an unresolved [battery observation](../research/results/battery.md) and a [withdrawal example](../research/ecosystem/EI-FUNDAMENTAL/README.md). Preserve their different outcomes. |
| G · Edition rehearsal | C, D | A relocatable local bundle, build manifest, checksums and comparison report | Repeat the build in two directories, disconnect the network and move the bundle. Check both editions and all included assets. Declare whether E and F are included. |
| H · Publication | G plus owner decision | Versioned output, notices, archive index and rollback record | Independently review the exact bundle and rights. Verify the preceding version stays accessible before updating the current link. |

C and D can proceed independently once both worked examples agree. E and F can follow C separately. The full build includes the developer reference and knowledge map. Experimental generators, external project releases and successful scientific hypotheses are unnecessary for a reference handbook.

## Build and verification

### Available checks today

Run from the root of a stable HARMONY checkout. These commands inspect existing records. They produce no handbook.

```sh
python -B tools/graph_plan.py --validate
python -B tools/graph_plan.py --state research/task-state.json --events research/task-events.jsonl --validate
python -B tools/check_submodules.py
python -I -B apps/cockpit/report.py
python -B tools/compare_consumers.py
```

The source checker can confirm all pins with zero populated submodules. It checks the selected blob and working file only for a populated checkout. The consumer comparison concerns the archived exchange and thermal runs. Hydrogen has its [own replay](../research/experiments/R-GENERATOR/README.md#replay).

### Compile a local edition

Use a complete Git clone and Python 3.14. Run these commands from the repository root in an isolated Python environment. Prepare the [pinned packages](../tools/handbook_lib/requirements.txt) once with network access. The remaining steps use local inputs. An offline machine can install from a prepared wheel directory with `--no-index --find-links WHEEL_DIRECTORY`.

```sh
python -m pip install --only-binary=:all: -r tools/handbook_lib/requirements.txt
python -B tools/handbook.py check
python -B tools/handbook.py build --chapter hydrogen-identifiability
python -B tools/handbook.py build --chapter diffusion
python -B tools/handbook.py build --edition all --output target/reading-copy
python -B tools/handbook.py verify --bundle target/reading-copy
python -B -m unittest discover -s tools -p "test_handbook*.py"
```

Open `target/reading-copy/index.html` directly. Move the entire folder to keep every exhibit and notice. Search, tables, graphics, API pages and study decisions work without the checkout. Remote source links need internet access. The library indexes the tracked Markdown files and two generated pages. Dates in search results describe the last Git change to each path. Dated research documents preserve their original conclusions.

| Command | Scope and failure behavior |
|---|---|
| `check` | Read the staged inventory and current file contents, replay the five repository checks, compile in memory and compare the chapters and print edition. Use this while editing. Stage new files first. |
| `build --chapter ID` | Open with the selected interactive chapter and retain the full linked HTML context. Omit the PDF. Output defaults to `target/handbook/COMMIT-ID` where ID is the chapter identifier. |
| `build --edition all` | Use a clean tracked tree. Write to a temporary directory, verify it, then rename it to `target/handbook/COMMIT` or the explicit output path. An existing output is preserved and the command fails. |
| `verify --bundle PATH` | Check file membership, hashes, review pins, case data and print consistency. Use the same compiler revision with `--expected DIGEST` to compare against the reviewer’s SHA-256 of `checksums.sha256`. A self-consistent bundle alone cannot prove authorship. |

The bundle includes `manifest.json`, `verification.json`, `checksums.sha256`, `NOTICE.txt`, the local exhibits in `views/` and the selected reading formats. The manifest binds the source tree, tool versions, chapter pins and ledger to the result. Elapsed time stays outside deterministic files. The [read-only workflow](../.github/workflows/handbook.yml) builds twice, compares every byte and verifies a relocated copy on Linux. Compare bytes on a matched toolchain. Different Python versions appear in the manifest.

The [optional browser test](../tests/handbook/browser.py) uses Selenium 4.45.0 and an installed ChromeDriver compatible with local Chrome. Supply its path explicitly.

```sh
python -B tests/handbook/browser.py target/reading-copy PATH_TO_CHROMEDRIVER
```

It blocks HTTP requests, exercises keyboard and unit controls, checks the 32 premise selections, opens all bundled exhibits and checks every page at 320 pixels. Review the rendered PDF separately for clipping, spacing and font legibility.

### Maintain figures and studies

The [approved assets](../tools/handbook_lib/assets.json) list the LF SHA-256 of every included HARMONY exhibit, illustration and diagram. The reader accepts only these reviewed HTML exhibits. Prose is filtered separately. A Mermaid block uses the SHA-256 of its trimmed UTF-8 source with LF endings as its SVG filename under [diagrams](../tools/handbook_lib/diagrams/). Generate replacements in an isolated, network-disabled renderer with Mermaid 11.12.0, strict mode and HTML labels disabled. Check labels, external references, scripts, contrast and the accompanying text before reviewing a new digest. An unrecognized diagram stops compilation. No JavaScript dependency is downloaded when reading the book.

The [developer guide generator](../tools/handbook_lib/views.py) extracts the six public scalar signatures from the pinned Rust source. It reads the local diffusion fixture as data to display the two laws, three conditions and output. It does not evaluate arbitrary imported code, run partner builds or refresh any pins. The print guide uses standard PDF fonts and omits the full API, library and task history.

### Publication and correction

Owner authorization covers the independently reviewed handbook only. HARMONY-authored material is marked **All rights reserved**. Keep the included PyBaMM, CC BY and CC0 notices, credit the adapted observation data, and link restricted material at the cited version. Software distribution remains subject to [separate release review](RELEASE.md). The [publication helper](../tools/handbook_site.py) prepares files locally and has no GitHub credentials or push operation.

1. Build on a clean source revision. Verify the full edition in another directory and inspect the file inventory, notices and printed output. Obtain independent technical review and owner authorization for the edition.
2. Record the exact source SHA in `revision`, the SHA-256 of the checksum file in `bundle_sha256`, the named `reviewer`, `disposition` of `approved` and `owner_scope` of `handbook-only` in a separately reviewed JSON file. A declaration records a decision. It cannot authenticate the signer.
3. Prepare the dedicated `gh-pages` checkout. Run the command below from the source checkout. The [first publication record](../research/iterations/2026-12-13-handbook-build.md#handbook-publication) shows the exact digest, review and public verification. The helper checks the digest and archived editions before writing a new version, ZIP, archive list, history and current link.

```sh
python -B tools/handbook_site.py --site ../handbook-pages --bundle target/reading-copy --review REVIEW.json
```

4. Extract and verify the ZIP and inspect the prepared branch before committing. Push only the reviewed site tree to `gh-pages`. GitHub Pages automatically deploys the root of that branch. Verify the served HTML, PDF and ZIP against the reviewed bytes. Keep the deployment run and corrections with the release record.
5. For a failed update, retain the failed report and restore a verified earlier edition with `python -B tools/handbook_site.py --site ../handbook-pages --rollback PREVIOUS_COMMIT`. Review and push the pointer change. The first edition has no earlier pointer to restore. A withdrawn result requires a dated correction and a new edition. Preserve earlier evidence.
