# Verify the offline cockpit

[Protocol and source pins](protocol.md) · [Reader](../../apps/cockpit/README.md) · [Pre-acceptance audit](../../research/evidence/G12.01/audit.json)

From the repository root, use Python 3.10 or later. These checks use the standard library only.

```sh
python -I -B tests/cockpit/audit.py
python -I -B tests/cockpit/audit.py --published
```

The first command compares two generations in each mode, expands the analytical stock reference by a geometric recurrence at 100 digits, checks counts, sample times, recorded errors and three-trial medians. It makes a disposable copy for 168 negative controls, including every static file removed and altered, table and ledger corruption, evidence loss and a markup injection attempt. The second command checks that the integrated HTML matches the current ledger and regenerated export, normalizing CRLF. Checks do not write to the checkout.

With Selenium, Chrome and an already installed compatible driver, run

```sh
python -B tests/cockpit/browser.py DRIVER_PATH
python -B tests/cockpit/browser.py DRIVER_PATH --published
```

The first test uses a newly generated page in a temporary directory. The second opens the checked-in export and verifies that it matches a new generation. Both use the keyboard to select sections and move the time control, check each readout and plotted stock marker across 124 views, verify the local link targets and exercise all task relationships, inventory, questions and replay examples. A damaged page must show an alert and withhold the chart and totals. The Chrome performance log checks for network requests. These checks use 320 and 1280 CSS pixels and do not constitute a complete accessibility assessment.

The initial snapshot had 35 accepted engineering tasks. For that specific ledger, the first browser check covered 744 table values, 248 selected points, 70 local link targets and four file requests with no network. The number of review links changes as new tasks are accepted. The initial hashes in the audit are evidence for the original ledger only. The generated index is a status export, rebuilt after review so its counts include the decision. Its digest is recorded with each integration that refreshes it.
