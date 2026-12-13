# Compiling the HARMONY research handbook

[Read the handbook](HANDBOOK.md) · [Research cockpit](../apps/cockpit/README.md) · [Source guide](RESEARCH_SOURCES.md) · [Release boundary](RELEASE.md)

**Proposal for review · 13 December 2026.** A reader should be able to pick a number in a figure, identify its inputs, inspect a failed case and find the decision that followed. The first build should demonstrate that complete path for [one hydrogen chapter](HANDBOOK.md#can-four-correct-energies-hide-a-wrong-mass).

The Markdown guide works today. A local prototype at [`10faa9a`](https://github.com/clickbytes/HARMONY/commit/10faa9aae3381eaa8184056e60b69571204f7122) explored 265 Markdown documents, 25 HTML views, six Mermaid diagrams and a six-page print introduction. Those counts describe that snapshot. The prototype lives outside version control and some links depend on the checkout. The compiler, commands, portable editions and deployment below are proposed work. This plan leaves the [task graph](../research/graph-plan.json), acceptance gates and release permissions unchanged.

## What readers would receive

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

## First implementation ticket

**Deliver one reproducible chapter from a clean checkout.** Give the HARMONY documentation maintainer one local Python entry point and a small set of tests. Start with standard-library JSON and hashing, a single HTML template and a human-readable table. Reuse the archived scores and the existing [interactive comparison](../research/evidence/G10.03/measure.html). A full Markdown renderer, PDF toolchain and hosted site can follow separately.

**Freeze the inputs before building.** Keep a separately reviewed chapter input list in version control. For this chapter it names the provider, case count, source paths and expected LF SHA-256 values for the protocol, checkpoint, observations, review and decision. The generated manifest records the values found. A mismatch stops the build. Only a separate reviewed change can update the expected digests.

### The data behind a single figure

1. Read `modes.compensated.scores` in the G10.03 observation file. Each row represents one evaluation. Preserve the repeated input and zero-based case order. Record the provider, protocol, checkpoint, observation and review paths with their digests.
2. Check that the four-level maximum relative error and radius relative error are finite and nonnegative. At the [original threshold](../research/experiments/R-GENERATOR/audit.py), require `levels_ok` to equal `energy <= 1e-8` and `joint_ok` to equal `levels_ok and radius <= 1e-8`. Compare each flag and the stored totals. Treat an ambiguous rounded boundary as a reason to consult the original audit.
3. Render two views of the same rows. The energy view must retain 65 matches. The joint view must retain 33 matches and 32 failures. For this frozen record, show 65 evaluations and 64 distinct input triples. Identify the source of the [repeat count](../research/experiments/R-GENERATOR/README.md#results). These counts are regression targets for this fixture only.
4. Give each mark a case number and a text equivalent. Use a pattern as well as color for failures. A keyboard user must be able to switch observables, inspect case 1 and reach the original review. In print, place both counts and a static alternative to the controls beside the explanation.
5. Explain the decision on the same page. This route imports the Rydberg scale. Energy agreement therefore supplies no independent prediction of that scale. Retain the unresolved question of predictive compression.

**Acceptance test.** A second reader using a clean checkout with no initialized submodules can reproduce the totals independently, find the 32 failures, identify the supplied scale and follow the decision offline. A removed row, altered pass flag, stale review digest or unsupported provider must stop a candidate with a diagnostic. Report the affected path and case where available. Do all mutations on temporary copies. Stop after this chapter and independent review.

## Dependency order

These are proposed documentation milestones. The labels below are local to this plan. No new roadmap identifiers or prerequisite edges have been assigned.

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

C and D can proceed independently once both worked examples agree. E and F can follow C separately. The first public edition can omit those optional views if the index states its coverage. Experimental generators, external project releases and successful scientific hypotheses are unnecessary for a reference handbook.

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

### Proposed interface

The following commands illustrate a future interface. They are **unimplemented**.

```text
python -B tools/handbook.py check
python -B tools/handbook.py build --chapter hydrogen-identifiability
python -B tools/handbook.py build --edition all
python -B tools/handbook.py verify --bundle target/handbook/<commit>
```

- **Check.** Read tracked inputs at one clean commit, freeze source paths and identities and replay existing validators. Reject duplicate or malformed records, unresolved local references and path escapes. External links carry the exact revision where available. A link check alone cannot certify scientific provenance.
- **Build.** Write into a new temporary directory. Pin the Markdown parser, diagram renderer, fonts and PDF tools as each becomes necessary. Prepare dependencies separately. During compilation, use local assets, escape imported text, sanitize markup and disable network requests. Never execute commands in a record, initialize submodules or embed partner code. Link standalone HTML experiments separately from compiled prose.
- **Verify.** Compare all views with the same input records. Test search, keyboard navigation, diagrams, tables, phone and desktop layouts, offline loading and the printed edition. Check the bundle in a fresh directory without its checkout. Omit unlicensed content and explicitly mark any links that still need source access.
- **Record.** Under the commit directory keep `index.html`, `guide.pdf` when included, local assets, `manifest.json`, `checksums.sha256` and a verification report. The manifest identifies source commit, graph revision, ledger digest, chapter IDs, source digests, tool versions, edition coverage, exclusions and licenses. Record output hashes separately to avoid hashing a file into itself. Keep timings outside deterministic content. Compare stable data and rendered results across builds. Report byte differences separately.

### Publication and correction

Start with read-only checks on proposed changes. Record broken links or evidence conflicts with file and section. Have a separate reviewer inspect the resulting edition. A passing build can still contain an incorrect explanation.

For an approved publication, select the reviewed commit and bundle by digest. Verify license and third-party notices under the [release policy](RELEASE.md). Publish an immutable version, then update the current link. Keep earlier editions and a correction notice if evidence changes. On a failed deployment, restore the previous link and preserve the failed build report. Rebuild only after the source owner records the correction or withdrawal. The compiler cannot change task state, evidence or upstream pins.

The immediate handoff is **A · One chapter**. Its result should answer one practical question. Can a new reader explain why the radius changed the conclusion and verify it directly from the archived cases?
