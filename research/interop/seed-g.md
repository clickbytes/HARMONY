# From a graph to an observable

[Interactive check](../evidence/G02.06/premises.html) · [Run the adapter](../../adapters/seed_g/README.md) · [Frozen cases and source hashes](../protocols/seed-g.md) · [Actual arguments and outputs](../evidence/G02.06/audit.json)

## Scope and loss report

HARMONY reads [SEED-G graph/1](https://github.com/clickbytes/SEED-G/blob/c0584e7f0e127f667127c2bdbb1712d8582d86e6/docs/DATA_MODEL.md) at `c0584e7f0e127f667127c2bdbb1712d8582d86e6`. The [diffusion](../../adapters/seed_g/upstream/data/graphs/diffusion.json) and [oscillator](../../adapters/seed_g/upstream/data/graphs/oscillators.json) fixtures are known textbook examples. The native authors label each of the six relations manually checked. HARMONY preserves those labels as declarations. They grant no model admission.

The two documents contain 19 nodes, six relations, four contexts and two source records. Both returned with zero discarded fields or changed parsed values. Whitespace, key order and escape spelling may change. The digest identifies canonical content. The local profile declines oversized documents, malformed text, invalid IDs and unsupported future schema versions. A validated round trip cannot identify missing real-world information, prove a transformation, establish equivalent units or validate a reported observation.

| Native concept | Local representation | Allowed use |
| --- | --- | --- |
| Law | model_statement | Inert equation text with context and provenance |
| Quantity | physical_quantity | Preserve state, input, derived, observable or unit convention and unit text |
| Condition | applicability_condition | Explicit requirement, never silently assumed |
| Observation | reported_observation | Preserve record, no empirical promotion |
| Derivation | joint_derivation | One conditional consequence on the pinned diffusion graph |
| Equivalence | conditional_equivalence | Preserve domain and mapping without merging quantities |
| Approximation, limit | bounded_approximation, limiting_relation | Preserve validity statements and limit paths |
| Uses | variable_incidence | Name inputs without claiming their values or deriving a law |
| Coupling | dynamic_coupling | Preserve cycles as data without circular proof |
| Analogy | structural_correspondence | Compare roles only |
| Correlation | statistical_association | Preserve data basis, no causal implication |
| Hypothesis | open_hypothesis | Remain unverified |

Each relation keeps its own inputs and conditions together in require_all. Multiple routes to a conclusion remain separate records. The only approved premise check is a content-matched conditional substitution. General symbolic manipulation, identifiability analysis and graph execution remain open. Observations and relation types absent from these two sources have synthetic structural controls only.

## Diffusion

[Continuity and the constitutive law](https://www.feynmanlectures.caltech.edu/II_12.html) are both required. In smooth, source-free fields with constant positive scalar D, inserting J = −D∇ρ into ∂ρ/∂t + ∇·J = 0 gives ∂ρ/∂t = D∇²ρ. Neither balance alone nor a link naming the variables supplies the constitutive assumption. All five premises are checked. The graph provides no numeric D, initial profile or boundaries.

The [reference decoder](../../knowledge/decoders/reference/src/lib.rs) uses a related observable. It takes the root-mean-square displacement L from the initial position along one unbounded coordinate with no drift. It imports the [one-coordinate second moment, equation 1.2](https://neurophysics.ucsd.edu/courses/physics_171/Diffusion%20text%20and%20graphics.pdf). With ⟨Δx²⟩ = 2Dt the chosen inverse returns L²/(2D). The number density in m⁻³ and flux in m⁻² s⁻¹ are not inputs to this scalar function. It neither evolves them nor computes a first-passage time.

| Port | Graph information | Independent input and rule |
| --- | --- | --- |
| d_m2_s | quantity.diffusivity, m²/s, input | Integer 1–1,000,000 µm²/s divided by 10¹² |
| rms_m | No such node | Integer 0–10⁹ nm divided by 10⁹ |
| Elapsed time in s | No numeric output in the source | Calculate (L/D)L/2 in binary64, with a special exact zero-length result |

The synthetic reference gives 0.002 s for 2 µm at 10⁻⁹ m²/s. Doubling distance gives 0.008 s. Doubling D at the original distance gives 0.001 s. No measured parameters, fitted coefficients, imported data table or statistical uncertainty estimate enter these controls.

## Oscillators

[Mechanical and electrical equations](https://www.feynmanlectures.caltech.edu/I_23.html) allow a correspondence of roles. Displacement x maps to charge q, inertia m to inductance L, and stiffness k to **1/C**. The preserved mapping rule matters because the target node itself names capacitance. No quantity in metres is equated to one in coulombs. The DC series circuit from G03.04 has different assumptions.

The [mechanical request](../../adapters/seed_g/examples/spring.json) supplies the law and ideal spring assumption explicitly. It supplies **all six numerical values**. The graph names three relevant quantities. None has a supplied value in SEED-G.

| Rust port | Origin and conversion |
| --- | --- |
| mass_g | quantity.mass, 2000 g / 1000 → 2 kg |
| stiffness_n_per_m | quantity.stiffness, 8 N/m = 8 kg s⁻² |
| displacement_mm | quantity.displacement, a state initialized with 125 mm / 1000 → 0.125 m |
| velocity_mm_per_s | Additional initial condition, explicitly 0 mm/s |
| duration_s | Additional horizon of 32 s |
| steps_per_s | Additional integration resolution 256 s⁻¹, h = 1/256 s |

The local [model](../../knowledge/models/mechanics/README.md) specifies the coordinate origin, laboratory time, admissible ranges, velocity Verlet, energy and phase conventions and floating-point checks. Changing each field separately produced the same endpoint through both interfaces to that library. This tests adapter integrity. Independent analytical comparisons are in [G03.04](../iterations/2026-12-12-G03.04.md). No electrical parameter, additional fitted term or external solver enters the spring calculation.

## Research consequences

The graph can record the extra observable relation, conditions and numerical inputs in future work. Their exact representation remains an upstream decision. A future study could ask whether adding an explicit observable and boundary convention lets an independent consumer distinguish one-coordinate RMS time from a radial statistic without consulting the decoder source. Keep that question local. Neither fixture establishes predictive compression, a universal generator or the SEED-G pilot claim.
