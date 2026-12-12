# G03.03 · Integer state, forcing and cutoff

## Reservation

12 December 2026 at 20:52 UTC. HARMONY main was clean at `10df58ceb5b2af11b5368f89ebdf67745d2ee2ac`, tree `e48e997c02ec6eab2f316f7df478fd73fb1eaebd`, graph 0.2-proposed. Codex (/root) is the sole local writer. Stop at independent review, a blocker or 22:00 UTC. Limit edits to the three packet outputs plus local preflight, evidence, status and handoff. No external actions, new claim IDs or held-out H1 evidence. The [queue](../../docs/SCOPE.md#evidence-required-for-a-general-purpose-claim) is an existing development example.

## Question and planned reuse

Can an explicit event order preserve exact integer state and allow continuous evolution between observations without losing a cutoff? Reuse the G03.01 typed laws and conservative evolution for every nonzero physical span. They accept one constant interval, reject event ownership, and therefore need an outer calendar and an integer adapter. Retain the [prior time conventions](../../docs/INTERACTIONS.md#time-and-observation). G04.03 separates observation from state. Keep playback a viewer choice with no input to the run.

The [ecosystem map](../../docs/ECOSYSTEM_MAP.md) lists alternative interpretations of time. This test assumes an ordinary monotone laboratory clock and needs no partner implementation. The [audit](../../docs/AUDIT.md) suggests [NeXosim 1.0.0 ordering guarantees](https://docs.rs/nexosim/1.0.0/nexosim/#message-ordering-guarantees). Its local source is absent from the Cargo cache. [SimPy scheduling](https://simpy.readthedocs.io/en/latest/topical_guides/time_and_scheduling.html) uses insertion order at equal time and is not installed here. Use [Python sched priority](https://docs.python.org/3/library/sched.html#sched.scheduler.enterabs) with virtual time as the independent queue oracle. Require explicit physical precedence independent of file order. No asynchronous executor or new dependency is needed. [SciPy event documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html) notes the limitation of detecting multiple crossings in one step. Use monotonicity on each constant-rate interval and split at every scheduled change. Compare against segmented analytical and independent numerical controls. Sources consulted on 12 December.

## Frozen development vocabulary

The shared elements are a finite schedule, integer millisecond clock, explicit same-time priority, initial state, transition, event record, termination, regular samples and deterministic replay. The queue adapter owns integer occupancy, rejections and departures. The pair adapter owns amount, rates, change of forcing, a lower guard on A and the existing interval solve. No change to prior dynamics, schema meanings or controller contracts. Each model gets its own ID and closed parameter schema. H1 evaluation, execution planning, general feedback and arbitrary root finding are outside scope.

- Require a trusted finite input up to 64 KiB, at most 64 scheduled events and 301 regular samples, 1–30,000 ms total horizon and a positive integer sampling period dividing the horizon. Sort by scheduled millisecond and ascending explicit priority. Reject ambiguous duplicate keys. Resolve all events at a timestamp before its single regular sample. Preserve approaching and resulting states. Validate the entire schedule before running. The same bytes must replay identically on this build. A change to observation cadence cannot change the event history or final state.
- Start the capacity-one queue empty. At 0 ms admit one item. At 1,000 ms compare two orders of departure and arrival. Departure first must give occupancy one, rejected zero. Arrival first must give occupancy zero, rejected one. Exact integer accounting after every operation. A departure from empty is invalid. Check both file order permutations, duplicate priorities, invalid events and replay. Explore all arrival/departure strings through length five against an independent scheduler. No stochastic queue assumptions.
- The scheduled laboratory pair starts at (1, 0) mol. First set forward and reverse rates to 0.15 and 0.05 per second, then at 7,500 ms to 0.05 and 0.15 per second. No constant meter in this example. Horizon 15 s, samples every 5 s. Compare also every 0.5 s. For each constant interval with total 1, A is the equilibrium plus the decaying difference at rate kf + kr. Check the switch state, final state and every scheduled sample against 80-digit Decimal arithmetic and a separately stepped SciPy DOP853 trajectory. Stock and summed balance errors must each be ≤ 2e−12 mol versus the analytical result. Numerical control within 2e−11 mol of the analytical result.
- Add a terminal guard A ≤ 0.5 mol. The first crossing must be at 5 ln(3) s, between the regular samples and before the rate reversal. The unguarded values at 5 s and 10 s are both above threshold. No later changes or samples after termination. A constant transfer of 0.125 mol/s reaches 0.625 mol at 3 s. Schedule a reversal exactly then to require cutoff first. An initial guard must precede any changes at zero. Also test a crossing after a change, unreachable guard and no crossing. Target time error ≤ 2e−10 s, stock error ≤ 2e−12 mol. Verify no double sampling, no applied event after termination and the same terminal state at a second cadence.
- Input rates use integer thousandths per second and the optional constant contribution is supplied explicitly in mmol/s. Reject unsupported domain, overdraw and ambiguous precision. Preserve any discovered numerical limitations. Do not silently clamp. New events can only change the predefined rates. No executable expressions, wall-clock scheduling or viewer parameter in an input.
- Deliver Rust library and CLI, queue and pair fixtures with schemas, independent checks, event replay evidence and review. Use locked offline CPU builds, two jobs, 120 s and 2 GiB sampled process-tree memory per command. Record costs including startup and failures. No claim about empirical queues, universal scheduling or hardware speed.

## Frozen inputs

LF SHA-256 after the scoped map amendment. The earlier map at the baseline has digest `e2f113847d0f7b7784cff3b8888c2c2ff8b8f2ba236eeeb4deacde663079f8c4`.

```text
49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8  research/graph-plan.json
911a8b66b35428783c91b8a1694c726b334469abe98fa96a9399710b1246d203  research/task-state.json
b31e37bbcb934fb8b731911a7aeba8e66471207b4242eff42fb3852a744b9fb8  research/authority.json
99855bb55f6378a66cc93900e0c0b475872b15f2f3b38068d7db5f684ae0c41c  research/reviews/G03.01.md
3cc16a804699ed140d334a6e0279e532dd65c7f4fa1cbc8110ac3a8f5388c81e  research/protocols/composition.md
96c4dde20fe642d6982da30891873e5674e71f4abd14ff07cbe1e08783de1e05  docs/SCOPE.md
2bb86b63d14a1fbb56065891891bd691169d3c9a47b1752e631d5287d6d19a83  docs/INTERACTIONS.md
6074bc820ee740f9d4499328d1e47b23ad95658f45804bc1991eaadee873ff17  docs/MATHEMATICAL_FOUNDATION.md
9a92c0ad8c33b7077e26648c287ca6de4a329caaa35d465dc9e5111d4806e89a  docs/MODEL_CONTRACT.md
06ef012d7e5e2c5f0d21201029b454323fe25cb7eb9cd2d996c826f969e5690a  docs/VALIDATION.md
b9bec2295d21c6d1377c5ff8c0b1627ab3e0df8474afa68a19a7754a9a02f192  docs/AUDIT.md
82b2fff7eb948d596a47654029d27ebf6c34f4ff2fc31a5c449ac036e1b8afdc  docs/ECOSYSTEM_MAP.md
625449aeed8fc4a6dec2950f6a972b55a10ac243c71eafa95dcc2f6e5c23fffe  docs/DEVELOPMENT_PATH.md
db94bf4489788072b8d7a49799859736ed4166919ae9d4025264f38d3567f654  HYPOTHESIS.md
5a93e6527fcd37eaeca9c057a7ae6afa08688270b9c348c82d1fcfe26e26a40d  crates/harmony-core/src/lib.rs
59dd6ff0b3db3818b1f62486e7b0dfcce6291acea0a50ab321ddedd36886c2da  crates/harmony-composer/src/lib.rs
23a8635633a81ffc817fe2def8892e1816e6f6b7f95b3169312fd3e955e677bc  crates/harmony-composer/src/evolution.rs
d48ac6ad6da7093376fc18eb41c1900dfa4e7fa0767e7af26e10e5d286d28608  crates/harmony-observe/src/lib.rs
```
