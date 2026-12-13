# CPU batch runner 0.1.0

This HARMONY executable imports the [planar gravity](../../knowledge/models/gravity/README.md) and [spin](../../knowledge/models/quantum/README.md) implementations unchanged. Run from the repository root with a stable checkout and local cache.

```sh
cargo build --manifest-path backends/cpu/Cargo.toml --offline --locked --release
backends/cpu/target/release/harmony-cpu gravity 1
backends/cpu/target/release/harmony-cpu spin 4
```

Add .exe on Windows. The executable takes exactly two arguments, a profile and a decimal worker count of 1, 2 or 4. Each JSON line is a complete trajectory, in reference order. No inputs from files, stdin, clock or RNG. Each profile is fixed at compile time. The spin library embeds its SI constant table.

- Gravity uses cases 0 to 7, 131,072 steps per period and two periods, 257 samples each. The same scaled positions, velocities, timing and balances as the original grid.
- Spin uses the five existing drives crossed with seven existing initial states at 4,096 steps/s. Each record contains the drive, rate, preparation and 33 frames. These are unit spinors and normalized Born readings in the G10.01 laboratory frame.

With one worker the calling thread calculates the entire batch. With more, worker i handles trajectory indices congruent to i modulo the worker count. Each computes and serializes whole trajectories locally. Joining moves owned byte buffers into slots by original index. The waiting caller performs ordered output. Every trajectory has its own sequential time evolution. No floating-point reduction across workers. The spin path sets up a new operator per job, while the original serial grid shares an operator across preparations. The one-worker batch includes the same setup as its parallel versions.

The fixed grid and worker cap bound the workload. Check the complete batch before writing, with a 2 MiB limit on serialized output. This is not a general allocation limit. Any error invalidates the run including partial pipe writes. [Replay instructions](../../research/benchmarks/cpu/README.md) and [measured limits](../../docs/PERFORMANCE.md).
