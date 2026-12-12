# Two systems on one event calendar

[Open the replay offline](../../../research/evidence/G03.03/events.html) · [Run the tests](../../../tests/events/README.md) · [Frozen cases](../../../research/protocols/events.md)

A schedule specifies **when** a change occurs and **which action goes first**. The regular sampling period controls only what appears in the trace. The browser plays stored states independently of both clocks.

## Capacity-one queue

[Departure first](departure-first.json) · [Arrival first](arrival-first.json) · [Schema](capacity-one.schema.json)

An empty queue accepts its first item at 0 ms. Two actions coincide at 1,000 ms. The lower priority number runs first. An arrival to a full queue is a recorded rejection. A departure from an empty queue is an invalid scenario. After every action the arrival count equals the sum of departures, rejected arrivals and occupancy.

| Order at 1 s | State after first action | Final occupancy | Rejections |
|---|---|---:|---:|
| Departure, arrival | Empty | 1 | 0 |
| Arrival, departure | Still full | 0 | 1 |

Changing the order in the file preserves the result when priorities stay fixed. Duplicate (time, priority) keys are rejected. The integer adapter uses no continuous laws or fabricated unit conversion. This checks an independent mathematical family. It cannot by itself establish the H1 generality hypothesis.

## Scheduled pair

[Switch](switch.json) · [Crossing](crossing.json) · [Simultaneous cutoff](tie.json) · [Schema](scheduled-pair.schema.json)

Start with 1,000 mmol shared by A and B. Each action replaces the forward and reverse rates, in inverse kiloseconds, and the meter transfer, in mmol/s. A positive meter moves material from A to B. The input field `cutoff_a_mmol` gives the lower threshold on A or an explicit null to disable it. With amounts in mol and time in s, let f and r be the two rates divided by 1,000 and m the signed meter rate divided by 1,000.

```text
dA/dt = −f A + r B − m
dB/dt = −dA/dt
A + B = 1 mol
```

[The composer](../../../crates/harmony-composer/src/evolution.rs) advances each moving interval from its own starting state. Sampling an interval never restarts it. All nonzero intervals compile the same bindings. When exact integer arithmetic proves that the net rate is zero, the adapter returns the unchanged state and counts a stationary evaluation. This exception avoids spurious drift at a known fixed point. It gives no measurement of the two individual fluxes. The event trace records initial and replacement rates, amounts on both sides of each change, regular observations, evaluation counts and termination.

At 7.5 s the first example exchanges the two rates. A falls from 1 mol to about 0.417348 mol before rising again. It exceeds 0.5 mol at both 5 and 10 s. Checking only those samples would miss the crossing. With the lower guard active the run ends at 5 ln(3) s, before the reversal. A guard also takes precedence over a simultaneous scheduled action. A stop on the sampling grid gives exactly one terminal regular sample. A stop between samples appears only in the event and final records.

### How the cutoff is located

Until a rate change, the signed transfer follows a constant-coefficient linear equation and is monotone. For initial A above threshold H, define g = A − H, s = f + r and q = s H − r (1 mol) + m, the signed rate at the threshold. For q ≤ 0 the falling trajectory cannot reach the threshold in finite time. Otherwise the crossing delay is g/q when s is zero and log1p(s g/q)/s when s is positive. The [runtime](../../../crates/harmony-runtime/src/pair.rs) evaluates the threshold rate using integer coefficients before scaling.

Before a nonstationary exchange, the starting amount is known in integer micromoles. For a pure meter, multiplication of mmol/s by milliseconds gives an exact micromole count. This lets the scheduler compare a switch and a cutoff before converting times to seconds. Nonlinear evolution loses that guarantee. Afterward the runtime screens sensitivity to a 2e−12 mol perturbation of the starting stock. If a reachable root could move by more than 2e−10 s under that screen, it refuses the result. It also refuses uncertain noninteger ordering near a millisecond tick. This is a conservative screening rule. It does not certify every possible schedule.

The inherited solver can decline even an exactly depleted donor because the decimal endpoint may round to an overdraft in binary64. No silent clamp is allowed. The profile does not support arbitrary feedback, multiple guard surfaces, random arrivals or dynamic law loading.
