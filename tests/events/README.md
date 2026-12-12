# Run and replay an event sequence

[Model and clock conventions](../../knowledge/models/queue/README.md) · [Interactive replay](../../research/evidence/G03.03/events.html) · [Machine audit](../../research/evidence/G03.03/audit.json)

Use the repository root with the Rust dependencies cached. These commands show the Windows executable path. Omit .exe on Unix.

```sh
cargo build --manifest-path crates/harmony-runtime/Cargo.toml --release --locked --offline
cargo test --manifest-path crates/harmony-runtime/Cargo.toml --locked --offline
crates/harmony-runtime/target/release/harmony-events.exe run knowledge/models/queue/departure-first.json
crates/harmony-runtime/target/release/harmony-events.exe run knowledge/models/queue/arrival-first.json
crates/harmony-runtime/target/release/harmony-events.exe run knowledge/models/queue/switch.json
crates/harmony-runtime/target/release/harmony-events.exe run knowledge/models/queue/crossing.json
crates/harmony-runtime/target/release/harmony-events.exe run knowledge/models/queue/tie.json
```

The two inputs use separate [queue](../../knowledge/models/queue/capacity-one.schema.json) and [scheduled pair](../../knowledge/models/queue/scheduled-pair.schema.json) schemas with common format `harmony.events/1`. The [Rust reader](../../crates/harmony-runtime/src/lib.rs) further checks exact integer tokens, duplicate keys, domain and ordering. Input is a UTF-8 object up to 65,536 bytes. Times and priorities are unsigned integers. Use a horizon of 1–30,000 ms, positive cadence dividing the horizon, at most 301 regular samples including time zero and up to 64 scheduled changes. Priorities span 0–65,535. Every action must fit the horizon. An empty event list is permitted.

`run INPUT` writes one trace with the exact source SHA-256 and one LF. Errors return 2 with diagnostics and no success object. Keep the raw output unchanged for `replay INPUT TRACE`, which recomputes and compares the bytes on this build. The trace limit is 262,144 bytes. A different line ending, input serialization or build can affect byte-level replay. Matching bytes alone do not authenticate the input or prove a model valid.

## Checks

The independent audit uses Python, jsonschema and SciPy. It preserves the CLI output bytes in temporary storage and tests exact and altered replays. The other three scripts use the Python standard library. The retained checks include cases found by independent review.

```sh
python -B tests/events/audit.py crates/harmony-runtime/target/release/harmony-events.exe
python -B tests/events/ties.py crates/harmony-runtime/target/release/harmony-events.exe
python -B tests/events/conditioning.py crates/harmony-runtime/target/release/harmony-events.exe
python -B tests/events/playback.py crates/harmony-runtime/target/release/harmony-events.exe
```

- [audit.py](audit.py) compares a virtual-time Python scheduler with the queue, tests all action strings through length five, and checks switched trajectories against Decimal and SciPy DOP853. The archive uses LF fixture bytes.
- [ties.py](ties.py) exercises exact meter ties, including multi-interval transfers.
- [conditioning.py](conditioning.py) checks the analytical late crossing and exact fixed point. It expects an explicit refusal for the numerically sensitive post-switch example.
- [playback.py](playback.py) compares the saved reviewer page to the archived primary runs and 206 freshly calculated readings at a 100 ms cadence. An optional [Selenium test](browser.py) accepts an explicit local ChromeDriver path and checks both page layouts and all playback speeds.

The reviewer page reads no live scenario and cannot alter the run. The two clock resolutions illustrate that an event may occur even when the regular observations on either side of it look similar.
